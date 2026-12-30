"""Thin wrapper around the official `codex app-server` (JSON-RPC over stdio).

Credentials are never read or written here: Codex handles authentication itself.
Everything that reaches the logs goes through clean().
"""
import base64, json, os, queue, re, subprocess, threading, time
from pathlib import Path

CUT = [(re.compile(r'eyJ[\w-]{8,}\.[\w-]+\.[\w-]+'), '<jwt>'), (re.compile(r'(?i)bearer\s+[\w.\-]+'), 'Bearer <cut>'), (re.compile(r'\bsk-[\w-]{8,}'), '<key>'),
       (re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+'), '<email>'), (re.compile(r'\b(user|org|acct|account|workspace)-[A-Za-z0-9]{10,}'), r'\1-<cut>'),
       (re.compile(r'(?i)("?(?:chatgpt_?account_?id|account_?id|user_?id|email)"?\s*[:=]\s*\\?")[^"\\]+'), r'\1<cut>')]


def clean(s):
    for rx, to in CUT: s = rx.sub(to, s)
    return s


class AppServer:
    def __init__(self, exe, home, workdir, log_path, config=()):
        env = {k: v for k, v in os.environ.items() if not re.search(r'(?i)api_?key|token|secret|openai|codex|anthropic|proxy', k)}
        env.update(CODEX_HOME=str(home), RUST_LOG='error,codex_api::responses_websocket_timing=trace', LOG_FORMAT='json')
        args = [str(exe), 'app-server']
        for c in config: args += ['-c', c]
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=str(workdir))
        self.lock, self.n, self.wait, self.subs, self.loose, self.timing = threading.Lock(), 0, {}, {}, [], []
        self.log = open(log_path, 'a', encoding='utf-8')
        threading.Thread(target=self._out, daemon=True).start(); threading.Thread(target=self._err, daemon=True).start()
        self.info = self.call('initialize', {'clientInfo': {'name': 'local_test_client', 'title': 'Local test client', 'version': '1.0'}, 'capabilities': {'experimentalApi': True}})
        self._send({'method': 'initialized'})

    def _send(self, m):
        with self.lock: self.p.stdin.write((json.dumps(m) + '\n').encode()); self.p.stdin.flush()

    def _out(self):
        for raw in self.p.stdout:
            try: m = json.loads(raw)
            except ValueError: continue
            if 'id' in m and 'method' not in m: self.wait.pop(m['id'], queue.Queue()).put(m)
            elif 'id' in m: self._send({'id': m['id'], 'error': {'code': -32000, 'message': 'declined by test client'}}); self.loose.append(m)
            else:
                q = self.subs.get((m.get('params') or {}).get('threadId'))
                (q.put(m) if q else self.loose.append(m))

    def _err(self):
        for raw in self.p.stderr:
            s = raw.decode('utf-8', 'replace').rstrip()
            if 'websocket_timing' in s:
                try:
                    f = json.loads(s).get('fields', {}); pl = json.loads(f.get('payload', '{}'))
                    self.timing.append({'thread': f.get('thread_id'), 'turn': f.get('turn_id'), 'model': f.get('model'), 'warmup': f.get('warmup'), 'payload': pl})
                except ValueError: self.timing.append({'unparsed': clean(s)[:4000]})
            self.log.write(clean(s) + '\n'); self.log.flush()

    def call(self, method, params=None, timeout=90):
        with self.lock: self.n += 1; i = self.n
        q = self.wait[i] = queue.Queue(); self._send({'id': i, 'method': method, 'params': params if params is not None else {}})
        m = q.get(timeout=timeout)
        if 'error' in m: raise RuntimeError(f"{method}: {clean(json.dumps(m['error'], ensure_ascii=False))[:600]}")
        return m['result']

    def ask(self, model, effort, text, wav=None, base=None, timeout=240, inline=False):
        """Send one request in a new ephemeral thread, with no environment attached."""
        r = {'model': model, 'effort': effort, 'items': [], 'warnings': [], 'reroutes': [], 'errors': [], 'buffering': [], 'usage': None, 'text': '', 'status': None}
        p = {'model': model, 'ephemeral': True, 'approvalPolicy': 'never', 'sandbox': 'read-only', 'environments': [], 'config': {'model_reasoning_effort': effort}}
        if base is not None: p.update(baseInstructions=base, developerInstructions='')
        t0 = time.time(); r['utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t0))
        try:
            st = self.call('thread/start', p); tid = r['thread'] = st['thread']['id']; r['started_as'] = st.get('model'); q = self.subs[tid] = queue.Queue()
            inp = [{'type': 'text', 'text': text, 'text_elements': []}] + ([{'type': 'audio', 'url': 'data:audio/wav;base64,' + base64.b64encode(Path(wav).read_bytes()).decode()} if inline else {'type': 'localAudio', 'path': str(wav)}] if wav else [])
            r['turn'] = self.call('turn/start', {'threadId': tid, 'input': inp, 'effort': effort})['turn']['id']; end = t0 + timeout
            while True:
                m = q.get(timeout=max(1, end - time.time())); k, d = m['method'], m['params']
                if k == 'item/completed':
                    it = d['item']; r['items'].append(it.get('type'))
                    if it.get('type') == 'agentMessage': r['text'] = it.get('text', '')
                elif k == 'thread/tokenUsage/updated': r['usage'] = d['tokenUsage']['last']
                elif k == 'model/rerouted': r['reroutes'].append({x: d.get(x) for x in ('fromModel', 'toModel', 'reason')})
                elif k in ('warning', 'guardianWarning'): r['warnings'].append(d.get('message'))
                elif k == 'model/safetyBuffering/updated': r['buffering'].append({x: v for x, v in d.items() if x not in ('threadId', 'turnId')})
                elif k == 'error': r['errors'].append(d.get('error'))
                elif k == 'turn/completed': r['status'] = d['turn'].get('status'); r['error'] = d['turn'].get('error'); break
        except queue.Empty: r['status'] = 'timeout'
        except RuntimeError as e: r['status'] = 'rpc_error'; r['error'] = str(e)
        r['sec'] = round(time.time() - t0, 2); time.sleep(.3)
        r['timing'] = [t for t in self.timing if t.get('thread') and t.get('thread') == r.get('thread')]
        return json.loads(clean(json.dumps(r, ensure_ascii=False)))

    def close(self):
        try: self.p.stdin.close(); self.p.wait(5)
        except Exception: self.p.kill()
        self.log.close()
