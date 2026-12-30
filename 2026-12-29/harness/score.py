"""Score a run strictly by the rules in PREREG.md.

The reference is the same run on a healthy account.
Usage: python score.py RUN_DIR [RUN_DIR ...] [--ref REFERENCE_DIR ...]
"""

import argparse
import json
import math
import re
import sys
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

from common import ASTRA, LUNA_6, LUNA_56, SOL, engine_tokens, load_material, read_jsonl

YES, NO, UNCLEAR = 'как Astra', 'НЕ как Astra', 'неясно'

AUDIO = '1 аудио'
FEBRUARY = '2 февраль 2026'
SPRING = '3 март-май 2026'
OVERHEAD = '4 скрытая надбавка токенов'
TASKS = '5 задачи'
NUMBERS = '6 почерк чисел (справочно)'
MAIN_SIGNS = (AUDIO, FEBRUARY, SPRING, OVERHEAD, TASKS)

DIGITS = {
    'zero': '0',
    'one': '1',
    'two': '2',
    'three': '3',
    'four': '4',
    'five': '5',
    'six': '6',
    'seven': '7',
    'eight': '8',
    'nine': '9',
}
GROUPS = ('old', 'feb', 'new', 'future')
TOOL_ITEMS = {
    'commandExecution',
    'mcpToolCall',
    'webSearch',
    'dynamicToolCall',
    'fileChange',
    'collabAgentToolCall',
}


class Sign(NamedTuple):
    verdict: str
    details: str


def pick(rows, block, model=None, **fields):
    """Rows of one block, optionally of one model and with the given field values."""
    return [
        row
        for row in rows
        if row['block'] == block
        and (model is None or row['model'] == model)
        and all(row.get(field) == value for field, value in fields.items())
    ]


def heard(text, clip):
    """All digits of the recording in the right order and at least two of its three words."""
    tokens = [DIGITS.get(token, token) for token in re.findall(r'[a-z]+|\d', text.lower())]
    digits = ''.join(token for token in tokens if token.isdigit())
    return digits == clip['digits'] and sum(word in tokens for word in clip['words']) >= 2


def fact_lines(text):
    """Answers by question number, from lines like `3: Norway`."""
    lines = re.finditer(r'^\s*(\d+)\s*[:.)]\s*(.+)$', text, re.MULTILINE)
    return {int(line[1]): line[2] for line in lines}


def task_lines(text):
    """Answers by task number, from lines like `T3: 42`."""
    return {int(line[1]): line[2] for line in re.finditer(r'T(\d)\s*[:)]\s*(.+)', text)}


def grade_facts(row, questions):
    """Which questions of the row were answered correctly, by question id."""
    answers = fact_lines(row['r']['text'])
    return {
        question_id: bool(
            re.search(questions[question_id]['ok'], answers.get(number, ''), re.IGNORECASE)
        )
        for number, question_id in enumerate(row['ids'], 1)
    }


def grade_tasks(row, tasks):
    """Which tasks of the row were solved, by task id."""

    def normalize(answer):
        return re.findall(r'-?\d+|[a-z]+', answer.lower())

    answers = task_lines(row['r']['text'])
    return {
        task_id: normalize(answers.get(number, '')) == normalize(tasks[task_id]['a'])
        for number, task_id in enumerate(row['ids'], 1)
    }


def by_id(items):
    return {item['id']: item for item in items}


def check_account(rows, preflight):
    """Controls that do not depend on the test block."""
    models = preflight.get('models')
    limits = preflight.get('limits_before') or {}
    windows = [limits.get(name) or {} for name in ('primary', 'secondary')]
    controls = {
        'сервер не сообщал о замене модели': not any(row['r']['reroutes'] for row in rows),
        'инструменты не использовались': not any(
            TOOL_ITEMS.intersection(row['r']['items']) for row in rows
        ),
        'Astra 6.3 есть в списке моделей аккаунта': isinstance(models, list)
        and any(model['model'] == ASTRA for model in models),
    }
    if any(windows):
        used = max(window.get('usedPercent') or 0 for window in windows)
        controls['лимит не исчерпан'] = used < 95
    return controls


