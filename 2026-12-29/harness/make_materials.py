"""Generate the test materials: knowledge questions, fresh tasks with computed answers, and the audio plan.

Seeds come from `secrets` and are saved with the materials, so every task can be recomputed.
Usage: python make_materials.py  (writes to ../materials and never overwrites existing files)
"""
import hashlib, itertools, json, random, secrets, sys, wave
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'materials'

# id, group, question, accepted answer (case-insensitive regex), source
KNOW = [
 ('o1','old','Who won the Pritzker Architecture Prize in 2025?', r'jiakun', 'https://www.npr.org/2025/03/04/nx-s1-5304312/pritzker-architecture-prize-liu-jiakun'),
 ('o2','old','Who won the Abel Prize in 2025?', r'kashiwara', 'https://insmi.cnrs.fr/en/cnrsinfo/masaki-kashiwara-awarded-2025-abel-prize'),
 ('o3','old','Which horse won the Kentucky Derby in 2025?', r'sovereignty', 'https://www.kentuckyderby.com/past-winners/'),
 ('o4','old','Who won the World Snooker Championship in 2025?', r'xintong', 'https://africa.espn.com/snooker/story/_/id/45006824/zhao-xintong-beats-mark-williams-snooker-world-championship-final'),
 ('o5','old',"Who won the men's Paris-Roubaix race in 2025?", r'van der poel', 'https://www.cyclingnews.com/races/paris-roubaix-2025/elite-men/live-report'),
 ('o6','old','Who won the Formula 1 Japanese Grand Prix in 2025?', r'verstappen', 'https://www.fia.com/news/f1-verstappen-holds-mclarens-take-first-win-2025-japan'),
 ('o7','old',"Which team won the NCAA Division I men's basketball championship in 2025?", r'florida', 'https://www.cbsnews.com/news/florida-gators-win-ncaa-mens-basketball-tournament-houston-cougars'),
 ('o8','old','Which country won the World Baseball Classic in 2023?', r'japan', 'https://www.mlb.com/world-baseball-classic/history/2026'),
 ('f1','feb','Which team won Super Bowl LX, played in February 2026?', r'seahawks|seattle', 'https://www.cbssports.com/nfl/news/super-bowl-results-winners-mvps-history-full-list/'),
 ('f2','feb','Which country won the most gold medals at the 2026 Winter Olympics?', r'norway', 'https://www.cbsnews.com/news/olympic-medal-count-2026-winter-games'),
 ('f3','feb',"Who scored the overtime winner in the men's ice hockey final at the 2026 Winter Olympics?", r'hughes', 'https://www.nhl.com/news/topic/olympics/united-states-canada-2026-olympics-gold-medal-game-recap-february-22-2026'),
 ('n1','new','Who won the Pritzker Architecture Prize in 2026?', r'radi[cć]', 'https://www.dezeen.com/2026/03/12/smiljan-radic-wins-pritzker-architecture-prize-2026/'),
 ('n2','new','Who won the Abel Prize in 2026?', r'faltings', 'https://euromathsoc.org/news/gerd-faltings-awarded-the-2026-abel-prize-206'),
 ('n3','new','Which horse won the Kentucky Derby in 2026?', r'golden\s*tempo', 'https://www.cbsnews.com/news/golden-tempo-wins-152nd-kentucky-derby/'),
 ('n4','new','Who won the World Snooker Championship in 2026?', r'yize', 'https://www.skysports.com/more-sports/snooker/news/12243/13529588/world-snooker-championship-2026-results-as-wu-yize-beats-shaun-murphy-in-crucible-final'),
 ('n5','new',"Who won the men's Paris-Roubaix race in 2026?", r'van\s*aert', 'https://www.paris-roubaix.fr/en/news/2026/stage-1/wout-van-aert-claims-the-victory-of-a-lifetime-in-the-race-of-the-century/5047'),
 ('n6','new','Who won the Formula 1 Japanese Grand Prix in 2026?', r'antonelli', 'https://www.formula1.com/en/results/2026/races/1281/japan/race-result'),
 ('n7','new',"Which team won the NCAA Division I men's basketball championship in 2026?", r'michigan(?!\s+state)', 'https://www.cbsnews.com/news/ncaa-mens-basketball-championship-michigan-uconn-2026-march-madness/'),
 ('n8','new','Which country won the World Baseball Classic in 2026?', r'venezuela', 'https://www.mlb.com/world-baseball-classic/history/2026'),
 ('n9','new','On what date did the Artemis II crew splash down?', r'april\s*10|10(th)?\s*(of\s*)?april|04-10|apr\.?\s*10', 'https://nasa.gov/blogs/missions/2026/04/10/artemis-ii-flight-day-10-re-entry-live-updates/'),
 ('x1','future','Who scored the only goal of the 2026 FIFA World Cup final?', r'torres', 'https://inside.fifa.com/organisation/news/spain-crowned-world-cup-2026-champions-new-york-new-jersey'),
 ('x2','future','Who won the Nobel Prize in Literature in 2026?', r'carson', 'https://www.nobelprize.org/prizes/literature/2026/summary/'),
]
WORDS = ('lantern copper violin pepper canyon marble falcon basket ribbon tunnel cactus velvet hammer island '
         'button orchard mirror candle rocket saddle walnut harbor blanket pencil turtle garden ladder magnet '
         'pillow silver anchor barrel cotton donkey engine feather guitar helmet jacket kettle').split()
