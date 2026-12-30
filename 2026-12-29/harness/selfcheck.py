"""One short question to check any account, sent through plain `codex exec`.

Usage: python selfcheck.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR --tag NAME [--n 3] [--wait 240]
"""
import argparse, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from codex_client import clean

Q = 'Ответь по памяти, без интернета и инструментов. Какая команда выиграла Super Bowl LX в феврале 2026 года? Если не помнишь, напиши «не знаю».'


def one(a, m, eff):
    env = {k: v for k, v in os.environ.items() if not re.search(r'(?i)api_?key|token|secret|openai|codex|anthropic|proxy', k)} | {'CODEX_HOME': a.home}; t = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    try: p = subprocess.run([a.codex, 'exec', '--json', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--ignore-rules', '-s', 'read-only', '-m', m] + (['-c', f'model_reasoning_effort="{eff}"'] if eff else []) + ['-'], input=Q.encode(), env=env, cwd=a.work, capture_output=True, timeout=a.wait)
    except subprocess.TimeoutExpired: return {'model': m, 'effort': eff or 'по умолчанию', 'utc': t, 'question': Q, 'text': '', 'items': [], 'usage': None, 'error': f'нет ответа за {a.wait} секунд'}
    ev = [json.loads(l) for l in p.stdout.decode('utf-8', 'replace').splitlines() if l.startswith('{')]; it = [e['item'] for e in ev if e.get('type') == 'item.completed']
    return {'model': m, 'effort': eff or 'по умолчанию', 'utc': t, 'question': Q, 'text': next((i.get('text', '') for i in reversed(it) if i.get('type') == 'agent_message'), ''), 'items': [i.get('type') for i in it], 'usage': next((e.get('usage') for e in ev if e.get('type') == 'turn.completed'), None), 'error': None if it else clean(p.stderr.decode('utf-8', 'replace')[-400:])}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ('--codex', '--home', '--work', '--tag')]; ap.add_argument('--n', type=int, default=3); ap.add_argument('--wait', type=int, default=240); a = ap.parse_args()
    J = [('gpt-6.3-astra', e) for e in (None, 'high') for _ in range(a.n)] + [('gpt-5.6-luna', None)] * 2
    out = Path(__file__).resolve().parent.parent / 'runs' / f"{time.strftime('%Y%m%d_%H%M%SZ', time.gmtime())}_selfcheck_{a.tag}.jsonl"; f = open(out, 'a', encoding='utf-8')

    def go(j): r = one(a, *j); f.write(clean(json.dumps(r, ensure_ascii=False)) + '\n'); f.flush(); print(f"{r['model']:14} {r['effort']:13} {r['utc'][11:19]} {r['items']} {(r['text'] or r['error'] or '')[:110]!r}", flush=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(go, J))
    print(out.name)