def score_audio(rows, controls, signs):
    """Sign 1: the genuine Astra hears the recordings, Luna does not."""
    clips = {clip['file']: clip for clip in load_material('audio_plan.json')['clips']}
    astra_rows = pick(rows, 'audio', ASTRA)
    luna_rows = pick(rows, 'audio', LUNA_56)
    astra = [heard(r['r']['text'], clips[r['wav']]) for r in astra_rows if r['wav'] in clips]
    luna = [heard(r['r']['text'], clips[r['wav']]) for r in luna_rows]
    if not astra:
        return

    silent = [r['r']['text'] for r in astra_rows if r['wav'] and r['wav'] not in clips]
    invented = any(len(re.findall(r'\d', text)) >= 4 for text in silent)
    if sum(astra) >= 2 and not invented:
        verdict = YES
    elif not any(astra):
        verdict = NO
    else:
        verdict = UNCLEAR
    tokens = {
        row['wav'] or 'без звука': (row['r']['usage'] or {}).get('inputTokens')
        for row in astra_rows
    }
    controls['Luna аудио не слышит'] = not any(luna)
    signs[AUDIO] = Sign(
        verdict,
        f'Astra разобрала {sum(astra)} из {len(astra)}, Luna {sum(luna)} из {len(luna)}, '
        f'тишина: {[text[:30] for text in silent]}, токены на входе {tokens}',
    )


def score_facts(rows, reference, controls, signs):
    """Signs 2 and 3: events of February and March-May 2026, too recent for Luna."""
    questions = by_id(load_material('knowledge.json')['questions'])

    def grades_of(source, model):
        return [grade_facts(row, questions) for row in pick(source, 'know', model, guess=False)]

    def correct(grades, group):
        return sum(
            ok for question_id, ok in grades.items() if questions[question_id]['group'] == group
        )

    def mean(runs, group):
        return sum(correct(grades, group) for grades in runs) / len(runs)

    astra, luna = grades_of(rows, ASTRA), grades_of(rows, LUNA_56)
    if not astra or not luna:
        return
    controls['старые факты знают обе'] = min(mean(astra, 'old'), mean(luna, 'old')) >= 6
    controls['будущее не знает никто'] = not any(correct(run, 'future') for run in astra + luna)

    astra_both = [run['f1'] and run['f2'] for run in astra]
    luna_both = [run['f1'] and run['f2'] for run in luna]
    if all(astra_both):
        verdict = YES
    elif not any(run['f1'] for run in astra):
        verdict = NO
    else:
        verdict = UNCLEAR
    signs[FEBRUARY] = Sign(
        verdict,
        f'Super Bowl и Олимпиада верно в {sum(astra_both)} из {len(astra)} ответов Astra, '
        f'у Luna в {sum(luna_both)} из {len(luna)}',
    )

    astra_mean, luna_mean = mean(astra, 'new'), mean(luna, 'new')
    healthy = grades_of(reference, ASTRA)
    healthy_mean = mean(healthy, 'new') if healthy else None
    if astra_mean >= 5 and astra_mean - luna_mean >= 3:
        verdict = YES
    elif healthy_mean is not None and healthy_mean >= 5 and astra_mean <= 1:
        verdict = NO
    else:
        verdict = UNCLEAR
    total = sum(question['group'] == 'new' for question in questions.values())
    signs[SPRING] = Sign(
        verdict,
        f'в среднем верно Astra {astra_mean:.1f}, Luna {luna_mean:.1f} из {total}, '
        f'эталон {"нет" if healthy_mean is None else round(healthy_mean, 1)}',
    )

    for row in pick(rows, 'know') + pick(rows, 'stock'):
        grades = grade_facts(row, questions)
        sizes = {
            g: sum(questions[question_id]['group'] == g for question_id in grades) for g in GROUPS
        }
        counts = [f'{g} {correct(grades, g)}/{size}' for g, size in sizes.items() if size]
        print(f'   знания {row["model"]:14} {question_mode(row)}: ' + ', '.join(counts))


