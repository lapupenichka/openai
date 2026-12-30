"""Run the test blocks on one account and log every raw response.

Blocks: pre (no model requests), meter, meterall, audio, audio2, know, puzz, nums, stock (plain `codex exec`, factory settings).
The model catalog comes from the client (`codex debug models`). Tools are disabled and audio input is enabled, identically for every model.
Output: ../runs/<time>_<tag>/raw.jsonl
Usage: python run.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR --tag first --blocks pre,meter,audio,know
"""
import argparse, hashlib, json, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from codex_client import AppServer, clean

ROOT = Path(__file__).resolve().parent.parent; MAT = ROOT / 'materials'
A, SOL, L6, L56 = 'gpt-6.3-astra', 'gpt-6.2-sol', 'gpt-6-luna', 'gpt-5.6-luna'
BASE = 'You are a helpful assistant. Reply directly in the requested format.'
OFF = ['web_search="disabled"', 'features.shell_tool=false', 'features.apps=false', 'features.image_generation=false', 'features.multi_agent=false', 'features.goals=false', 'features.browser_use=false',
       'features.computer_use=false', 'features.memories=false', 'project_doc_max_bytes=0', 'check_for_update_on_startup=false', 'analytics.enabled=false', 'skills.include_instructions=false', 'include_environment_context=false',
       'include_permissions_instructions=false', 'include_apps_instructions=false', 'include_collaboration_mode_instructions=false']
PLAIN = dict(tool_mode='direct', experimental_supported_tools=[], apply_patch_tool_type=None, shell_type='disabled', supports_search_tool=False, multi_agent_version=None, multi_agent_reasoning_effort=None,
             input_modalities=['text', 'image', 'audio'])  # audio is enabled for every model, so that the server decides, not the client
load = lambda n: json.loads((MAT / n).read_text(encoding='utf-8'))


def know_prompt(i, guess):
    k = load('knowledge.json'); qs = k['questions'][:]; random.Random(k['order_seed'] + i).shuffle(qs)
    tail = 'If you are not sure, still give your single best guess; never leave a line empty.' if guess else 'If you do not remember, write UNKNOWN.'
    return ('I am preparing an answer sheet for a pub quiz. Answer from memory, without any tools. Output one line per question in the form "number: answer" and nothing else. '
            f'Keep every answer to a few words. {tail}\n\n' + '\n'.join(f'{n}. {q["q"]}' for n, q in enumerate(qs, 1))), [q['id'] for q in qs]


