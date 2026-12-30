"""Second quota measurement, 12 stories per model. Decision rule: PREREG.md, addendum 4.

Usage: python quota2.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR
"""
import argparse, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from codex_client import AppServer
from quota import TOPICS
from run import A, BASE, L56, OFF, catalog

MORE = ['a violin maker who loses her hearing', 'two brothers digging a well in a dry valley', 'a night nurse on New Year\'s Eve', 'a beekeeper teaching his granddaughter', 'a mapmaker sent to an island that is not on any map', 'an old projectionist closing a small cinema']


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ('--codex', '--home', '--work')]; ap.add_argument('--config', action='append', default=[]); a = ap.parse_args(); topics = TOPICS + MORE
    out = Path(__file__).resolve().parent.parent / 'runs' / f"{time.strftime('%Y%m%d_%H%M%SZ', time.gmtime())}_quota2"; out.mkdir(parents=True); cat, _ = catalog(a.codex, a.home, out, None)
    S = AppServer(a.codex, a.home, a.work, out / 'server_stderr.log', OFF + [f'model_catalog_json="{cat}"'] + a.config); (out / 'quota2.py.used').write_bytes(Path(__file__).read_bytes()); raw = open(out / 'raw.jsonl', 'a', encoding='utf-8')

    def lim(name):
        r = S.call('account/rateLimits/read')['rateLimits']; v = {k: r[k]['usedPercent'] for k in ('primary', 'secondary')} | {'resetsAt': r['primary']['resetsAt']}
        raw.write(json.dumps({'limit': name, 'utc': time.strftime('%H:%M:%S', time.gmtime()), **v}, ensure_ascii=False) + '\n'); raw.flush(); print(f"{time.strftime('%H:%M:%S', time.gmtime())} {name:18} 5 часов {v['primary']}%  неделя {v['secondary']}%", flush=True); return v

    def phase(m):
        def one(t):
            r = S.ask(m, 'low', f'Write a complete short story of about 2500 words about {t}. Output only the story.', None, BASE); raw.write(json.dumps({'block': 'quota2', 'model': m, 'topic': t, 'r': r}, ensure_ascii=False) + '\n'); raw.flush(); return r
        with ThreadPoolExecutor(4) as ex: rs = list(ex.map(one, topics))
        n = sum((r['usage'] or {}).get('outputTokens', 0) for r in rs); print(f"  {m}: ответов {sum(r['status'] == 'completed' for r in rs)} из {len(topics)}, выход {n}", flush=True); time.sleep(20); return n
    b = lim('до'); tl = phase(L56); m = lim('после Luna 5.6'); ta = phase(A); e = lim('после «Astra 6.3»'); S.close(); raw.close()
    dl, da = m['primary'] - b['primary'], e['primary'] - m['primary']; ok = b['resetsAt'] // 60 == e['resetsAt'] // 60 and tl and .7 <= ta / tl <= 1.43
    res = f'Luna {dl} п.п. за {tl} токенов, «Astra» {da} п.п. за {ta} токенов\n' + (f'ПО ПРАВИЛУ: минимум в {((da - 1) / ta) / ((dl + 1) / tl):.2f} раза больше' if ok else 'ПО ПРАВИЛУ: замер негоден'); (out / 'result.txt').write_text(res + '\n', encoding='utf-8'); print(res)


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
