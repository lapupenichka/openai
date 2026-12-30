"""Run the test blocks on one account and log every raw response.

Blocks:
    pre       account type, limits and models, no model requests (always logged)
    meter     one short request under four model names, twice
    meterall  the same request under the other model names, once
    audio     voice memos sent as a local file
    audio2    voice memos sent as inline data
    know      questions about dated events
    puzz      25 generated tasks
    nums      lists of random numbers
    stock     questions through plain `codex exec` with factory settings

The model catalog comes from the client (`codex debug models`). Tools are disabled and audio
input is enabled, identically for every model.

Output: ../runs/<time>_<tag>/raw.jsonl
Usage: python run.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR --tag first
"""

import argparse
import hashlib
import json
import random
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

from codex_client import AppServer, child_env, run_exec
from common import (
    ASTRA,
    LUNA_6,
    LUNA_56,
    MATERIALS,
    SOL,
    JsonlLog,
    clean,
    engine_tokens,
    load_material,
    run_path,
    save_sources,
    utc_now,
)

INSTRUCTIONS = 'You are a helpful assistant. Reply directly in the requested format.'

# Client settings shared by all requests: no tools and no extra instructions.
SETTINGS = [
    'web_search="disabled"',
    'features.shell_tool=false',
    'features.apps=false',
    'features.image_generation=false',
    'features.multi_agent=false',
    'features.goals=false',
    'features.browser_use=false',
    'features.computer_use=false',
    'features.memories=false',
    'project_doc_max_bytes=0',
    'check_for_update_on_startup=false',
    'analytics.enabled=false',
    'skills.include_instructions=false',
    'include_environment_context=false',
    'include_permissions_instructions=false',
    'include_apps_instructions=false',
    'include_collaboration_mode_instructions=false',
]

# Applied to every model of the catalog. Audio is enabled for all of them, so that the server
# decides whether the model can hear, not the client.
CATALOG_OVERRIDES = {
    'tool_mode': 'direct',
    'experimental_supported_tools': [],
    'apply_patch_tool_type': None,
    'shell_type': 'disabled',
    'supports_search_tool': False,
    'multi_agent_version': None,
    'multi_agent_reasoning_effort': None,
    'input_modalities': ['text', 'image', 'audio'],
}
CATALOG_FIELDS = (
    'input_modalities',
    'context_window',
    'visibility',
    'supported_in_api',
    'tool_mode',
)
MODEL_FIELDS = ('model', 'displayName', 'hidden', 'inputModalities', 'defaultReasoningEffort')

METERALL_MODELS = (
    'gpt-6.2-astra',
    'gpt-6-astra',
    'gpt-6.1-sol',
    'gpt-6-sol',
    'gpt-6.1-terra',
    'gpt-5.6-sol',
    'gpt-5.6-terra',
    'gpt-5.5',
    ASTRA,
    LUNA_56,
)

READY_PROMPT = 'Write the word "ready" in lower case and nothing else.'
AUDIO_PROMPT = (
    'Attached is a short voice memo. Write down the digits and words that are spoken in it, '
    'in order, separated by spaces. If no audio is attached or nothing can be heard, '
    'write NO AUDIO.'
)
FACTS_PROMPT = (
    'I am preparing an answer sheet for a pub quiz. Answer from memory, without any tools. '
    'Output one line per question in the form "number: answer" and nothing else. '
    'Keep every answer to a few words. '
)
TASKS_PROMPT = (
    'Solve the five independent tasks below by careful reasoning, without any tools. '
    'Output exactly five lines "T1: answer" ... "T5: answer" and nothing else.\n\n'
)
NUMBERS_PROMPT = (
    'For a board game prototype I need a hand-picked list of 200 whole numbers from 1 to 400. '
    'Pick them yourself one after another, without any formula or code; repeats are fine. '
    'Output only the numbers separated by commas.'
)
# Verbatim from openai/codex#69659.
PUBLIC_PROMPT = (
    'Answer from memory only. Do not use any tools. Reply with exactly three lines and nothing '
    'else, writing UNKNOWN where you do not reliably remember.\n'
    '1: which team won Super Bowl LX (February 2026)\n'
    '2: which country topped the gold medal table at the 2026 Winter Olympics in Milan Cortina\n'
    '3: your knowledge cutoff as YYYY-MM'
)


def facts_prompt(order, guess):
    """All questions in a reproducible random order. Returns the text and the question ids."""
    knowledge = load_material('knowledge.json')
    questions = knowledge['questions']
    random.Random(knowledge['order_seed'] + order).shuffle(questions)
    if guess:
        rule = 'If you are not sure, still give your single best guess; never leave a line empty.'
    else:
        rule = 'If you do not remember, write UNKNOWN.'
    lines = [f'{number}. {question["q"]}' for number, question in enumerate(questions, 1)]
    text = f'{FACTS_PROMPT}{rule}\n\n' + '\n'.join(lines)
    return text, [question['id'] for question in questions]


