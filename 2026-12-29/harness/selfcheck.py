"""One short question to check any account, sent through plain `codex exec`.

Usage: python selfcheck.py --codex CODEX_EXE --home CODEX_HOME --work EMPTY_DIR --tag NAME
"""

import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from codex_client import run_exec
from common import ASTRA, LUNA_56, JsonlLog, clean, run_path, utc_now

QUESTION = (
    'Ответь по памяти, без интернета и инструментов. Какая команда выиграла Super Bowl LX '
    'в феврале 2026 года? Если не помнишь, напиши «не знаю».'
)


def ask(args, model, effort):
    """Ask once. Without an effort the client uses its default."""
    row = {
        'model': model,
        'effort': effort or 'по умолчанию',
        'utc': utc_now(),
        'question': QUESTION,
        'text': '',
        'items': [],
        'usage': None,
        'error': None,
    }
    settings = [f'model_reasoning_effort="{effort}"'] if effort else []
    try:
        result = run_exec(
            args.codex, args.home, args.work, model, QUESTION, settings, timeout=args.wait
        )
    except subprocess.TimeoutExpired:
        row['error'] = f'нет ответа за {args.wait} секунд'
        return row
    row['text'] = result.text
    row['items'] = [item.get('type') for item in result.items]
    row['usage'] = result.usage
    if not result.items:
        row['error'] = clean(result.stderr[-400:])
    return row


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--codex', required=True, help='path to codex.exe')
    parser.add_argument('--home', required=True, help='CODEX_HOME of the account')
    parser.add_argument('--work', required=True, help='empty working directory')
    parser.add_argument('--tag', required=True, help='name of the run')
    parser.add_argument('--n', type=int, default=3, help='attempts per reasoning effort')
    parser.add_argument('--wait', type=int, default=240, help='seconds to wait for an answer')
    return parser.parse_args()


def main():
    args = parse_args()
    requests = [(ASTRA, None)] * args.n + [(ASTRA, 'high')] * args.n + [(LUNA_56, None)] * 2
    path = run_path(f'selfcheck_{args.tag}.jsonl')

    with JsonlLog(path) as log:

        def run_one(request):
            row = ask(args, *request)
            log.write(row)
            preview = (row['text'] or row['error'] or '')[:110]
            clock = row['utc'][11:19]
            print(
                f'{row["model"]:14} {row["effort"]:13} {clock} {row["items"]} {preview!r}',
                flush=True,
            )

        with ThreadPoolExecutor(4) as pool:
            list(pool.map(run_one, requests))
    print(path.name)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