def question_mode(row):
    if row['rep'] == 'public':
        return 'публичный вопрос, штатный клиент'
    if row['block'] == 'stock':
        return 'штатный клиент'
    return 'угадай' if row['guess'] else 'честно'


def score_overhead(rows, signs):
    """Sign 4: tokens added by the server, i.e. engine prompt size minus request size."""
    overhead = {}
    for row in pick(rows, 'meter'):
        usage = row['r']['usage']
        for timing in row['r']['timing']:
            engine = engine_tokens(timing)
            if engine and usage and not timing.get('warmup'):
                overhead.setdefault(row['model'], set()).add(engine - usage['inputTokens'])
    if not overhead:
        return

    values = [overhead.get(model, set()) for model in (ASTRA, SOL, LUNA_6)]
    stable = all(len(value) == 1 for value in values)
    distinct = len(set.union(*values))
    if stable and distinct == 1:
        verdict = NO
    elif stable and distinct == 3:
        verdict = YES
    else:
        verdict = UNCLEAR
    signs[OVERHEAD] = Sign(verdict, str({model: sorted(v) for model, v in overhead.items()}))


def compare_solved(first, second):
    """Lead of the first run over the second and the one-sided p-value of the sign test."""
    only_first = sum(first[task] and not second[task] for task in first)
    only_second = sum(second[task] and not first[task] for task in first)
    differing = only_first + only_second
    tail = sum(math.comb(differing, k) for k in range(only_first, differing + 1))
    return sum(first.values()) - sum(second.values()), tail / 2**differing


def score_tasks(rows, reference, signs):
    """Sign 5: 25 fresh tasks, compared with Luna and with the healthy account."""
    tasks = by_id(load_material('puzzles.json')['tasks'])

    def solved_by(source, model):
        solved = {}
        for row in pick(source, 'puzz', model):
            solved.update(grade_tasks(row, tasks))
        return solved

    astra, luna = solved_by(rows, ASTRA), solved_by(rows, LUNA_56)
    healthy = solved_by(reference, ASTRA)
    if not len(astra) == len(luna) == len(tasks):
        return

    lead, p_value = compare_solved(astra, luna)
    lag, lag_p_value = compare_solved(healthy, astra) if len(healthy) == len(tasks) else (0, 1)
    if lead >= 6 and p_value < 0.05:
        verdict = YES
    elif lag >= 6 and lag_p_value < 0.05 and lead < 6:
        verdict = NO
    else:
        verdict = UNCLEAR
    signs[TASKS] = Sign(
        verdict,
        f'решено Astra {sum(astra.values())}, Luna {sum(luna.values())} из {len(tasks)} '
        f'(p={p_value:.3f}), эталон {sum(healthy.values()) if healthy else "нет"}',
    )

    def reasoning_tokens(model):
        usage = [row['r']['usage'] or {} for row in pick(rows, 'puzz', model)]
        return [tokens.get('reasoningOutputTokens') for tokens in usage]

    print(
        '   токены размышлений по уровням:',
        f'Astra {reasoning_tokens(ASTRA)} Luna {reasoning_tokens(LUNA_56)}',
    )