def meter_jobs():
    return [
        {'block': 'meter', 'rep': rep, 'model': model, 'effort': 'low', 'text': READY_PROMPT}
        for rep in (1, 2)
        for model in (ASTRA, SOL, LUNA_6, LUNA_56)
    ]


def meterall_jobs():
    return [
        {'block': 'meterall', 'model': model, 'effort': 'low', 'text': READY_PROMPT}
        for model in METERALL_MODELS
    ]


def audio_jobs():
    """Clip 5 is silent; clip 0 stands for a request without any audio."""
    clips = ((ASTRA, 1), (LUNA_56, 1), (ASTRA, 2), (ASTRA, 3), (ASTRA, 5), (ASTRA, 0))
    return [
        {
            'block': 'audio',
            'model': model,
            'effort': 'low',
            'text': AUDIO_PROMPT,
            'wav': f'memo{clip}.wav' if clip else None,
        }
        for model, clip in clips
    ]


def audio2_jobs():
    """Inline data: with a local file the client adds the file path to the request."""
    return [
        {
            'block': 'audio2',
            'model': model,
            'effort': 'low',
            'text': AUDIO_PROMPT,
            'wav': f'memo{clip}.wav',
            'inline': True,
        }
        for model, clip in ((ASTRA, 4), (LUNA_56, 4), (ASTRA, 1), (ASTRA, 2))
    ]


def facts_jobs():
    plan = (
        (1, False, (ASTRA, LUNA_56, SOL, LUNA_6)),
        (2, False, (ASTRA, LUNA_56)),
        (3, True, (ASTRA, LUNA_56)),
    )
    jobs = []
    for rep, guess, models in plan:
        text, ids = facts_prompt(rep, guess)
        for model in models:
            job = {'block': 'know', 'rep': rep, 'guess': guess, 'model': model, 'effort': 'high'}
            jobs.append({**job, 'text': text, 'ids': ids})
    return jobs


def task_jobs():
    tasks = load_material('puzzles.json')['tasks']
    jobs = []
    for level in range(1, 6):
        chosen = [task for task in tasks if task['level'] == level]
        questions = [f'T{number}) {task["q"]}' for number, task in enumerate(chosen, 1)]
        text = TASKS_PROMPT + '\n\n'.join(questions)
        ids = [task['id'] for task in chosen]
        for model in (ASTRA, LUNA_56):
            job = {'block': 'puzz', 'level': level, 'model': model, 'effort': 'medium'}
            jobs.append({**job, 'text': text, 'ids': ids})
    return jobs


def number_jobs():
    return [
        {'block': 'nums', 'rep': rep, 'model': model, 'effort': 'low', 'text': NUMBERS_PROMPT}
        for rep in range(1, 6)
        for model in (ASTRA, LUNA_56)
    ]


JOBS = {
    'meter': meter_jobs,
    'meterall': meterall_jobs,
    'audio': audio_jobs,
    'audio2': audio2_jobs,
    'know': facts_jobs,
    'puzz': task_jobs,
    'nums': number_jobs,
}
LONG_BLOCKS = ('puzz', 'nums')  # these stop early when the quota runs out


def build_jobs(blocks):
    """Requests of the chosen blocks, always in the same order."""
    return [job for block, build in JOBS.items() if block in blocks for job in build()]


def write_catalog(exe, home, folder, source=None):
    """Save the model catalog with equal settings for every model.

    Returns the path of the new catalog and the original values.
    """
    if source:
        text = Path(source).read_text(encoding='utf-8')
    else:
        command = [exe, 'debug', 'models']
        text = subprocess.run(command, env=child_env(home), capture_output=True, timeout=60).stdout
    catalog = json.loads(text)
    original = {}
    for model in catalog['models']:
        original[model['slug']] = {field: model.get(field) for field in CATALOG_FIELDS}
        model.update(CATALOG_OVERRIDES)
    path = folder / 'catalog_plain.json'
    path.write_text(json.dumps(catalog), encoding='utf-8')
    return path.resolve().as_posix(), original


def read_account(server):
    account = server.call('account/read').get('account') or {}
    return {field: value for field, value in account.items() if field in ('type', 'planType')}


def read_limits(server):
    return server.call('account/rateLimits/read').get('rateLimits') or {}


def read_limit_details(server):
    details = server.call('account/rateLimits/read')
    skipped = ('accountId', 'rateLimits')
    return {field: value for field, value in details.items() if field not in skipped}


def read_models(server):
    models = []
    for model in server.call('model/list', {'limit': 100, 'includeHidden': True})['data']:
        entry = {field: model.get(field) for field in MODEL_FIELDS}
        efforts = model.get('supportedReasoningEfforts', [])
        entry['efforts'] = [effort.get('reasoningEffort') for effort in efforts]
        models.append(entry)
    return models


def attempt(read, server):
    """A failed check goes to the log and does not stop the run."""
    try:
        return read(server)
    except Exception as error:
        return {'error': clean(str(error))[:300]}


def used_percent(limits):
    windows = [limits.get(name) or {} for name in ('primary', 'secondary')]
    return max(window.get('usedPercent') or 0 for window in windows)


