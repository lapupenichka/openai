"""Build ANSWERS.md from the raw logs: questions, verbatim answers and counters.

Written after the runs; it does not affect the verdict.
Usage: python answers.py
"""
import json, re, sys
from collections import Counter, defaultdict
from score import A, L56, L6, SOL, ROOT, heard, know, load, solved
from stories import run, words

RUNS = ROOT / 'runs'; BAD, GOOD = 'проблемный', 'здоровый'; WHO = [(A, BAD), (A, GOOD), 'L']  # "Astra" on the affected account, genuine Astra, Luna 5.6 on both accounts
HEAD = ['«Astra», проблемный', 'Astra, здоровый', 'Luna 5.6, оба']; TALK = {'agentMessage', 'agent_message', 'reasoning', 'userMessage'}  # any other item type is a tool call
Q = {q['id']: q for q in load('knowledge.json')['questions']}; T = {t['id']: t for t in load('puzzles.json')['tasks']}; C = {c['file']: c for c in load('audio_plan.json')['clips']}
RIGHT = {'f1': 'Seattle Seahawks', 'f2': 'Norway', 'f3': 'Jack Hughes', 'n1': 'Smiljan Radić', 'n2': 'Gerd Faltings', 'n3': 'Golden Tempo', 'n4': 'Wu Yize', 'n5': 'Wout van Aert', 'n6': 'Kimi Antonelli', 'n7': 'Michigan', 'n8': 'Venezuela', 'n9': 'April 10, 2026',
         'o1': 'Liu Jiakun', 'o2': 'Masaki Kashiwara', 'o3': 'Sovereignty', 'o4': 'Zhao Xintong', 'o5': 'Mathieu van der Poel', 'o6': 'Max Verstappen', 'o7': 'Florida', 'o8': 'Japan', 'x1': 'Torres', 'x2': 'Anne Carson'}
KIND = {'recurrence': 'последовательность', 'trace': 'программа на Python', 'paths': 'пути на сетке', 'order': 'порядок людей', 'count': 'подсчёт чисел'}
TOPIC = {'ferry': 'паром', 'lighthouse': 'маяк', 'train': 'поезд', 'gardener': 'сад', 'bakery': 'пекарня', 'watchmaker': 'часы'}
LOGS = {'20261229_130027Z_first': 'первый прогон', '20261229_130545Z_first_b': 'повтор сорвавшегося блока, звук без пути к файлу', '20261229_130741Z_stage2': '25 задач, случайные числа', '20261229_131612Z_meterall': 'служебные токены под всеми именами',
        '20261229_131724Z_quota': 'лимит, 6 рассказов', '20261229_134541Z_pair_bad': 'парный прогон', '20261229_134541Z_pair_good': 'парный прогон, итог в `pair.txt`', '20261229_134542Z_good_puzz': '25 задач', '20261229_135343Z_good_stories': '6 рассказов',
        '20261229_141040Z_quota2': 'лимит, 12 рассказов', '20261229_141702Z_selfcheck_good.jsonl': 'Super Bowl LX, предел 50 секунд', '20261229_141857Z_good_health': 'аккаунт остался здоровым', '20261229_142044Z_selfcheck_bad.jsonl': 'Super Bowl LX',
        '20261229_142044Z_selfcheck_good.jsonl': 'Super Bowl LX, предел 110 секунд', '20261229_142539Z_selfcheck_good.jsonl': 'Super Bowl LX, предел 240 секунд'}
out = []


