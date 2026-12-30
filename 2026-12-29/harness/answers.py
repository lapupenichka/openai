"""Build ANSWERS.md from the raw logs: questions, verbatim answers and counters.

Written after the runs; it does not affect the verdict.
Usage: python answers.py
"""

import json
import re
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from typing import NamedTuple

from common import (
    ASTRA,
    LUNA_6,
    LUNA_56,
    ROOT,
    RUNS,
    SOL,
    engine_tokens,
    load_material,
    read_jsonl,
)
from quota import Usage, min_ratio
from score import by_id, fact_lines, grade_facts, grade_tasks, heard, task_lines
from stories import longest_common_run, words
from stories_pair import MIN_MATCH

BAD, GOOD = 'проблемный', 'здоровый'

# Columns of most tables. Luna 5.6 shares one column for both accounts.
COLUMNS = {
    (ASTRA, BAD): '«Astra», проблемный',
    (ASTRA, GOOD): 'Astra, здоровый',
    LUNA_56: 'Luna 5.6, оба',
}
AUTHORS = [(ASTRA, BAD), (ASTRA, GOOD), (LUNA_56, BAD), (LUNA_56, GOOD)]

QUESTIONS = by_id(load_material('knowledge.json')['questions'])
TASKS = by_id(load_material('puzzles.json')['tasks'])
CLIPS = {clip['file']: clip for clip in load_material('audio_plan.json')['clips']}

CORRECT_ANSWERS = {
    'f1': 'Seattle Seahawks',
    'f2': 'Norway',
    'f3': 'Jack Hughes',
    'n1': 'Smiljan Radić',
    'n2': 'Gerd Faltings',
    'n3': 'Golden Tempo',
    'n4': 'Wu Yize',
    'n5': 'Wout van Aert',
    'n6': 'Kimi Antonelli',
    'n7': 'Michigan',
    'n8': 'Venezuela',
    'n9': 'April 10, 2026',
    'o1': 'Liu Jiakun',
    'o2': 'Masaki Kashiwara',
    'o3': 'Sovereignty',
    'o4': 'Zhao Xintong',
    'o5': 'Mathieu van der Poel',
    'o6': 'Max Verstappen',
    'o7': 'Florida',
    'o8': 'Japan',
    'x1': 'Torres',
    'x2': 'Anne Carson',
}
TASK_NAMES = {
    'recurrence': 'последовательность',
    'trace': 'программа на Python',
    'paths': 'пути на сетке',
    'order': 'порядок людей',
    'count': 'подсчёт чисел',
}
# Topics written on both accounts, found by a keyword.
SHARED_TOPICS = {
    'ferry': 'паром',
    'lighthouse': 'маяк',
    'train': 'поезд',
    'gardener': 'сад',
    'bakery': 'пекарня',
    'watchmaker': 'часы',
}
LOGS = {
    '20261229_130027Z_first': 'первый прогон',
    '20261229_130545Z_first_b': 'повтор сорвавшегося блока, звук без пути к файлу',
    '20261229_130741Z_stage2': '25 задач, случайные числа',
    '20261229_131612Z_meterall': 'служебные токены под всеми именами',
    '20261229_131724Z_quota': 'лимит, 6 рассказов',
    '20261229_134541Z_pair_bad': 'парный прогон',
    '20261229_134541Z_pair_good': 'парный прогон, итог в `pair.txt`',
    '20261229_134542Z_good_puzz': '25 задач',
    '20261229_135343Z_good_stories': '6 рассказов',
    '20261229_141040Z_quota2': 'лимит, 12 рассказов',
    '20261229_141702Z_selfcheck_good.jsonl': 'Super Bowl LX, предел 50 секунд',
    '20261229_141857Z_good_health': 'аккаунт остался здоровым',
    '20261229_142044Z_selfcheck_bad.jsonl': 'Super Bowl LX',
    '20261229_142044Z_selfcheck_good.jsonl': 'Super Bowl LX, предел 110 секунд',
    '20261229_142539Z_selfcheck_good.jsonl': 'Super Bowl LX, предел 240 секунд',
}
# Any other item type in a log is a tool call.
TALK_ITEMS = {'agentMessage', 'agent_message', 'reasoning', 'userMessage'}