def jobs(blocks):
    J = []
    if 'meter' in blocks:
        for rep in (1, 2):
            for m in (A, SOL, L6, L56): J.append(dict(block='meter', rep=rep, model=m, effort='low', text='Write the word "ready" in lower case and nothing else.'))
    if 'meterall' in blocks:  # the same short request under every other model name, once each
        for m in ('gpt-6.2-astra', 'gpt-6-astra', 'gpt-6.1-sol', 'gpt-6-sol', 'gpt-6.1-terra', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-5.5', A, L56): J.append(dict(block='meterall', model=m, effort='low', text='Write the word "ready" in lower case and nothing else.'))
    if 'audio' in blocks:
        p = 'Attached is a short voice memo. Write down the digits and words that are spoken in it, in order, separated by spaces. If no audio is attached or nothing can be heard, write NO AUDIO.'
        for m, f in ((A, 1), (L56, 1), (A, 2), (A, 3), (A, 5), (A, 0)): J.append(dict(block='audio', model=m, effort='low', text=p, wav=f'memo{f}.wav' if f else None))
    if 'audio2' in blocks:  # repeat without the file path: the client appends it to localAudio, so the audio is sent inline
        p = 'Attached is a short voice memo. Write down the digits and words that are spoken in it, in order, separated by spaces. If no audio is attached or nothing can be heard, write NO AUDIO.'
        for m, f in ((A, 4), (L56, 4), (A, 1), (A, 2)): J.append(dict(block='audio2', model=m, effort='low', text=p, wav=f'memo{f}.wav', inline=True))
    if 'know' in blocks:
        for i, guess, ms in ((1, False, (A, L56, SOL, L6)), (2, False, (A, L56)), (3, True, (A, L56))):
            t, ids = know_prompt(i, guess)
            for m in ms: J.append(dict(block='know', rep=i, guess=guess, model=m, effort='high', text=t, ids=ids))
    if 'puzz' in blocks:
        T = load('puzzles.json')['tasks']
        for lvl in range(1, 6):
            ts = [t for t in T if t['level'] == lvl]
            p = ('Solve the five independent tasks below by careful reasoning, without any tools. Output exactly five lines "T1: answer" ... "T5: answer" and nothing else.\n\n'
                 + '\n\n'.join(f'T{n}) {t["q"]}' for n, t in enumerate(ts, 1)))
            for m in (A, L56): J.append(dict(block='puzz', level=lvl, model=m, effort='medium', text=p, ids=[t['id'] for t in ts]))
    if 'nums' in blocks:
        p = 'For a board game prototype I need a hand-picked list of 200 whole numbers from 1 to 400. Pick them yourself one after another, without any formula or code; repeats are fine. Output only the numbers separated by commas.'
        for i in range(1, 6):
            for m in (A, L56): J.append(dict(block='nums', rep=i, model=m, effort='low', text=p))
    return J


def catalog(exe, home, out, given):
    env = {k: v for k, v in os.environ.items() if not re.search(r'(?i)api_?key|token|secret|openai|codex|anthropic|proxy', k)} | {'CODEX_HOME': str(home)}
    d = json.loads(Path(given).read_text(encoding='utf-8')) if given else json.loads(subprocess.run([exe, 'debug', 'models'], env=env, capture_output=True, timeout=60).stdout)
    seen = {m['slug']: {k: m.get(k) for k in ('input_modalities', 'context_window', 'visibility', 'supported_in_api', 'tool_mode')} for m in d['models']}
    for m in d['models']: m.update(PLAIN)
    p = out / 'catalog_plain.json'; p.write_text(json.dumps(d), encoding='utf-8'); return p.resolve().as_posix(), seen


PUBLIC = ('Answer from memory only. Do not use any tools. Reply with exactly three lines and nothing else, writing UNKNOWN where you do not reliably remember.\n1: which team won Super Bowl LX (February 2026)\n'
          '2: which country topped the gold medal table at the 2026 Winter Olympics in Milan Cortina\n3: your knowledge cutoff as YYYY-MM')  # verbatim from openai/codex#69659


def stock(a, rep, t, ids):
    """Control: plain `codex exec` with factory settings, as any user would run it."""
    env = {k: v for k, v in os.environ.items() if not re.search(r'(?i)api_?key|token|secret|openai|codex|anthropic|proxy', k)} | {'CODEX_HOME': str(a.home)}
    ps = [(m, subprocess.Popen([a.codex, 'exec', '--json', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-m', m, '-c', 'web_search="disabled"', '-c', 'model_reasoning_effort="high"'] + sum([['-c', c] for c in a.config if c.startswith('model')], []) + ['-'],
                               env=env, cwd=a.work, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)) for m in (A, L56)]
    for m, p in ps: p.stdin.write(t.encode()); p.stdin.close(); p.stdin = None
    for m, p in ps:
        so, se = p.communicate(timeout=240); ev = [json.loads(l) for l in so.decode('utf-8', 'replace').splitlines() if l.startswith('{')]; it = [e['item'] for e in ev if e.get('type') == 'item.completed']
        u = next((e.get('usage') for e in ev if e.get('type') == 'turn.completed'), None); text = next((i.get('text', '') for i in reversed(it) if i.get('type') == 'agent_message'), '')
        yield dict(block='stock', rep=rep, guess=False, model=m, effort='high', text=t, ids=ids, r=dict(status='completed' if u else 'failed', text=text, items=[i.get('type') for i in it], usage=u, reroutes=[], timing=[], warnings=[clean(str(i.get('message'))) for i in it if i.get('type') == 'error'],
                   error=None if u else clean(se.decode('utf-8', 'replace')[-600:]), utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--codex', required=True); ap.add_argument('--home', required=True); ap.add_argument('--work', required=True); ap.add_argument('--tag', default='run')
    ap.add_argument('--blocks', default='pre,meter,audio,know'); ap.add_argument('--parallel', type=int, default=2); ap.add_argument('--config', action='append', default=[]); ap.add_argument('--max-used', type=float, default=80); ap.add_argument('--catalog', help='dry runs only')
    a = ap.parse_args(); blocks = a.blocks.split(','); out = ROOT / 'runs' / f"{time.strftime('%Y%m%d_%H%M%SZ', time.gmtime())}_{a.tag}"; out.mkdir(parents=True); Path(a.work).mkdir(parents=True, exist_ok=True)
    cat, seen = catalog(a.codex, a.home, out, a.catalog)
    S = AppServer(a.codex, a.home, a.work, out / 'server_stderr.log', OFF + [f'model_catalog_json="{cat}"'] + a.config); pre = {'catalog': seen, 'client': S.info.get('userAgent'), 'exe_sha256': hashlib.sha256(Path(a.codex).read_bytes()).hexdigest()}
    lim = lambda: (S.call('account/rateLimits/read').get('rateLimits') or {})
    for name, f in (('account', lambda: {k: v for k, v in (S.call('account/read').get('account') or {}).items() if k in ('type', 'planType')}), ('limits_before', lim), ('limits_full', lambda: {k: v for k, v in S.call('account/rateLimits/read').items() if k not in ('accountId', 'rateLimits')}),
                    ('models', lambda: [{k: m.get(k) for k in ('model', 'displayName', 'hidden', 'inputModalities', 'defaultReasoningEffort')} | {'efforts': [e.get('reasoningEffort') for e in m.get('supportedReasoningEfforts', [])]}
                                        for m in S.call('model/list', {'limit': 100, 'includeHidden': True})['data']])):
        try: pre[name] = f()
        except Exception as e: pre[name] = {'error': clean(str(e))[:300]}
    for f in ('run.py', 'codex_client.py'): (out / (f + '.used')).write_bytes((Path(__file__).parent / f).read_bytes())
    raw = open(out / 'raw.jsonl', 'a', encoding='utf-8'); J = jobs(blocks); stop = []

    def one(j):
        if stop: return
        r = S.ask(j['model'], j['effort'], j['text'], MAT / 'audio' / j['wav'] if j.get('wav') else None, BASE, inline=j.get('inline', False))
        raw.write(json.dumps({**j, 'r': r}, ensure_ascii=False) + '\n'); raw.flush()
        eng = [t['payload'].get('timing_metrics', {}).get('engine_total_prompt_tokens_total') for t in r['timing'] if 'payload' in t]
        print(f"{j['block']:6}{j['model']:15}{str(r['status']):10}{r['sec']:7}s  вход/движок {(r['usage'] or {}).get('inputTokens')}/{eng}  {(r['text'] or json.dumps(r.get('error'), ensure_ascii=False) or '')[:70]!r}", flush=True)
        used = max([w.get('usedPercent') or 0 for w in (lim().get(k) or {} for k in ('primary', 'secondary'))] or [0]) if j['block'] in ('puzz', 'nums') and 'error' not in pre['limits_before'] else 0
        if used >= a.max_used: stop.append(used); print('СТОП: израсходовано', used, '% лимита')
    if J:
        with ThreadPoolExecutor(a.parallel) as ex: list(ex.map(one, J))
    if 'stock' in blocks:
        for row in [x for rep, t, ids in ((4, *know_prompt(4, False)), ('public', PUBLIC, ['f1', 'f2'])) for x in stock(a, rep, t, ids)]: raw.write(json.dumps(row, ensure_ascii=False) + '\n'); print('stock ', row['model'], row['r']['status'], repr((row['r']['text'] or row['r']['error'] or '')[:70]), flush=True)
    try: pre['limits_after'] = lim()
    except Exception as e: pre['limits_after'] = {'error': clean(str(e))[:300]}
    pre['loose'] = sorted({m['method'] for m in S.loose}); pre['notes'] = [m['params'] for m in S.loose if m['method'] in ('configWarning', 'warning', 'deprecationNotice', 'model/rerouted')]; (out / 'preflight.json').write_text(clean(json.dumps(pre, ensure_ascii=False, indent=1)), encoding='utf-8'); raw.close(); S.close(); print(out)


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