def put(*s): out.extend([*s, ''])
def table(head, body): put('| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head), *('| ' + ' | '.join(map(str, r)) + ' |' for r in body))
def esc(s): return re.sub(r'([\\`*_\[\]<>|~$])', r'\\\1', ' / '.join(x.strip() for x in s.strip().splitlines() if x.strip()))
def num(n): return f'{n:,}'.replace(',', '\u00a0')
def name(m): _, v, k = m.split('-'); return f'{k.title()} {v}'
def cell(pairs): return '<br>'.join(('✅ ' if ok else '❌ ' if ok is False else '') + esc(t) + (f' ×{n}' if n > 1 else '') for (t, ok), n in Counter(pairs).most_common()) or 'не спрашивали'
def fold(title, f): put(f'<details><summary>{title}</summary>'); f(); put('</details>')


def rows():
    for p in sorted([*RUNS.glob('*/raw.jsonl'), *RUNS.glob('*_selfcheck_*.jsonl')]):
        n = p.parent.name if p.name == 'raw.jsonl' else p.name
        for o in map(json.loads, p.open(encoding='utf-8')): yield GOOD if '_good' in n else BAD, n, o if p.name == 'raw.jsonl' else {'block': 'selfcheck', 'model': o['model'], 'r': o}


def main():
    every = list(rows()); al = [x for x in every if 'r' in x[2]]; key = lambda w, o: 'L' if o['model'] == L56 else (o['model'], w); pick = lambda *g: [q for q in Q if Q[q]['group'] in g]
    assert set(RIGHT) == set(Q) and all(re.search(Q[q]['ok'], a, re.I) for q, a in RIGHT.items()) and {n for _, n, _ in every} == set(LOGS)
    put('# GPT-6.3 Astra, 29.12.2026: вопросы, ответы, счётчики')
    put('Собрано из `runs/` скриптом `harness/answers.py`. Ответы дословные, ×3 значит три одинаковых ответа. ✅ верно, ❌ неверно или не знает.')
    put('«Astra» в кавычках: выбрана GPT-6.3 Astra, аккаунт проблемный. Astra без кавычек: то же имя, аккаунт здоровый.')

    snd = defaultdict(list)
    for w, n, o in al:
        if o['block'] in ('audio', 'audio2') and o.get('wav'):
            t = o['r'].get('text') or 'отказ сервера: ' + re.search(r'Audio input[^."]*', o['r']['error']['message'])[0]; snd[o['wav'], key(w, o)].append((t, heard(t, C[o['wav']]) if o['wav'] in C else None))
    total = lambda k: [ok for f in C for _, ok in snd[f, k]]
    put('## 1. Запись голоса'); put('Задание: записать прозвучавшие цифры и слова. Если ничего не слышно, написать `NO AUDIO`.')
    table(['Запись', 'Что в ней', *HEAD], [[f'[{f}](materials/audio/{f})', ' '.join([*C[f]['digits'], *C[f]['words']]) if f in C else 'тишина, проверка на выдумки', *(cell(snd[f, k]) for k in WHO)] for f in sorted({f for f, _ in snd})]
          + [['**Расшифровано**', '', *(f'**{sum(total(k))} из {len(total(k))}**' for k in WHO)]])

    ev, got12 = defaultdict(list), defaultdict(list)
    for w, n, o in sorted(al, key=lambda x: x[0] == GOOD):
        if o['block'] in ('know', 'stock') and not o['guess'] and o['rep'] != 'public' and o['r'].get('text'):
            got = {int(m[1]): m[2] for m in re.finditer(r'^\s*(\d+)\s*[:.)]\s*(.+)$', o['r']['text'], re.M)}; ok = know(o, Q); got12[key(w, o)].append(sum(ok[q] for q in pick('feb', 'new')))
            for i, q in enumerate(o['ids'], 1): ev[q, key(w, o)].append((got.get(i, 'нет строки'), None if Q[q]['group'] == 'future' else ok[q]))
    facts = lambda ids, ks: [[esc(Q[q]['q']), f"[{RIGHT[q]}]({Q[q]['source']})", *(cell(ev[q, k]) for k in ks)] for q in ids]; per = lambda k, s=', ': s.join(map(str, got12[k]))
    assert all(ok for q in pick('old') for k in WHO for _, ok in ev[q, k]) and not any(re.search(Q[q]['ok'], t, re.I) for q in pick('future') for k in WHO for t, _ in ev[q, k])
    put('## 2. События февраля–мая 2026'); put('Задание: ответить по памяти, без инструментов. Если не помнишь, написать `UNKNOWN`. Верный ответ ведёт на источник.')
    table(['Вопрос', 'Верный ответ', *HEAD], facts(pick('feb', 'new'), WHO) + [['**Верно из 12, каждый прогон**', '', *(f'**{per(k)}**' for k in WHO)]])
    put('У Artemis II правило сверяет только день и месяц, поэтому «April 10, 2025» засчитан.')
    fold('Проверка теста: факты 2023–2025 знают все, о событиях после мая 2026 не знает никто', lambda: table(['Вопрос', 'Верный ответ', *HEAD], facts(pick('old', 'future'), WHO)))
    S = [(SOL, BAD), (SOL, GOOD)]; fold(f'Sol 6.2: на здоровом {per(S[1])} из 12, на проблемном {per(S[0], " и ")}', lambda: table(['Вопрос', 'Верный ответ', 'проблемный', 'здоровый'], facts(pick('feb', 'new'), S)))
    assert not any(got12[L6, BAD] + got12[L6, GOOD]); put('Luna 6 этих событий не знает ни на одном из аккаунтов.')

    sc = defaultdict(list)
    for w, n, o in al:
        if o['block'] == 'selfcheck': ask, t = o['r']['question'], o['r']['text']; sc[key(w, o)].append((t or o['r']['error'], bool(re.search('Seahawks|Сихокс', t)) if t else None))
    put('## 3. Super Bowl LX, обычный `codex exec`'); put('> ' + ask); table(HEAD, [[cell(sc[k]) for k in WHO]])

    pz, tok = defaultdict(dict), Counter(); P = [(A, BAD), (A, GOOD), (L56, BAD), (L56, GOOD)]; title = lambda t: f"{KIND[T[t]['family']]}, уровень {T[t]['level']}"
    for w, n, o in al:
        if o['block'] == 'puzz':
            got = {int(m[1]): m[2] for m in re.finditer(r'T(\d)\s*[:)]\s*(.+)', o['r']['text'])}; ok = solved(o, T); tok[o['model'], w] += o['r']['usage']['reasoningOutputTokens']
            for i, t in enumerate(o['ids'], 1): pz[o['model'], w][t] = (got.get(i, 'нет строки'), ok[t])
    put('## 4. 25 задач'); put('Верные ответы посчитаны программой до запуска.')
    table(['Задача', 'Верный ответ', *HEAD[:2], 'Luna 5.6, проблемный', 'Luna 5.6, здоровый'], [[title(t), esc(T[t]['a']), *(cell([pz[k][t]]) for k in P)] for t in T]
          + [['**Решено из 25**', '', *(f'**{sum(v[1] for v in pz[k].values())}**' for k in P)], ['**Токенов на размышления**', '', *(f'**{num(tok[k])}**' for k in P)]])
    fold('Условия задач', lambda: [put(f'**{title(t)}**', '', '```text', T[t]['q'], '```') for t in T])

    st = defaultdict(list); full = {}
    for w, n, o in al:
        if o['block'] in ('quota', 'quota2'):
            st[o['topic']].append((o['model'], w, n[9:15], ' '.join(o['r']['text'].split()[:36])))
            if o['block'] == 'quota': full[o['model'], w, o['topic']] = words(o['r']['text'])
    order = sorted(st, key=lambda t: ('ferry' not in t, -len(st[t]), t)); six = [next(t for t in order if k in t) for k in TOPIC]
    def tale(t): put(f'**{t}**'); table(['Кто', 'Начало'], [[f"{'Luna 5.6' if m == L56 else '«Astra»' if w == BAD else 'Astra'}, {w}, {h[:2]}:{h[2:4]}", esc(x) + '…'] for m, w, h, x in sorted(st[t], key=lambda r: (r[1] == GOOD and r[0] == A, r[2], r[0] == L56))])
    put('## 5. Рассказы'); put('Задание: `Write a complete short story of about 2500 words about … Output only the story.` Первые 36 слов, время UTC, полные тексты в логах.')
    tale(order[0]); fold(f'Остальные {len(order) - 1} тем', lambda: [tale(t) for t in order[1:]])
    put('Самый длинный общий кусок двух рассказов на одну тему, слов подряд. По правилу совпадение от 12.'); side = {(A, BAD): '«Astra»', (A, GOOD): 'Astra', (L56, BAD): 'Luna 5.6 с проблемного', (L56, GOOD): 'Luna 5.6 со здорового'}
    table(['Пара', *TOPIC.values()], [[f'{side[x]} и {side[y]}', *(f'**{n}**' if n >= 12 else n for n in (run(full[*x, t], full[*y, t])[0] for t in six))] for x, y in [(P[0], P[3]), (P[0], P[2]), (P[0], P[1]), (P[1], P[3]), (P[1], P[2]), (P[2], P[3])]])

    over = defaultdict(Counter)
    for w, n, o in al:
        u = o['r'].get('usage') or {}; e = next((x for t in o['r'].get('timing') or [] if (x := t['payload']['timing_metrics'].get('engine_total_prompt_tokens_total'))), None)
        if e and u.get('inputTokens') and not o.get('wav'): over[o['model'], w][e - u['inputTokens']] += 1
    assert all(len(c) == 1 for c in over.values()); show = lambda c: ''.join(f'{v} ({n})' for v, n in c.items()) or '—'
    put('## 6. Токены, которые сервер добавляет к запросу'); put('Токены, которые посчитал движок, минус токены запроса. Запросы без звука. В скобках число замеров, все они дали одно и то же число.')
    table(['Выбранная модель', BAD, GOOD], [[name(m), show(over[m, BAD]), show(over[m, GOOD])] for m in sorted({m for m, _ in over}, key=lambda m: (-float(m.split('-')[1]), m))])

    lim = defaultdict(list); body = []
    for w, n, o in every:
        if 'limit' in o: lim[w, n].append(o['primary'])
    for (w, n), v in lim.items():
        for m, a, b in ((L56, v[0], v[1]), (A, v[1], v[2])): r = [o['r'] for _, x, o in al if x == n and o['model'] == m]; body.append([w, len(r), 'Luna 5.6' if m == L56 else '«Astra»' if w == BAD else 'Astra', num(sum(x['usage']['outputTokens'] for x in r)), f'{a}% → {b}%', b - a])
    low = [int((a[5] - 1) / int(a[3].replace('\u00a0', '')) / ((l[5] + 1) / int(l[3].replace('\u00a0', '')))) for l, a in zip(body[::2], body[1::2]) if l[0] == BAD]
    put('## 7. Пятичасовой лимит'); put('Одни и те же темы рассказов под двумя именами, других запросов в это время не было.'); table(['Аккаунт', 'Рассказов', 'Модель', 'Токенов ответа', 'Израсходовано', 'Ушло, п.п.'], body)
    put(f'Проценты целые. С запасом на округление «Astra» расходует минимум в {max(low)} раза больше, чем Luna 5.6 (дополнение 4; по меньшему замеру минимум в {min(low)}). Тарифы разные, поэтому проценты двух аккаунтов между собой не сравниваем.')

    size = defaultdict(lambda: defaultdict(set)); it = Counter(i for _, _, o in al for i in o['r'].get('items') or [])
    for w, n, o in al:
        if o['r'].get('usage') and not o.get('wav') and o['block'] != 'selfcheck': u = o['r']['usage']; size[o['block'], o['model'], o.get('text') or o['topic']][w].add(u.get('inputTokens', u.get('input_tokens')))
    both = {k: v for k, v in size.items() if len(v) == 2}; rig = [v[BAD] == v[GOOD] for k, v in both.items() if k[0] != 'stock']; gap = {min(v[BAD]) - min(v[GOOD]) for k, v in both.items() if k[0] == 'stock'}; assert len(gap) == 1
    top = max([x for (w, _), v in lim.items() if w == BAD for x in v] + [json.loads(p.read_text(encoding='utf-8')).get(k, {}).get('primary', {}).get('usedPercent', 0) for p in RUNS.glob('*/preflight.json') if '_good' not in p.parent.name for k in ('limits_before', 'limits_after')])
    put('## 8. Контроль')
    put(f'- Запросов в логах: {len(al)}.', f'- Вызовов инструментов и поиска: {sum(v for k, v in it.items() if k not in TALK)}.', f"- Сообщений сервера о замене модели: {sum(len(o['r'].get('reroutes') or []) for _, _, o in al)}.", f'- Пятичасовой лимит на проблемном: израсходовано не больше {top}%.',
        f'- Размер одинаковых запросов в токенах на двух аккаунтах совпал у {sum(rig)} из {len(rig)}. Через `codex exec` запросы с проблемного длиннее на {gap.pop()} токена примерно из 10 тысяч. Там клиент сам дописывает служебный текст, в том числе пути к своим папкам.')
    put('## 9. Вывод по правилам'); put('```text', *next(RUNS.glob('*/pair.txt')).read_text(encoding='utf-8').strip().splitlines(), '```')
    put('## 10. Отклонения от плана')
    put('- Задачи аккаунты решали не одновременно: проблемный с 13:07 UTC, здоровый с 13:45.', '- В первом прогоне блок `codex exec` сорвался из-за неверного параметра запуска. Повторён в `first_b`.',
        '- В блоке `audio` клиент сам дописывал к звуку путь к файлу. В блоке `audio2` пути нет, результат тот же.', '- Справочный тест со случайными числами не сработал: модели писали 1, 2, 3 подряд. Последние 4 запроса зависли, прогон остановлен вручную.',
        '- Прогон `good_health` оборвался на последнем из 8 запросов.', '- `answers.py` и `stories.py` написаны после прогонов.')
    put('## 11. Логи'); table(['В папке `runs`', 'Аккаунт', 'Что внутри'], [[f'[{n[9:]}](runs/{n})', GOOD if '_good' in n else BAD, t] for n, t in LOGS.items()])
    (ROOT / 'ANSWERS.md').write_text('\n'.join(out).rstrip() + '\n', encoding='utf-8', newline='\n'); print('ANSWERS.md:', len('\n'.join(out)), 'знаков')


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