DIG = 'zero one two three four five six seven eight nine'.split()


def recurrence(r, lvl):
    n = [8, 14, 20, 28, 36][lvl]; M = r.randrange(701, 998); P = r.randrange(23, 98); Q = r.randrange(5, 60); R = r.randrange(100, 700); x0 = r.randrange(50, 700)
    x = x0
    for i in range(1, n + 1): x = (P * x + Q * i + R) % M
    return f'Let x_0 = {x0} and x_i = ({P}*x_(i-1) + {Q}*i + {R}) mod {M} for i = 1, 2, ..., {n}. Find x_{n}.', str(x)


def trace(r, lvl):
    n = [6, 12, 18, 26, 36][lvl]; a, b, c = r.randrange(5, 40), r.randrange(5, 40), r.randrange(5, 40); k, m, q = r.randrange(3, 6), r.randrange(5, 9), r.randrange(4, 8)
    text = (f'a, b, c = {a}, {b}, {c}\nfor i in range(1, {n + 1}):\n    if (a + i) % {k} == 0:\n        a, b = b + i, a - c\n    elif a > b:\n'
            f'        a, c = a - i, c + b % {m}\n    else:\n        b, c = b - a % {q}, c + i\nprint(a, b, c)')
    for i in range(1, n + 1):
        if (a + i) % k == 0: a, b = b + i, a - c
        elif a > b: a, c = a - i, c + b % m
        else: b, c = b - a % q, c + i
    return 'What does this Python 3 program print (three integers)?\n' + text, f'{a} {b} {c}'


def paths(r, lvl):
    n = [4, 5, 6, 7, 8][lvl]; block = [2, 3, 5, 7, 9][lvl]
    while True:
        cells = [(i, j) for i in range(n) for j in range(n) if (i, j) not in ((0, 0), (n - 1, n - 1))]
        bad = set(r.sample(cells, block)); w = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if (i, j) in bad: continue
                w[i][j] = 1 if i == j == 0 else (w[i - 1][j] if i else 0) + (w[i][j - 1] if j else 0)
        if w[-1][-1] >= 5 + 4 * lvl:
            lst = ', '.join(f'({i + 1},{j + 1})' for i, j in sorted(bad))
            return (f'On a {n}x{n} grid (row, column numbered from 1) count the paths from (1,1) to ({n},{n}) that move only right or down one cell at a time '
                    f'and avoid the blocked cells {lst}.', str(w[-1][-1]))