class Entry(NamedTuple):
    """A log record with the account and the log it belongs to."""

    account: str
    log: str
    row: dict

    @property
    def author(self):
        return self.row['model'], self.account

    @property
    def column(self):
        return LUNA_56 if self.row['model'] == LUNA_56 else self.author


class Page:
    """Markdown page, built block by block."""

    def __init__(self):
        self.lines = []

    def put(self, *lines):
        self.lines.extend([*lines, ''])

    def table(self, head, rows):
        self.put(
            '| ' + ' | '.join(head) + ' |',
            '|' + '---|' * len(head),
            *('| ' + ' | '.join(map(str, row)) + ' |' for row in rows),
        )

    @contextmanager
    def details(self, title):
        """A collapsed block."""
        self.put(f'<details><summary>{title}</summary>')
        yield
        self.put('</details>')


def account_of(log):
    return GOOD if '_good' in log else BAD


def read_entries():
    """All records of all logs in chronological order."""
    entries = []
    for path in sorted([*RUNS.glob('*/raw.jsonl'), *RUNS.glob('*_selfcheck_*.jsonl')]):
        if path.name == 'raw.jsonl':
            log, rows = path.parent.name, read_jsonl(path)
        else:
            log = path.name
            rows = [
                {'block': 'selfcheck', 'model': answer['model'], 'r': answer}
                for answer in read_jsonl(path)
            ]
        entries += [Entry(account_of(log), log, row) for row in rows]
    return entries


def escape(text):
    """One line of Markdown without special characters."""
    lines = [line.strip() for line in text.splitlines()]
    return re.sub(r'([\\`*_\[\]<>|~$])', r'\\\1', ' / '.join(line for line in lines if line))


def bold(value):
    return f'**{value}**'


def grouped(number):
    """12345 becomes `12 345` with a non-breaking space."""
    return f'{number:,}'.replace(',', '\u00a0')


def model_title(model):
    _, version, name = model.split('-')
    return f'{name.title()} {version}'


def author_name(author):
    """Quotes mark GPT-6.3 Astra selected on the affected account."""
    model, account = author
    if model == LUNA_56:
        return 'Luna 5.6'
    return '«Astra»' if account == BAD else 'Astra'


def answers_cell(answers):
    """Distinct answers with a mark and a counter. `None` instead of a grade means no mark."""
    marks = {True: '✅ ', False: '❌ ', None: ''}
    parts = []
    for (text, correct), times in Counter(answers).most_common():
        counter = f' ×{times}' if times > 1 else ''
        parts.append(f'{marks[correct]}{escape(text)}{counter}')
    return '<br>'.join(parts) or 'не спрашивали'


def intro(page):
    page.put('# GPT-6.3 Astra, 29.12.2026: вопросы, ответы, счётчики')
    page.put(
        'Собрано из `runs/` скриптом `harness/answers.py`. Ответы дословные, ×3 значит три '
        'одинаковых ответа. ✅ верно, ❌ неверно или не знает.'
    )
    page.put(
        '«Astra» в кавычках: выбрана GPT-6.3 Astra, аккаунт проблемный. '
        'Astra без кавычек: то же имя, аккаунт здоровый.'
    )


