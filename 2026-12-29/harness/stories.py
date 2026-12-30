"""Compare stories written under GPT-6.3 Astra and GPT-5.6 Luna on the same topics.

Shows the shared opening, the longest common passage and shared names. The baseline is the same
comparison across different topics.
Exploratory: written after the quota measurement, not part of the verdict.
Usage: python stories.py QUOTA_RUN_DIR
"""

import re
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from common import ASTRA, LUNA_56, read_jsonl


def words(text):
    return re.findall(r"[A-Za-z0-9'’]+", text)


def longest_common_run(first, second):
    """Longest run of words found in both lists. Returns its length and text."""
    matcher = SequenceMatcher(None, first, second, autojunk=False)
    match = matcher.find_longest_match(0, len(first), 0, len(second))
    return match.size, ' '.join(first[match.a : match.a + match.size])


def shared_opening(first, second):
    """Number of identical words from the very beginning."""
    for position, (left, right) in enumerate(zip(first, second)):
        if left != right:
            return position
    return min(len(first), len(second))


def frequent_names(text):
    """Capitalized words inside sentences that occur at least three times."""
    counts = Counter(re.findall(r'(?<=[a-z,] )[A-Z][a-z]{2,}', text))
    return {name for name, count in counts.items() if count >= 3}


def excerpt(text, size=170):
    return ' '.join(text.split())[:size]


def main(folder):
    rows = [row for row in read_jsonl(Path(folder) / 'raw.jsonl') if 'r' in row]
    stories = {(row['model'], row['topic']): row['r']['text'] for row in rows}
    topics = list(dict.fromkeys(topic for _, topic in stories))

    for topic in topics:
        astra, luna = stories[ASTRA, topic], stories[LUNA_56, topic]
        size, passage = longest_common_run(words(astra), words(luna))
        print(f'\n{topic}')
        print(
            '  одинаковых слов подряд с самого начала:', shared_opening(words(astra), words(luna))
        )
        print(f'  самый длинный общий кусок: {size} слов: "{passage[:160]}"')
        print('  общие имена:', sorted(frequent_names(astra) & frequent_names(luna)))
        print('  Astra:', excerpt(astra))
        print('  Luna: ', excerpt(luna))

    baseline = [
        longest_common_run(words(stories[ASTRA, first]), words(stories[LUNA_56, second]))[0]
        for first in topics
        for second in topics
        if first != second
    ]
    print(
        '\nфон, рассказы на разные темы: самый длинный общий кусок в среднем '
        f'{sum(baseline) / len(baseline):.1f} слов, максимум {max(baseline)}'
    )


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1])