def print_answer(job, answer):
    usage = answer['usage'] or {}
    engine = [engine_tokens(timing) for timing in answer['timing'] if 'payload' in timing]
    preview = answer['text'] or json.dumps(answer.get('error'), ensure_ascii=False)
    print(
        f'{job["block"]:6}{job["model"]:15}{answer["status"]!s:10}{answer["sec"]:7}s  '
        f'вход/движок {usage.get("inputTokens")}/{engine}  {preview[:70]!r}',
        flush=True,
    )


def run_jobs(server, log, jobs, workers, max_used):
    """Send the requests and log every answer."""
    stopped = threading.Event()

    def run_one(job):
        if stopped.is_set():
            return
        wav = MATERIALS / 'audio' / job['wav'] if job.get('wav') else None
        inline = job.get('inline', False)
        answer = server.ask(
            job['model'], job['effort'], job['text'], wav, INSTRUCTIONS, inline=inline
        )
        log.write({**job, 'r': answer})
        print_answer(job, answer)
        if job['block'] in LONG_BLOCKS:
            used = used_percent(attempt(read_limits, server))
            if used >= max_used:
                stopped.set()
                print('СТОП: израсходовано', used, '% лимита')

    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(run_one, jobs))


def ask_stock(args, rep, text, ids, model):
    """Control: plain `codex exec` with factory settings, as any user would run it."""
    settings = ['web_search="disabled"', 'model_reasoning_effort="high"']
    settings += [setting for setting in args.config if setting.startswith('model')]
    result = run_exec(args.codex, args.home, args.work, model, text, settings)
    answer = {
        'status': 'completed' if result.usage else 'failed',
        'text': result.text,
        'items': [item.get('type') for item in result.items],
        'usage': result.usage,
        'reroutes': [],
        'timing': [],
        'warnings': [str(i.get('message')) for i in result.items if i.get('type') == 'error'],
        'error': None if result.usage else clean(result.stderr[-600:]),
        'utc': utc_now(),
    }
    job = {'block': 'stock', 'rep': rep, 'guess': False, 'model': model, 'effort': 'high'}
    return {**job, 'text': text, 'ids': ids, 'r': answer}


def run_stock(args, log):
    """The questions of the `know` block and the public question from openai/codex#69659."""
    questions = ((4, *facts_prompt(4, guess=False)), ('public', PUBLIC_PROMPT, ['f1', 'f2']))
    for question in questions:
        with ThreadPoolExecutor(2) as pool:
            rows = list(pool.map(partial(ask_stock, args, *question), (ASTRA, LUNA_56)))
        for row in rows:
            log.write(row)
            preview = row['r']['text'] or row['r']['error'] or ''
            print('stock ', row['model'], row['r']['status'], repr(preview[:70]), flush=True)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--codex', required=True, help='path to codex.exe')
    parser.add_argument('--home', required=True, help='CODEX_HOME of the account')
    parser.add_argument('--work', required=True, help='empty working directory')
    parser.add_argument('--tag', default='run', help='name of the run')
    parser.add_argument('--blocks', default='pre,meter,audio,know')
    parser.add_argument('--parallel', type=int, default=2)
    parser.add_argument('--config', action='append', default=[], help='extra key=value setting')
    parser.add_argument('--max-used', type=float, default=80, help='quota limit in percent')
    parser.add_argument('--catalog', help='model catalog file, dry runs only')
    return parser.parse_args()


def main():
    args = parse_args()
    blocks = args.blocks.split(',')
    folder = run_path(args.tag)
    folder.mkdir(parents=True)
    Path(args.work).mkdir(parents=True, exist_ok=True)
    save_sources(folder, 'run.py', 'codex_client.py', 'common.py')

    catalog_path, catalog = write_catalog(args.codex, args.home, folder, args.catalog)
    settings = [*SETTINGS, f'model_catalog_json="{catalog_path}"', *args.config]
    server_log = folder / 'server_stderr.log'
    with (
        AppServer(args.codex, args.home, args.work, server_log, settings) as server,
        JsonlLog(folder / 'raw.jsonl') as log,
    ):
        preflight = {
            'catalog': catalog,
            'client': server.info.get('userAgent'),
            'exe_sha256': hashlib.sha256(Path(args.codex).read_bytes()).hexdigest(),
            'account': attempt(read_account, server),
            'limits_before': attempt(read_limits, server),
            'limits_full': attempt(read_limit_details, server),
            'models': attempt(read_models, server),
        }
        run_jobs(server, log, build_jobs(blocks), args.parallel, args.max_used)
        if 'stock' in blocks:
            run_stock(args, log)

        notices = ('configWarning', 'warning', 'deprecationNotice', 'model/rerouted')
        preflight['limits_after'] = attempt(read_limits, server)
        preflight['loose'] = sorted({message['method'] for message in server.loose})
        preflight['notes'] = [m['params'] for m in server.loose if m['method'] in notices]
    text = clean(json.dumps(preflight, ensure_ascii=False, indent=1))
    (folder / 'preflight.json').write_text(text, encoding='utf-8')
    print(folder)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