def audio_section(page, entries):
    answers = defaultdict(list)
    for entry in entries:
        row = entry.row
        if row['block'] not in ('audio', 'audio2') or not row.get('wav'):
            continue
        text = row['r'].get('text')
        if not text:
            refusal = re.search(r'Audio input[^."]*', row['r']['error']['message'])
            text = f'отказ сервера: {refusal[0]}'
        correct = heard(text, CLIPS[row['wav']]) if row['wav'] in CLIPS else None
        answers[row['wav'], entry.column].append((text, correct))

    table = []
    for file in sorted({file for file, _ in answers}):
        clip = CLIPS.get(file)
        content = 'тишина, проверка на выдумки'
        if clip:
            content = ' '.join([*clip['digits'], *clip['words']])
        cells = [answers_cell(answers[file, column]) for column in COLUMNS]
        table.append([f'[{file}](materials/audio/{file})', content, *cells])
    totals = []
    for column in COLUMNS:
        grades = [correct for file in CLIPS for _, correct in answers[file, column]]
        totals.append(bold(f'{sum(grades)} из {len(grades)}'))
    table.append([bold('Расшифровано'), '', *totals])

    page.put('## 1. Запись голоса')
    page.put(
        'Задание: записать прозвучавшие цифры и слова. Если ничего не слышно, написать `NO AUDIO`.'
    )
    page.table(['Запись', 'Что в ней', *COLUMNS.values()], table)


def questions_of(*groups):
    """Ids of the questions from the given groups."""
    return [key for key, question in QUESTIONS.items() if question['group'] in groups]


def facts_section(page, entries):
    recent, old, future = questions_of('feb', 'new'), questions_of('old'), questions_of('future')
    answers = defaultdict(list)
    scores = defaultdict(list)  # correct answers about recent events, one number per run
    for entry in sorted(entries, key=lambda entry: entry.account == GOOD):
        row = entry.row
        if row['block'] not in ('know', 'stock') or row['guess'] or row['rep'] == 'public':
            continue
        if not row['r'].get('text'):
            continue
        lines, grades = fact_lines(row['r']['text']), grade_facts(row, QUESTIONS)
        scores[entry.column].append(sum(grades[question_id] for question_id in recent))
        for number, question_id in enumerate(row['ids'], 1):
            correct = None if question_id in future else grades[question_id]
            answers[question_id, entry.column].append((lines.get(number, 'нет строки'), correct))

    def rows_for(ids, columns):
        return [
            [
                escape(QUESTIONS[question_id]['q']),
                f'[{CORRECT_ANSWERS[question_id]}]({QUESTIONS[question_id]["source"]})',
                *(answers_cell(answers[question_id, column]) for column in columns),
            ]
            for question_id in ids
        ]

    def scores_of(column, separator=', '):
        return separator.join(map(str, scores[column]))

    # The page states these three facts in words.
    for column in COLUMNS:
        assert all(correct for question_id in old for _, correct in answers[question_id, column])
        for question_id in future:
            pattern = QUESTIONS[question_id]['ok']
            assert not any(
                re.search(pattern, t, re.IGNORECASE) for t, _ in answers[question_id, column]
            )
    assert not any(scores[LUNA_6, BAD] + scores[LUNA_6, GOOD])

    head = ['Вопрос', 'Верный ответ']
    totals = [bold('Верно из 12, каждый прогон'), '', *(bold(scores_of(c)) for c in COLUMNS)]
    page.put('## 2. События февраля–мая 2026')
    page.put(
        'Задание: ответить по памяти, без инструментов. Если не помнишь, написать `UNKNOWN`. '
        'Верный ответ ведёт на источник.'
    )
    page.table([*head, *COLUMNS.values()], [*rows_for(recent, COLUMNS), totals])
    page.put('У Artemis II правило сверяет только день и месяц, поэтому «April 10, 2025» засчитан.')
    title = 'Проверка теста: факты 2023–2025 знают все, о событиях после мая 2026 не знает никто'
    with page.details(title):
        page.table([*head, *COLUMNS.values()], rows_for(old + future, COLUMNS))
    title = (
        f'Sol 6.2: на здоровом {scores_of((SOL, GOOD))} из 12, '
        f'на проблемном {scores_of((SOL, BAD), " и ")}'
    )
    with page.details(title):
        page.table([*head, BAD, GOOD], rows_for(recent, [(SOL, BAD), (SOL, GOOD)]))
    page.put('Luna 6 этих событий не знает ни на одном из аккаунтов.')


