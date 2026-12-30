"""Thin wrapper around the official Codex client: `codex app-server` and `codex exec`.

The app server speaks JSON-RPC over stdio. Credentials are never read or written here:
Codex handles authentication itself. Everything that reaches the logs goes through clean().
"""

import base64
import json
import os
import queue
import re
import subprocess
import threading
import time
from pathlib import Path
from typing import NamedTuple

from common import clean, utc_now

# The client must not inherit keys, proxies or Codex settings of the current user.
PRIVATE_ENV = re.compile(r'(?i)api_?key|token|secret|openai|codex|anthropic|proxy')


def child_env(codex_home):
    """Environment for the client process."""
    env = {name: value for name, value in os.environ.items() if not PRIVATE_ENV.search(name)}
    env['CODEX_HOME'] = str(codex_home)
    return env


def config_args(settings):
    """`-c key=value` for every setting."""
    return [arg for setting in settings for arg in ('-c', setting)]


class ExecResult(NamedTuple):
    text: str
    items: list
    usage: dict | None
    stderr: str


def run_exec(exe, home, workdir, model, prompt, settings=(), timeout=240):
    """Send one prompt through plain `codex exec`, ignoring user settings and rules."""
    command = [exe, 'exec', '--json', '--ephemeral', '--skip-git-repo-check']
    command += ['--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-m', model]
    command += [*config_args(settings), '-']
    process = subprocess.run(
        command,
        input=prompt.encode(),
        env=child_env(home),
        cwd=workdir,
        capture_output=True,
        timeout=timeout,
    )
    lines = process.stdout.decode('utf-8', 'replace').splitlines()
    events = [json.loads(line) for line in lines if line.startswith('{')]
    items = [event['item'] for event in events if event.get('type') == 'item.completed']
    messages = [item.get('text', '') for item in items if item.get('type') == 'agent_message']
    usage = [event.get('usage') for event in events if event.get('type') == 'turn.completed']
    return ExecResult(
        text=messages[-1] if messages else '',
        items=items,
        usage=usage[0] if usage else None,
        stderr=process.stderr.decode('utf-8', 'replace'),
    )


def parse_timing(line):
    """Timing record that the client prints to stderr after every response."""
    try:
        fields = json.loads(line).get('fields', {})
        return {
            'thread': fields.get('thread_id'),
            'turn': fields.get('turn_id'),
            'model': fields.get('model'),
            'warmup': fields.get('warmup'),
            'payload': json.loads(fields.get('payload', '{}')),
        }
    except ValueError:
        return {'unparsed': clean(line)[:4000]}


def user_input(text, wav=None, inline=False):
    """Text plus an optional recording, sent as a local file path or as inline data."""
    parts = [{'type': 'text', 'text': text, 'text_elements': []}]
    if wav and inline:
        data = base64.b64encode(Path(wav).read_bytes()).decode()
        parts.append({'type': 'audio', 'url': f'data:audio/wav;base64,{data}'})
    elif wav:
        parts.append({'type': 'localAudio', 'path': str(wav)})
    return parts


def record_event(result, method, params):
    """Add a server notification to the result. Returns True when the turn is over."""
    if method == 'item/completed':
        item = params['item']
        result['items'].append(item.get('type'))
        if item.get('type') == 'agentMessage':
            result['text'] = item.get('text', '')
    elif method == 'thread/tokenUsage/updated':
        result['usage'] = params['tokenUsage']['last']
    elif method == 'model/rerouted':
        fields = ('fromModel', 'toModel', 'reason')
        result['reroutes'].append({field: params.get(field) for field in fields})
    elif method in ('warning', 'guardianWarning'):
        result['warnings'].append(params.get('message'))
    elif method == 'model/safetyBuffering/updated':
        ids = ('threadId', 'turnId')
        result['buffering'].append({k: v for k, v in params.items() if k not in ids})
    elif method == 'error':
        result['errors'].append(params.get('error'))
    elif method == 'turn/completed':
        result['status'] = params['turn'].get('status')
        result['error'] = params['turn'].get('error')
        return True
    return False


