"""Second quota measurement, 12 stories per model. Decision rule: PREREG.md, addendum 4.

Usage: python quota2.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR
"""

import sys

from quota import TOPICS, describe, measure, min_ratio, parse_args

MORE_TOPICS = [
    'a violin maker who loses her hearing',
    'two brothers digging a well in a dry valley',
    "a night nurse on New Year's Eve",
    'a beekeeper teaching his granddaughter',
    'a mapmaker sent to an island that is not on any map',
    'an old projectionist closing a small cinema',
]


def main():
    result = measure(parse_args(), 'quota2', TOPICS + MORE_TOPICS, workers=4, pause=20)
    if result.valid:
        verdict = f'минимум в {min_ratio(result.luna, result.astra):.2f} раза больше'
    else:
        verdict = 'замер негоден'
    text = f'{describe(result)}\nПО ПРАВИЛУ: {verdict}'
    (result.folder / 'result.txt').write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