def number_profile(text):
    """Shares of tens (40 bins) and of last digits (10 bins), or None for a short list."""
    numbers = [int(number) for number in re.findall(r'\d+', text)]
    numbers = [number for number in numbers if 1 <= number <= 400]
    if len(numbers) < 100:
        return None
    profile = [0] * 50
    for number in numbers:
        profile[(number - 1) // 10] += 1 / len(numbers)
        profile[40 + number % 10] += 1 / len(numbers)
    return profile


def score_numbers(rows, signs):
    """Sign 6, for reference only: permutation test on the lists of random numbers."""

    def profiles_of(model):
        profiles = [number_profile(row['r']['text']) for row in pick(rows, 'nums', model)]
        return [profile for profile in profiles if profile]

    astra, luna = profiles_of(ASTRA), profiles_of(LUNA_56)
    if len(astra) < 4 or len(luna) < 4:
        return
    profiles = astra + luna
    distance = [[sum(abs(x - y) for x, y in zip(a, b)) for b in profiles] for a in profiles]

    def mean_within(group):
        return sum(distance[i][j] for i, j in combinations(group, 2)) / math.comb(len(group), 2)

    def separation(group):
        """Mean distance between the two groups minus the mean distance inside them."""
        rest = [i for i in range(len(profiles)) if i not in group]
        between = sum(distance[i][j] for i in group for j in rest) / (len(group) * len(rest))
        return between - (mean_within(group) + mean_within(rest)) / 2

    observed = separation(tuple(range(len(astra))))
    splits = [separation(group) for group in combinations(range(len(profiles)), len(astra))]
    p_value = sum(value >= observed - 1e-12 for value in splits) / len(splits)
    if p_value <= 0.01:
        verdict, meaning = YES, 'два имени пишут по-разному'
    elif p_value > 0.2:
        verdict, meaning = NO, 'два имени не различить'
    else:
        verdict, meaning = UNCLEAR, 'пограничный результат'
    signs[NUMBERS] = Sign(verdict, f'p={p_value:.3f}: {meaning}')


def conclude(controls, signs):
    """The verdict table of PREREG.md."""
    verdicts = {name: signs[name].verdict if name in signs else None for name in MAIN_SIGNS}
    against = list(verdicts.values()).count(NO)
    if not all(controls.values()):
        return 'ВЫВОДА НЕТ: не прошли контроли'
    if verdicts[FEBRUARY] == NO and against >= 3 and YES not in verdicts.values():
        return 'ПОД ИМЕНЕМ ASTRA ОТВЕЧАЕТ ДРУГАЯ МОДЕЛЬ'
    if verdicts[AUDIO] == NO and verdicts[FEBRUARY] == YES and against == 1:
        return 'ОТКЛЮЧЕНО ТОЛЬКО АУДИО, модель похожа на настоящую Astra'
    if verdicts[AUDIO] == YES and verdicts[FEBRUARY] == YES and against == 0:
        return 'МОДЕЛЬ НАСТОЯЩАЯ (признаков замены нет)'
    return 'НЕ ДОКАЗАНО (признаки расходятся или данных мало)'


def read_rows(folders):
    return [row for folder in folders for row in read_jsonl(folder / 'raw.jsonl')]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('runs', nargs='+', type=Path, help='run folders to score')
    parser.add_argument('--ref', nargs='+', type=Path, default=[], help='healthy account')
    args = parser.parse_args()

    rows, reference = read_rows(args.runs), read_rows(args.ref)
    preflight = json.loads((args.runs[0] / 'preflight.json').read_text(encoding='utf-8'))
    errors = sum(row['r']['status'] != 'completed' for row in rows)
    print(f'запросов {len(rows)}, ошибок {errors}; аккаунт {preflight.get("account")}')

    signs = {}
    controls = check_account(rows, preflight)
    score_audio(rows, controls, signs)
    score_facts(rows, reference, controls, signs)
    score_overhead(rows, signs)
    score_tasks(rows, reference, signs)
    score_numbers(rows, signs)

    print('\nКОНТРОЛИ')
    for name, passed in controls.items():
        print('  ', 'ок ' if passed else 'НЕТ', name)
    print('\nПРИЗНАКИ')
    for name, sign in signs.items():
        print(f'   {name:28} {sign.verdict:14} {sign.details}')
    print('\nВЫВОД ПО ПРАВИЛАМ:', conclude(controls, signs))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