class AppServer:
    """A running `codex app-server`; can be shared between threads."""

    def __init__(self, exe, home, workdir, log_path, settings=()):
        self.lock = threading.Lock()
        self.last_id = 0
        self.replies = {}  # request id -> queue for the reply
        self.threads = {}  # thread id -> queue for its notifications
        self.loose = []  # messages outside of any known thread
        self.timing = []
        self.log = open(log_path, 'a', encoding='utf-8')

        env = child_env(home)
        env['RUST_LOG'] = 'error,codex_api::responses_websocket_timing=trace'
        env['LOG_FORMAT'] = 'json'
        self.process = subprocess.Popen(
            [str(exe), 'app-server', *config_args(settings)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            cwd=str(workdir),
        )
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()

        client = {'name': 'local_test_client', 'title': 'Local test client', 'version': '1.0'}
        self.info = self.call(
            'initialize', {'clientInfo': client, 'capabilities': {'experimentalApi': True}}
        )
        self._send({'method': 'initialized'})

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        self.close()

    def close(self):
        try:
            self.process.stdin.close()
            self.process.wait(5)
        except (OSError, subprocess.TimeoutExpired):
            self.process.kill()
        self.log.close()

    def _send(self, message):
        with self.lock:
            self.process.stdin.write((json.dumps(message) + '\n').encode())
            self.process.stdin.flush()

    def _read_stdout(self):
        for line in self.process.stdout:
            try:
                message = json.loads(line)
            except ValueError:
                continue
            if 'id' in message and 'method' not in message:
                self.replies.pop(message['id'], queue.Queue()).put(message)
            elif 'id' in message:
                # The server asks for something, e.g. an approval: always decline.
                error = {'code': -32000, 'message': 'declined by test client'}
                self._send({'id': message['id'], 'error': error})
                self.loose.append(message)
            else:
                thread_id = (message.get('params') or {}).get('threadId')
                if thread_id in self.threads:
                    self.threads[thread_id].put(message)
                else:
                    self.loose.append(message)

    def _read_stderr(self):
        for raw in self.process.stderr:
            line = raw.decode('utf-8', 'replace').rstrip()
            if 'websocket_timing' in line:
                self.timing.append(parse_timing(line))
            self.log.write(clean(line) + '\n')
            self.log.flush()

    def call(self, method, params=None, timeout=90):
        """Send a request and wait for its result."""
        with self.lock:
            self.last_id += 1
            request_id = self.last_id
        reply = self.replies[request_id] = queue.Queue()
        self._send({'id': request_id, 'method': method, 'params': params or {}})
        message = reply.get(timeout=timeout)
        if 'error' in message:
            details = clean(json.dumps(message['error'], ensure_ascii=False))
            raise RuntimeError(f'{method}: {details[:600]}')
        return message['result']

    def ask(self, model, effort, text, wav=None, base=None, timeout=240, inline=False):
        """Send one request in a new ephemeral thread, with no environment attached."""
        started = time.time()
        result = {
            'model': model,
            'effort': effort,
            'items': [],
            'warnings': [],
            'reroutes': [],
            'errors': [],
            'buffering': [],
            'usage': None,
            'text': '',
            'status': None,
            'utc': utc_now(),
        }
        try:
            events = self._start_turn(result, user_input(text, wav, inline), base)
            finished = False
            while not finished:
                event = events.get(timeout=max(1, started + timeout - time.time()))
                finished = record_event(result, event['method'], event['params'])
        except queue.Empty:
            result['status'] = 'timeout'
        except RuntimeError as error:
            result['status'] = 'rpc_error'
            result['error'] = str(error)
        result['sec'] = round(time.time() - started, 2)

        time.sleep(0.3)  # the timing record comes slightly later than the answer
        thread_id = result.get('thread')
        result['timing'] = [t for t in self.timing if thread_id and t.get('thread') == thread_id]
        return json.loads(clean(json.dumps(result, ensure_ascii=False)))

    def _start_turn(self, result, parts, base):
        """Open a thread, send the input and return the queue of thread events."""
        params = {
            'model': result['model'],
            'ephemeral': True,
            'approvalPolicy': 'never',
            'sandbox': 'read-only',
            'environments': [],
            'config': {'model_reasoning_effort': result['effort']},
        }
        if base is not None:
            params.update(baseInstructions=base, developerInstructions='')
        started = self.call('thread/start', params)
        thread_id = result['thread'] = started['thread']['id']
        result['started_as'] = started.get('model')
        events = self.threads[thread_id] = queue.Queue()
        turn = {'threadId': thread_id, 'input': parts, 'effort': result['effort']}
        result['turn'] = self.call('turn/start', turn)['turn']['id']
        return events
