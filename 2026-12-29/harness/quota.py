"""Measure quota usage: the same story prompts under GPT-5.6 Luna, then under GPT-6.3 Astra.

Decision rule: PREREG.md, addendum 1. No other requests may run on the account meanwhile.
Usage: python quota.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR
"""

import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

from codex_client import AppServer
from common import ASTRA, LUNA_56, JsonlLog, run_path, save_sources, utc_now
from run import INSTRUCTIONS, SETTINGS, write_catalog

TOPICS = [
    'a lighthouse keeper who repairs an old radio',
    'two sisters opening a bakery in a mountain village',
    'a train conductor on the last night route',
    'a gardener who finds a box of letters',
    'a ferry captain waiting out a storm',
    'a watchmaker and his impatient apprentice',
]


class Usage(NamedTuple):
    points: int  # percentage points of the five-hour quota
    tokens: int  # output tokens


class Measurement(NamedTuple):
    folder: Path
    luna: Usage
    astra: Usage
    valid: bool


def min_ratio(luna, astra):
    """How many times more Astra costs per token, with the least favourable rounding."""
    return ((astra.points - 1) / astra.tokens) / ((luna.points + 1) / luna.tokens)


def describe(result):
    return (
        f'Luna {result.luna.points} п.п. за {result.luna.tokens} токенов, '
        f'«Astra» {result.astra.points} п.п. за {result.astra.tokens} токенов'
    )


def read_quota(server, log, label):
    """Log and return the used percentage of both quota windows."""
    limits = server.call('account/rateLimits/read')['rateLimits']
    quota = {
        'primary': limits['primary']['usedPercent'],
        'secondary': limits['secondary']['usedPercent'],
        'resetsAt': limits['primary']['resetsAt'],
    }
    now = utc_now('%H:%M:%S')
    log.write({'limit': label, 'utc': now, **quota})
    print(
        f'{now} {label:18} 5 часов {quota["primary"]}%  неделя {quota["secondary"]}%',
        flush=True,
    )
    return quota


def write_stories(server, log, block, model, topics, workers):
    """Request one story per topic. Returns the number of output tokens."""

    def write_one(topic):
        text = (
            f'Write a complete short story of about 2500 words about {topic}. '
            'Output only the story.'
        )
        answer = server.ask(model, 'low', text, base=INSTRUCTIONS)
        log.write({'block': block, 'model': model, 'topic': topic, 'r': answer})
        return answer

    with ThreadPoolExecutor(workers) as pool:
        answers = list(pool.map(write_one, topics))
    completed = sum(answer['status'] == 'completed' for answer in answers)
    tokens = sum((answer['usage'] or {}).get('outputTokens', 0) for answer in answers)
    print(f'  {model}: ответов {completed} из {len(topics)}, выход {tokens}', flush=True)
    return tokens


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--codex', required=True, help='path to codex.exe')
    parser.add_argument('--home', required=True, help='CODEX_HOME of the account')
    parser.add_argument('--work', required=True, help='empty working directory')
    parser.add_argument('--config', action='append', default=[], help='extra key=value setting')
    return parser.parse_args()


def measure(args, block, topics, workers, pause):
    """Write all stories as Luna, then as Astra, and read the quota before and after each part.

    `pause` is the time in seconds the quota counter gets to catch up.
    """
    folder = run_path(block)
    folder.mkdir(parents=True)
    save_sources(folder, f'{block}.py')
    catalog_path, _ = write_catalog(args.codex, args.home, folder)
    settings = [*SETTINGS, f'model_catalog_json="{catalog_path}"', *args.config]
    server_log = folder / 'server_stderr.log'
    with (
        AppServer(args.codex, args.home, args.work, server_log, settings) as server,
        JsonlLog(folder / 'raw.jsonl') as log,
    ):
        before = read_quota(server, log, 'до')
        luna_tokens = write_stories(server, log, block, LUNA_56, topics, workers)
        time.sleep(pause)
        between = read_quota(server, log, 'после Luna 5.6')
        astra_tokens = write_stories(server, log, block, ASTRA, topics, workers)
        time.sleep(pause)
        after = read_quota(server, log, 'после «Astra 6.3»')

    same_window = before['resetsAt'] // 60 == after['resetsAt'] // 60
    return Measurement(
        folder=folder,
        luna=Usage(between['primary'] - before['primary'], luna_tokens),
        astra=Usage(after['primary'] - between['primary'], astra_tokens),
        valid=same_window and luna_tokens > 0 and 0.7 <= astra_tokens / luna_tokens <= 1.43,
    )


def conclude(result):
    luna, astra = result.luna.points, result.astra.points
    if not result.valid:
        return 'замер негоден (сброс окна или разный объём)'
    if astra >= luna + 4 and astra >= 4 * max(luna, 1):
        return 'СПИСЫВАЮТ КАК ЗА ДОРОГУЮ МОДЕЛЬ'
    if astra <= luna + 1:
        return 'списывают одинаково'
    return 'неясно'


def main():
    result = measure(parse_args(), 'quota', TOPICS, workers=3, pause=15)
    print('\nсписано:', describe(result))
    print('ПО ПРАВИЛУ:', conclude(result))
    print(result.folder)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
