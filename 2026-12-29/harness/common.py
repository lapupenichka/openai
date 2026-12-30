"""Paths, model names and small helpers shared by the scripts."""

import json
import re
import shutil
import threading
import time
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
MATERIALS = ROOT / 'materials'
RUNS = ROOT / 'runs'

ASTRA = 'gpt-6.3-astra'
SOL = 'gpt-6.2-sol'
LUNA_6 = 'gpt-6-luna'
LUNA_56 = 'gpt-5.6-luna'

# Secrets and identifiers that must never reach a log file.
REDACTIONS = [
    (re.compile(r'eyJ[\w-]{8,}\.[\w-]+\.[\w-]+'), '<jwt>'),
    (re.compile(r'(?i)bearer\s+[\w.\-]+'), 'Bearer <cut>'),
    (re.compile(r'\bsk-[\w-]{8,}'), '<key>'),
    (re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+'), '<email>'),
    (re.compile(r'\b(user|org|acct|account|workspace)-[A-Za-z0-9]{10,}'), r'\1-<cut>'),
    (
        re.compile(
            r'(?i)("?(?:chatgpt_?account_?id|account_?id|user_?id|email)"?\s*[:=]\s*\\?")[^"\\]+'
        ),
        r'\1<cut>',
    ),
]


def clean(text):
    """Mask tokens, keys, emails and account ids."""
    for pattern, replacement in REDACTIONS:
        text = pattern.sub(replacement, text)
    return text


def load_material(name):
    """Read one of the JSON files in materials/."""
    return json.loads((MATERIALS / name).read_text(encoding='utf-8'))


def read_jsonl(path):
    """Read a log: one JSON record per line."""
    with open(path, encoding='utf-8') as file:
        return [json.loads(line) for line in file]


def utc_now(pattern='%Y-%m-%dT%H:%M:%SZ'):
    return time.strftime(pattern, time.gmtime())


def run_path(name):
    """Path of a new run: ../runs/<UTC time>_<name>."""
    return RUNS / f'{utc_now("%Y%m%d_%H%M%SZ")}_{name}'


def save_sources(folder, *names):
    """Keep a copy of the scripts next to the log they produced."""
    for name in names:
        shutil.copyfile(HARNESS / name, folder / f'{name}.used')


def engine_tokens(timing):
    """Prompt size counted by the engine, from one timing record of the client."""
    metrics = (timing.get('payload') or {}).get('timing_metrics', {})
    return metrics.get('engine_total_prompt_tokens_total')


class JsonlLog:
    """Append-only log, one JSON record per line; can be shared between threads."""

    def __init__(self, path):
        self.file = open(path, 'a', encoding='utf-8')
        self.lock = threading.Lock()

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        self.file.close()

    def write(self, record):
        line = clean(json.dumps(record, ensure_ascii=False))
        with self.lock:
            self.file.write(line + '\n')
            self.file.flush()