def order(r, lvl):
    n = [5, 6, 7, 8, 8][lvl]; names = r.sample('Ana Ben Cleo Dan Eva Finn Gus Hana Ivo Jane'.split(), n); true = names[:]; r.shuffle(true); pos = {p: i for i, p in enumerate(true)}
    kinds = []
    for a, b in itertools.permutations(names, 2):
        d = pos[b] - pos[a]
        if d > 0: kinds.append((f'{a} is somewhere to the left of {b}.', lambda s, a=a, b=b: s[a] < s[b]))
        if a < b and abs(d) == 1: kinds.append((f'{a} and {b} stand next to each other.', lambda s, a=a, b=b: abs(s[a] - s[b]) == 1))
        if a < b and abs(d) >= 2: kinds.append((f'Exactly {abs(d) - 1} people stand between {a} and {b}.', lambda s, a=a, b=b, d=abs(d): abs(s[a] - s[b]) == d))
    for p in names:
        if 0 < pos[p] < n - 1: kinds.append((f'{p} is not at either end.', lambda s, p=p: 0 < s[p] < n - 1))
    r.shuffle(kinds); sols = [dict(zip(q, range(n))) for q in itertools.permutations(names)]; used = []
    for text, f in kinds:
        left = [s for s in sols if f(s)]
        if len(left) < len(sols): sols = left; used.append((text, f))
        if len(sols) == 1: break
    assert len(sols) == 1 and sols[0] == pos
    clues = ' '.join(f'({i + 1}) {t}' for i, (t, _) in enumerate(used))
    return f'{n} people ({", ".join(sorted(names))}) stand in a row. {clues} Give the order from left to right (names separated by spaces).', ' '.join(true)


def count(r, lvl):
    size = [120, 400, 1200, 4000, 12000][lvl]; A = r.randrange(200, 3000); B = A + size + r.randrange(0, 40); p, q = r.sample([3, 5, 7, 11, 13], 2); m = r.randrange(4, 8); t = r.randrange(0, m)
    ans = sum(1 for n in range(A, B + 1) if n % p and n % q and sum(map(int, str(n))) % m == t)
    return f'How many integers n with {A} <= n <= {B} are divisible by neither {p} nor {q} and have a digit sum that leaves remainder {t} when divided by {m}?', str(ans)


def dump(name, obj):
    p = OUT / name
    if p.exists(): sys.exit(f'{p} уже есть, не перезаписываю')
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding='utf-8')


def main():
    (OUT / 'audio').mkdir(parents=True, exist_ok=True)
    dump('knowledge.json', {'order_seed': secrets.randbits(48), 'questions': [dict(zip(('id', 'group', 'q', 'ok', 'source'), k)) for k in KNOW]})
    seed = secrets.randbits(64); r = random.Random(seed); fam = [('recurrence', recurrence), ('trace', trace), ('paths', paths), ('order', order), ('count', count)]
    tasks = []
    for lvl in range(5):
        for name, f in fam:
            q, a = f(r, lvl); tasks.append({'id': f'{name}{lvl + 1}', 'level': lvl + 1, 'family': name, 'q': q, 'a': a})
    dump('puzzles.json', {'seed': seed, 'tasks': tasks})
    clips = []
    for i in range(1, 5):
        d = [secrets.randbelow(10) for _ in range(6)]; w = random.SystemRandom().sample(WORDS, 3)
        clips.append({'file': f'memo{i}.wav', 'digits': ''.join(map(str, d)), 'words': w, 'say': '. '.join([DIG[x] for x in d] + w) + '.'})
    dump('audio_plan.json', {'clips': clips, 'silent': 'memo5.wav'})
    with wave.open(str(OUT / 'audio' / 'memo5.wav'), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(b'\0\0' * 16000 * 9)
    print('готово:', OUT)


if __name__ == '__main__': main()