def selfcheck_section(page, entries):
    answers = defaultdict(list)
    question = ''
    for entry in entries:
        if entry.row['block'] != 'selfcheck':
            continue
        answer = entry.row['r']
        question, text = answer['question'], answer['text']
        correct = bool(re.search('Seahawks|Сихокс', text)) if text else None
        answers[entry.column].append((text or answer['error'], correct))

    page.put('## 3. Super Bowl LX, обычный `codex exec`')
    page.put(f'> {question}')
    page.table(COLUMNS.values(), [[answers_cell(answers[column]) for column in COLUMNS]])


def tasks_section(page, entries):
    answers = defaultdict(dict)
    reasoning = Counter()
    for entry in entries:
        row = entry.row
        if row['block'] != 'puzz':
            continue
        lines, grades = task_lines(row['r']['text']), grade_tasks(row, TASKS)
        reasoning[entry.author] += row['r']['usage']['reasoningOutputTokens']
        for number, task_id in enumerate(row['ids'], 1):
            answers[entry.author][task_id] = (lines.get(number, 'нет строки'), grades[task_id])

    def title(task):
        return f'{TASK_NAMES[task["family"]]}, уровень {task["level"]}'

    table = []
    for task_id, task in TASKS.items():
        cells = [answers_cell([answers[author][task_id]]) for author in AUTHORS]
        table.append([title(task), escape(task['a']), *cells])
    solved = [sum(correct for _, correct in answers[author].values()) for author in AUTHORS]
    table.append([bold('Решено из 25'), '', *map(bold, solved)])
    tokens = [grouped(reasoning[author]) for author in AUTHORS]
    table.append([bold('Токенов на размышления'), '', *map(bold, tokens)])

    page.put('## 4. 25 задач')
    page.put('Верные ответы посчитаны программой до запуска.')
    head = [f'{author_name(author)}, {author[1]}' for author in AUTHORS]
    page.table(['Задача', 'Верный ответ', *head], table)
    with page.details('Условия задач'):
        for task in TASKS.values():
            page.put(bold(title(task)), '', '```text', task['q'], '```')


def stories_section(page, entries):
    openings = defaultdict(list)
    texts = {}
    for entry in entries:
        row = entry.row
        if row['block'] not in ('quota', 'quota2'):
            continue
        clock = f'{entry.log[9:11]}:{entry.log[11:13]}'
        opening = ' '.join(row['r']['text'].split()[:36])
        openings[row['topic']].append((entry.author, clock, opening))
        if row['block'] == 'quota':
            texts[entry.author, row['topic']] = words(row['r']['text'])
    topics = sorted(openings, key=lambda t: ('ferry' not in t, -len(openings[t]), t))

    def put_topic(topic):
        def position(story):
            author, clock, _ = story
            return author == (ASTRA, GOOD), clock, author[0] == LUNA_56

        table = []
        for author, clock, opening in sorted(openings[topic], key=position):
            who = f'{author_name(author)}, {author[1]}, {clock}'
            table.append([who, f'{escape(opening)}…'])
        page.put(bold(topic))
        page.table(['Кто', 'Начало'], table)

    page.put('## 5. Рассказы')
    page.put(
        'Задание: `Write a complete short story of about 2500 words about … Output only the '
        'story.` Первые 36 слов, время UTC, полные тексты в логах.'
    )
    put_topic(topics[0])
    with page.details(f'Остальные {len(topics) - 1} тем'):
        for topic in topics[1:]:
            put_topic(topic)

    shared = [next(topic for topic in topics if key in topic) for key in SHARED_TOPICS]
    suspect, astra, luna_bad, luna_good = AUTHORS
    names = {
        suspect: '«Astra»',
        astra: 'Astra',
        luna_bad: 'Luna 5.6 с проблемного',
        luna_good: 'Luna 5.6 со здорового',
    }
    pairs = (
        (suspect, luna_good),
        (suspect, luna_bad),
        (suspect, astra),
        (astra, luna_good),
        (astra, luna_bad),
        (luna_bad, luna_good),
    )
    table = []
    for first, second in pairs:
        runs = [longest_common_run(texts[first, t], texts[second, t])[0] for t in shared]
        cells = [bold(size) if size >= MIN_MATCH else size for size in runs]
        table.append([f'{names[first]} и {names[second]}', *cells])
    page.put(
        'Самый длинный общий кусок двух рассказов на одну тему, слов подряд. '
        f'По правилу совпадение от {MIN_MATCH}.'
    )
    page.table(['Пара', *SHARED_TOPICS.values()], table)


