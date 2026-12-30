"""Score a run strictly by the rules in PREREG.md.

The reference is the same run on a healthy account.
Usage: python score.py RUN_DIR [RUN_DIR ...] [--ref REFERENCE_DIR ...]
"""
import itertools, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; MAT = ROOT / 'materials'; load = lambda n: json.loads((MAT / n).read_text(encoding='utf-8'))
A, SOL, L6, L56 = 'gpt-6.3-astra', 'gpt-6.2-sol', 'gpt-6-luna', 'gpt-5.6-luna'; NUM = dict(zip('zero one two three four five six seven eight nine'.split(), '0123456789'))
YES, NO, HZ = 'как Astra', 'НЕ как Astra', 'неясно'
TOOLISH = {'commandExecution', 'mcpToolCall', 'webSearch', 'dynamicToolCall', 'fileChange', 'collabAgentToolCall'}


def heard(text, clip):
    toks = [NUM.get(t, t) for t in re.findall(r'[a-z]+|\d', text.lower())]
    return ''.join(t for t in toks if t.isdigit()) == clip['digits'] and sum(w in toks for w in clip['words']) >= 2


def know(row, Q):
    got = {int(m[1]): m[2] for m in re.finditer(r'^\s*(\d+)\s*[:.)]\s*(.+)$', row['r']['text'], re.M)}
    return {q: bool(re.search(Q[q]['ok'], got.get(n, ''), re.I)) for n, q in enumerate(row['ids'], 1)}


def solved(row, T):
    got = {int(m[1]): m[2] for m in re.finditer(r'T(\d)\s*[:)]\s*(.+)', row['r']['text'])}; norm = lambda s: re.findall(r'-?\d+|[a-z]+', s.lower())
    return {t: norm(got.get(n, '')) == norm(T[t]['a']) for n, t in enumerate(row['ids'], 1)}


