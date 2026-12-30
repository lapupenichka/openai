"""Measure quota usage: the same story prompts under GPT-5.6 Luna, then under GPT-6.3 Astra.

Decision rule: PREREG.md, addendum 1. No other requests may run on the account during the measurement.
Usage: python quota.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR
"""
import argparse, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from codex_client import AppServer
from run import A, BASE, L56, OFF, catalog

TOPICS = ['a lighthouse keeper who repairs an old radio', 'two sisters opening a bakery in a mountain village', 'a train conductor on the last night route', 'a gardener who finds a box of letters', 'a ferry captain waiting out a storm', 'a watchmaker and his impatient apprentice']


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ('--codex', '--home', '--work')]; ap.add_argument('--config', action='append', default=[]); a = ap.parse_args()
    out = Path(__file__).resolve().parent.parent / 'runs' / f"{time.strftime('%Y%m%d_%H%M%SZ', time.gmtime())}_quota"; out.mkdir(parents=True); cat, _ = catalog(a.codex, a.home, out, None)
    S = AppServer(a.codex, a.home, a.work, out / 'server_stderr.log', OFF + [f'model_catalog_json="{cat}"'] + a.config); (out / 'quota.py.used').write_bytes(Path(__file__).read_bytes()); raw = open(out / 'raw.jsonl', 'a', encoding='utf-8')

    def lim(name):
        r = S.call('account/rateLimits/read')['rateLimits']; v = {k: r[k]['usedPercent'] for k in ('primary', 'secondary')} | {'resetsAt': r['primary']['resetsAt']}
        raw.write(json.dumps({'limit': name, 'utc': time.strftime('%H:%M:%S', time.gmtime()), **v}) + '\n'); raw.flush(); print(f"{name:22} 5 часов {v['primary']}%  неделя {v['secondary']}%", flush=True); return v

    def phase(m):
        def one(t):
            r = S.ask(m, 'low', f'Write a complete short story of about 2500 words about {t}. Output only the story.', None, BASE); raw.write(json.dumps({'block': 'quota', 'model': m, 'topic': t, 'r': r}, ensure_ascii=False) + '\n'); raw.flush(); return r
        with ThreadPoolExecutor(3) as ex: rs = list(ex.map(one, TOPICS))
        u = [r['usage'] or {} for r in rs]; print(f"  {m}: ответов {sum(r['status'] == 'completed' for r in rs)}, вход {sum(x.get('inputTokens', 0) for x in u)}, выход {sum(x.get('outputTokens', 0) for x in u)} (размышления {sum(x.get('reasoningOutputTokens', 0) for x in u)})", flush=True)
        time.sleep(15); return sum(x.get('outputTokens', 0) for x in u)
    b = lim('до'); tl = phase(L56); m = lim('после Luna 5.6'); ta = phase(A); e = lim('после "Astra 6.3"'); S.close(); raw.close()
    dl, da = m['primary'] - b['primary'], e['primary'] - m['primary']; ok = b['resetsAt'] // 60 == e['resetsAt'] // 60 and tl and .7 <= ta / tl <= 1.43
    res = 'замер негоден (сброс окна или разный объём)' if not ok else 'СПИСЫВАЮТ КАК ЗА ДОРОГУЮ МОДЕЛЬ' if da >= dl + 4 and da >= 4 * max(dl, 1) else 'списывают одинаково' if da <= dl + 1 else 'неясно'
    print(f'\nсписано: Luna {dl} п.п. за {tl} токенов, "Astra" {da} п.п. за {ta} токенов\nПО ПРАВИЛУ: {res}\n{out}')


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