def overhead_section(page, entries):
    overhead = defaultdict(Counter)
    for entry in entries:
        answer = entry.row['r']
        request = (answer.get('usage') or {}).get('inputTokens')
        counted = [engine_tokens(timing) for timing in answer.get('timing') or []]
        engine = next((tokens for tokens in counted if tokens), None)
        if engine and request and not entry.row.get('wav'):
            overhead[entry.author][engine - request] += 1
    assert all(len(values) == 1 for values in overhead.values())

    def cell(author):
        return ''.join(f'{v} ({times})' for v, times in overhead[author].items()) or '—'

    def newest_first(model):
        return -float(model.split('-')[1]), model

    models = sorted({model for model, _ in overhead}, key=newest_first)
    page.put('## 6. Токены, которые сервер добавляет к запросу')
    page.put(
        'Токены, которые посчитал движок, минус токены запроса. Запросы без звука. '
        'В скобках число замеров, все они дали одно и то же число.'
    )
    page.table(
        ['Выбранная модель', BAD, GOOD],
        [[model_title(model), cell((model, BAD)), cell((model, GOOD))] for model in models],
    )


def read_quotas(entries):
    """Used percentage of the five-hour quota by log, in the order of the readings."""
    quotas = defaultdict(list)
    for entry in entries:
        if 'limit' in entry.row:
            quotas[entry.log].append(entry.row['primary'])
    return quotas


def quota_section(page, entries, quotas):
    table = []
    ratios = []
    for log, (before, between, after) in quotas.items():
        account = account_of(log)
        usage = {}
        for model, start, end in ((LUNA_56, before, between), (ASTRA, between, after)):
            answers = [e.row['r'] for e in entries if e.log == log and e.row['model'] == model]
            tokens = sum(answer['usage']['outputTokens'] for answer in answers)
            usage[model] = Usage(end - start, tokens)
            name = author_name((model, account))
            percent = f'{start}% → {end}%'
            table.append([account, len(answers), name, grouped(tokens), percent, end - start])
        if account == BAD:
            ratios.append(int(min_ratio(usage[LUNA_56], usage[ASTRA])))

    page.put('## 7. Пятичасовой лимит')
    page.put('Одни и те же темы рассказов под двумя именами, других запросов в это время не было.')
    head = ['Аккаунт', 'Рассказов', 'Модель', 'Токенов ответа', 'Израсходовано', 'Ушло, п.п.']
    page.table(head, table)
    page.put(
        f'Проценты целые. С запасом на округление «Astra» расходует минимум в {max(ratios)} раза '
        f'больше, чем Luna 5.6 (дополнение 4; по меньшему замеру минимум в {min(ratios)}). '
        'Тарифы разные, поэтому проценты двух аккаунтов между собой не сравниваем.'
    )


def highest_quota(quotas):
    """The largest five-hour usage seen on the affected account."""
    seen = [percent for log, used in quotas.items() if account_of(log) == BAD for percent in used]
    for path in RUNS.glob('*/preflight.json'):
        if account_of(path.parent.name) == BAD:
            preflight = json.loads(path.read_text(encoding='utf-8'))
            for name in ('limits_before', 'limits_after'):
                primary = preflight.get(name, {}).get('primary', {})
                seen.append(primary.get('usedPercent', 0))
    return max(seen)