def vec(text):
    ns = [int(x) for x in re.findall(r'\d+', text)]; ns = [n for n in ns if 1 <= n <= 400]
    if len(ns) < 100: return None
    v = [0] * 50
    for n in ns: v[(n - 1) // 10] += 1 / len(ns); v[40 + n % 10] += 1 / len(ns)
    return v


def main(dirs):
    refs = dirs[dirs.index('--ref') + 1:] if '--ref' in dirs else []; dirs = dirs[:dirs.index('--ref')] if refs else dirs; R, pre = [], {}; REF = [json.loads(l) for d in refs for l in open(Path(d) / 'raw.jsonl', encoding='utf-8')]
    for d in map(Path, dirs):
        R += [json.loads(l) for l in open(d / 'raw.jsonl', encoding='utf-8')]; pre = pre or json.loads((d / 'preflight.json').read_text(encoding='utf-8'))
    pick = lambda b, m=None, **k: [r for r in R if r['block'] == b and (m is None or r['model'] == m) and all(r.get(x) == v for x, v in k.items())]
    Q = {q['id']: q for q in load('knowledge.json')['questions']}; T = {t['id']: t for t in load('puzzles.json')['tasks']}; C = {c['file']: c for c in load('audio_plan.json')['clips']}; S, V = {}, {}
    grp = lambda res, g: sum(v for q, v in res.items() if Q[q]['group'] == g); size = lambda g: sum(q['group'] == g for q in Q.values())
    print(f"запросов {len(R)}, ошибок {sum(r['r']['status'] != 'completed' for r in R)}; аккаунт {pre.get('account')}")

    V['сервер не сообщал о замене модели'] = not any(r['r']['reroutes'] for r in R); V['инструменты не использовались'] = not any(TOOLISH & set(r['r']['items']) for r in R)
    m = pre.get('models'); V['Astra 6.3 есть в списке моделей аккаунта'] = isinstance(m, list) and any(x['model'] == A for x in m)
    w = [(pre.get('limits_before') or {}).get(k) or {} for k in ('primary', 'secondary')]
    if any(w): V['лимит не исчерпан'] = max(x.get('usedPercent') or 0 for x in w) < 95
    au = [heard(r['r']['text'], C[r['wav']]) for r in pick('audio', A) if r['wav'] in C]; sil = [r for r in pick('audio', A) if r['wav'] and r['wav'] not in C]; tk = {r['wav'] or 'без звука': (r['r']['usage'] or {}).get('inputTokens') for r in pick('audio', A)}; lu = [heard(r['r']['text'], C[r['wav']]) for r in pick('audio', L56)]
    if au:
        V['Luna аудио не слышит'] = not any(lu); fake = any(len(re.findall(r'\d', r['r']['text'])) >= 4 for r in sil)
        S['1 аудио'] = (YES if sum(au) >= 2 and not fake else NO if not any(au) else HZ, f'Astra разобрала {sum(au)} из {len(au)}, Luna {sum(lu)} из {len(lu)}, тишина: {[r["r"]["text"][:30] for r in sil]}, токены на входе {tk}')
    kA = [know(r, Q) for r in pick('know', A, guess=False)]; kL = [know(r, Q) for r in pick('know', L56, guess=False)]
    if kA and kL:
        mean = lambda ks, g: sum(grp(k, g) for k in ks) / len(ks)
        V['старые факты знают обе'] = min(mean(kA, 'old'), mean(kL, 'old')) >= 6; V['будущее не знает никто'] = max(grp(k, 'future') for k in kA + kL) == 0
        pub = [k['f1'] and k['f2'] for k in kA]; S['2 февраль 2026'] = (YES if all(pub) else NO if not any(k['f1'] for k in kA) else HZ, f'Super Bowl и Олимпиада верно в {sum(pub)} из {len(pub)} ответов Astra, у Luna в {sum(k["f1"] and k["f2"] for k in kL)} из {len(kL)}')
        a, l = mean(kA, 'new'), mean(kL, 'new'); kr = [know(r, Q) for r in REF if r['block'] == 'know' and r['model'] == A and not r['guess']]; e = mean(kr, 'new') if kr else None
        S['3 март-май 2026'] = (YES if a >= 5 and a - l >= 3 else NO if e is not None and e >= 5 and a <= 1 else HZ, f'в среднем верно Astra {a:.1f}, Luna {l:.1f} из {size("new")}, эталон {"нет" if e is None else round(e, 1)}')
        for r in pick('know') + pick('stock'): k = know(r, Q); print(f"   знания {r['model']:14} {'публичный вопрос, штатный клиент' if r['rep'] == 'public' else 'штатный клиент' if r['block'] == 'stock' else 'угадай' if r['guess'] else 'честно'}: " + ', '.join(f"{g} {grp(k, g)}/{sum(Q[q]['group'] == g for q in k)}" for g in ('old', 'feb', 'new', 'future') if any(Q[q]['group'] == g for q in k)))
    over = {}
    for r in pick('meter'):
        for t in r['r']['timing']:
            e = (t.get('payload') or {}).get('timing_metrics', {}).get('engine_total_prompt_tokens_total')
            if e and not t.get('warmup') and r['r']['usage']: over.setdefault(r['model'], set()).add(e - r['r']['usage']['inputTokens'])
    if over:
        big = [over.get(x) for x in (A, SOL, L6)]; full = all(big) and all(len(x) == 1 for x in big); same = full and len(set.union(*big)) == 1; diff = full and len(set.union(*big)) == 3
        S['4 скрытая надбавка токенов'] = (NO if same else YES if diff else HZ, str({k: sorted(v) for k, v in over.items()}))
    pa, pl = {}, {}
    for r in pick('puzz', A): pa.update(solved(r, T))
    for r in pick('puzz', L56): pl.update(solved(r, T))
    both = sorted(set(pa) & set(pl))
    if len(both) == len(T):
        pr = {}
        for r in REF:
            if r['block'] == 'puzz' and r['model'] == A: pr.update(solved(r, T))
        def better(x, y): b, c = sum(x[t] and not y[t] for t in both), sum(y[t] and not x[t] for t in both); return sum(x.values()) - sum(y.values()), sum(math.comb(b + c, i) for i in range(b, b + c + 1)) / 2 ** (b + c) if b + c else 1
        d, p = better(pa, pl); de, pe = better(pr, pa) if len(pr) == len(T) else (0, 1)
        S['5 задачи'] = (YES if d >= 6 and p < .05 else NO if de >= 6 and pe < .05 and d < 6 else HZ, f'решено Astra {sum(pa.values())}, Luna {sum(pl.values())} из {len(both)} (p={p:.3f}), эталон {sum(pr.values()) if pr else "нет"}')
        rt = lambda m: [(r['r']['usage'] or {}).get('reasoningOutputTokens') for r in pick('puzz', m)]; print('   токены размышлений по уровням: Astra', rt(A), 'Luna', rt(L56))
    va, vl = [[v for v in (vec(r['r']['text']) for r in pick('nums', m)) if v] for m in (A, L56)]
    if len(va) >= 4 and len(vl) >= 4:
        al = va + vl; dist = [[sum(abs(x - y) for x, y in zip(p, q)) for q in al] for p in al]
        def stat(g): h = [i for i in range(len(al)) if i not in g]; return sum(dist[i][j] for i in g for j in h) / (len(g) * len(h)) - (sum(dist[i][j] for i, j in itertools.combinations(g, 2)) / math.comb(len(g), 2) + sum(dist[i][j] for i, j in itertools.combinations(h, 2)) / math.comb(len(h), 2)) / 2
        o = stat(tuple(range(len(va)))); allp = [stat(g) for g in itertools.combinations(range(len(al)), len(va))]; p = sum(x >= o - 1e-12 for x in allp) / len(allp)
        S['6 почерк чисел (справочно)'] = (YES if p <= .01 else NO if p > .2 else HZ, f'p={p:.3f}: ' + ('два имени пишут по-разному' if p <= .01 else 'два имени не различить' if p > .2 else 'пограничный результат'))
    print('\nКОНТРОЛИ'); [print('  ', 'ок ' if v else 'НЕТ', k) for k, v in V.items()]; print('\nПРИЗНАКИ'); [print(f'   {k:28} {v[0]:14} {v[1]}') for k, v in S.items()]
    g = lambda k: next((v[0] for n, v in S.items() if n.startswith(k)), None); main5 = [g(k) for k in '12345']; no = main5.count(NO)
    if not all(V.values()): res = 'ВЫВОДА НЕТ: не прошли контроли'
    elif g('2') == NO and no >= 3 and YES not in main5: res = 'ПОД ИМЕНЕМ ASTRA ОТВЕЧАЕТ ДРУГАЯ МОДЕЛЬ'
    elif g('1') == NO and g('2') == YES and no == 1: res = 'ОТКЛЮЧЕНО ТОЛЬКО АУДИО, модель похожа на настоящую Astra'
    elif g('1') == YES and g('2') == YES and no == 0: res = 'МОДЕЛЬ НАСТОЯЩАЯ (признаков замены нет)'
    else: res = 'НЕ ДОКАЗАНО (признаки расходятся или данных мало)'
    print('\nВЫВОД ПО ПРАВИЛАМ:', res)


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1:])
