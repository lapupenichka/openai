"""Controlled check of the matching stories. Decision rule: PREREG.md, addendum 3.

Usage: python stories_pair.py AFFECTED_RUN_DIR HEALTHY_RUN_DIR
"""

import sys
from itertools import combinations
from pathlib import Path

from common import ASTRA, LUNA_56, read_jsonl
from stories import longest_common_run, words

MIN_MATCH = 12  # words in a row
AUTHORS = ('«Astra» проблемного', 'Luna проблемного', 'Astra здорового', 'Luna здорового')


def load_stories(folder):
    """Completed stories by model and topic."""
    return {
        (row['model'], row['topic']): row['r']['text']
        for row in read_jsonl(Path(folder) / 'raw.jsonl')
        if 'r' in row and row['r']['status'] == 'completed'
    }


def conclude(matches):
    """`matches` holds the number of matching topics for every pair of authors."""
    suspect, luna_affected, astra, luna_healthy = AUTHORS
    like_luna = matches[suspect, luna_healthy] > 0
    like_astra = matches[suspect, astra] > 0
    controls_clean = matches[luna_affected, astra] == 0 and matches[astra, luna_healthy] == 0
    if like_luna and not like_astra and controls_clean:
        return 'ПИШЕТ КАК LUNA 5.6, А НЕ КАК НАСТОЯЩАЯ ASTRA'
    if like_astra and not like_luna and controls_clean:
        return 'ПИШЕТ КАК НАСТОЯЩАЯ ASTRA'
    return 'НЕЯСНО'


def main(affected_folder, healthy_folder):
    affected, healthy = load_stories(affected_folder), load_stories(healthy_folder)
    topics = list(dict.fromkeys(topic for _, topic in affected))
    sources = ((affected, ASTRA), (affected, LUNA_56), (healthy, ASTRA), (healthy, LUNA_56))
    texts = {
        author: [words(stories.get((model, topic), '')) for topic in topics]
        for author, (stories, model) in zip(AUTHORS, sources)
    }

    print(
        'Самый длинный общий кусок рассказов на одну тему, слов подряд. '
        f'Совпадение: от {MIN_MATCH}.\nТемы: {"; ".join(topics)}\n'
    )
    matches = {}
    for first, second in combinations(AUTHORS, 2):
        runs = [longest_common_run(a, b) for a, b in zip(texts[first], texts[second])]
        passages = [passage for size, passage in runs if size >= MIN_MATCH]
        matches[first, second] = len(passages)
        sizes = [size for size, _ in runs]
        print(f'{first:21} и {second:18} {sizes}  совпадений {len(passages)} из {len(topics)}')
        for passage in passages:
            print(f'      "{passage}"')
    print('\nПО ПРАВИЛУ:', conclude(matches))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(*sys.argv[1:3])