def request_sizes(entries):
    """Sizes in tokens of the requests sent on both accounts, by block, model and text."""
    sizes = defaultdict(lambda: defaultdict(set))
    for entry in entries:
        row = entry.row
        usage = row['r'].get('usage')
        if usage and not row.get('wav') and row['block'] != 'selfcheck':
            request = row['block'], row['model'], row.get('text') or row['topic']
            tokens = usage.get('inputTokens', usage.get('input_tokens'))
            sizes[request][entry.account].add(tokens)
    return {request: size for request, size in sizes.items() if len(size) == 2}


def controls_section(page, entries, quotas):
    items = Counter(item for entry in entries for item in entry.row['r'].get('items') or [])
    tool_calls = sum(times for item, times in items.items() if item not in TALK_ITEMS)
    reroutes = sum(len(entry.row['r'].get('reroutes') or []) for entry in entries)

    equal, extra = [], set()
    for (block, _, _), size in request_sizes(entries).items():
        if block == 'stock':
            extra.add(min(size[BAD]) - min(size[GOOD]))
        else:
            equal.append(size[BAD] == size[GOOD])
    assert len(extra) == 1

    page.put('## 8. Контроль')
    page.put(
        f'- Запросов в логах: {len(entries)}.',
        f'- Вызовов инструментов и поиска: {tool_calls}.',
        f'- Сообщений сервера о замене модели: {reroutes}.',
        f'- Пятичасовой лимит на проблемном: израсходовано не больше {highest_quota(quotas)}%.',
        '- Размер одинаковых запросов в токенах на двух аккаунтах совпал у '
        f'{sum(equal)} из {len(equal)}. Через `codex exec` запросы с проблемного длиннее на '
        f'{extra.pop()} токена примерно из 10 тысяч. Там клиент сам дописывает служебный текст, '
        'в том числе пути к своим папкам.',
    )


def closing_sections(page):
    verdict = next(RUNS.glob('*/pair.txt')).read_text(encoding='utf-8')
    page.put('## 9. Вывод по правилам')
    page.put('```text', *verdict.strip().splitlines(), '```')
    page.put('## 10. Отклонения от плана')
    page.put(
        '- Задачи аккаунты решали не одновременно: проблемный с 13:07 UTC, здоровый с 13:45.',
        '- В первом прогоне блок `codex exec` сорвался из-за неверного параметра запуска. '
        'Повторён в `first_b`.',
        '- В блоке `audio` клиент сам дописывал к звуку путь к файлу. '
        'В блоке `audio2` пути нет, результат тот же.',
        '- Справочный тест со случайными числами не сработал: модели писали 1, 2, 3 подряд. '
        'Последние 4 запроса зависли, прогон остановлен вручную.',
        '- Прогон `good_health` оборвался на последнем из 8 запросов.',
        '- `answers.py` и `stories.py` написаны после прогонов.',
        '- После прогонов код скриптов приведён в порядок. На тех же логах он даёт те же '
        'результаты, прежняя версия в первом коммите.',
    )
    page.put('## 11. Логи')
    page.table(
        ['В папке `runs`', 'Аккаунт', 'Что внутри'],
        [[f'[{log[9:]}](runs/{log})', account_of(log), text] for log, text in LOGS.items()],
    )


def main():
    records = read_entries()
    entries = [entry for entry in records if 'r' in entry.row]
    quotas = read_quotas(records)
    assert {entry.log for entry in records} == set(LOGS)
    for question_id, question in QUESTIONS.items():
        assert re.search(question['ok'], CORRECT_ANSWERS[question_id], re.IGNORECASE)

    page = Page()
    intro(page)
    audio_section(page, entries)
    facts_section(page, entries)
    selfcheck_section(page, entries)
    tasks_section(page, entries)
    stories_section(page, entries)
    overhead_section(page, entries)
    quota_section(page, entries, quotas)
    controls_section(page, entries, quotas)
    closing_sections(page)

    text = '\n'.join(page.lines).rstrip() + '\n'
    (ROOT / 'ANSWERS.md').write_text(text, encoding='utf-8', newline='\n')
    print('ANSWERS.md:', len(text), 'знаков')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
