"""Controlled check of the matching stories. Decision rule: PREREG.md, addendum 3.

Usage: python stories_pair.py AFFECTED_RUN_DIR HEALTHY_RUN_DIR
"""
import itertools, json, sys
from pathlib import Path
from stories import run, words

A, L, MIN = 'gpt-6.3-astra', 'gpt-5.6-luna', 12


def load(d): return {(r['model'], r['topic']): r['r']['text'] for r in map(json.loads, open(Path(d) / 'raw.jsonl', encoding='utf-8')) if 'r' in r and r['r']['status'] == 'completed'}


def main(b, g):
    B, G = load(b), load(g); tp = list(dict.fromkeys(t for _, t in B)); S = {'«Astra» проблемного': (B, A), 'Luna проблемного': (B, L), 'Astra здорового': (G, A), 'Luna здорового': (G, L)}; n = {}
    print(f'Самый длинный общий кусок рассказов на одну тему, слов подряд. Совпадение: от {MIN}.\nТемы: {"; ".join(tp)}\n')
    for x, y in itertools.combinations(S, 2):
        r = [run(words(S[x][0].get((S[x][1], t), '')), words(S[y][0].get((S[y][1], t), ''))) for t in tp]; n[x, y] = sum(k >= MIN for k, _ in r); print(f'{x:21} и {y:18} {[k for k, _ in r]}  совпадений {n[x, y]} из {len(tp)}'); [print(f'      "{s}"') for k, s in r if k >= MIN]
    q, p, a, l = S; luna, real, clean = n[q, l], n[q, a], n[p, a] == 0 and n[a, l] == 0
    print('\nПО ПРАВИЛУ:', 'ПИШЕТ КАК LUNA 5.6, А НЕ КАК НАСТОЯЩАЯ ASTRA' if luna and not real and clean else 'ПИШЕТ КАК НАСТОЯЩАЯ ASTRA' if real and not luna and clean else 'НЕЯСНО')


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(*sys.argv[1:3])
