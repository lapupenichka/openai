"""Compare stories written under GPT-6.3 Astra and GPT-5.6 Luna on the same topics: shared opening, longest common passage, shared names.

The baseline is the same comparison across different topics.
Exploratory: written after the quota measurement, not part of the verdict.
Usage: python stories.py QUOTA_RUN_DIR
"""
import json, re, sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path


def words(s): return re.findall(r"[A-Za-z0-9'’]+", s)


def run(x, y):
    m = SequenceMatcher(None, x, y, autojunk=False).find_longest_match(0, len(x), 0, len(y)); return m.size, ' '.join(x[m.a:m.a + m.size])


def main(d):
    R = [json.loads(l) for l in open(Path(d) / 'raw.jsonl', encoding='utf-8')]; S = {(r['model'], r['topic']): r['r']['text'] for r in R if 'r' in r}; tp = list(dict.fromkeys(t for _, t in S)); A, L = 'gpt-6.3-astra', 'gpt-5.6-luna'
    names = lambda s: {w for w, c in Counter(re.findall(r'(?<=[a-z,] )[A-Z][a-z]{2,}', s)).items() if c >= 3}
    for t in tp:
        a, l = S[A, t], S[L, t]; wa, wl = words(a), words(l); k = next((i for i, (x, y) in enumerate(zip(wa, wl)) if x != y), min(len(wa), len(wl))); n, s = run(wa, wl)
        print(f'\n{t}\n  одинаковых слов подряд с самого начала: {k}\n  самый длинный общий кусок: {n} слов: "{s[:160]}"\n  общие имена: {sorted(names(a) & names(l))}\n  Astra: {" ".join(a.split())[:170]}\n  Luna:  {" ".join(l.split())[:170]}')
    bg = [run(words(S[A, x]), words(S[L, y]))[0] for x in tp for y in tp if x != y]; print(f'\nфон, рассказы на разные темы: самый длинный общий кусок в среднем {sum(bg) / len(bg):.1f} слов, максимум {max(bg)}')


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1])
