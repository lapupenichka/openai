"""Run the affected and the healthy account at the same time.

One machine, one codex.exe, identical requests. Decision rules: PREREG.md, addendum 2.
Scoring: score.py.
Usage: python pair.py --codex CODEX_EXE --work EMPTY_DIR --good HEALTHY_HOME --bad AFFECTED_HOME
"""

import argparse
import subprocess
import sys

from common import HARNESS, RUNS

GENUINE, SWAPPED = 'МОДЕЛЬ НАСТОЯЩАЯ', 'ОТВЕЧАЕТ ДРУГАЯ МОДЕЛЬ'
TITLES = {'good': 'ЗДОРОВЫЙ АККАУНТ', 'bad': 'ПРОБЛЕМНЫЙ АККАУНТ'}


def conclude(good, bad):
    if GENUINE in good and SWAPPED in bad:
        return 'ПОДМЕНА ПОДТВЕРЖДЕНА СВОИМ ЭТАЛОНОМ: отличается только аккаунт'
    if SWAPPED in good and SWAPPED in bad:
        return 'ВЫВОД О ПОДМЕНЕ СНИМАЕТСЯ: здоровый аккаунт ведёт себя так же'
    return 'НЕ ДОКАЗАНО: результаты не подходят ни под одно правило'


def start_run(args, who, home, settings):
    """Start run.py for one account."""
    command = [sys.executable, 'run.py', '--codex', args.codex, '--home', home]
    command += ['--work', args.work, '--tag', f'{args.tag}_{who}']
    command += ['--parallel', args.parallel, '--blocks', args.blocks]
    if args.catalog:
        command += ['--catalog', args.catalog]
    for setting in args.config + settings:
        command += ['--config', setting]
    return subprocess.Popen(command, cwd=HARNESS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def score_run(folder, reference, run_output):
    """Report of score.py, or the end of both outputs if it failed."""
    command = [sys.executable, 'score.py', str(folder)]
    if reference:
        command += ['--ref', str(reference)]
    score = subprocess.run(command, cwd=HARNESS, capture_output=True, text=True, encoding='utf-8')
    return score.stdout or score.stderr[-800:] + run_output[-800:]


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--codex', required=True, help='path to codex.exe')
    parser.add_argument('--work', required=True, help='empty working directory')
    parser.add_argument('--good', required=True, help='CODEX_HOME of the healthy account')
    parser.add_argument('--bad', required=True, help='CODEX_HOME of the affected account')
    parser.add_argument('--blocks', default='pre,meter,audio,audio2,know,stock')
    parser.add_argument('--parallel', default='2')
    parser.add_argument('--tag', default='pair', help='name of the run')
    parser.add_argument('--config', action='append', default=[], help='setting for both accounts')
    parser.add_argument('--good-config', action='append', default=[])
    parser.add_argument('--bad-config', action='append', default=[])
    parser.add_argument('--catalog', help='model catalog file, dry runs only')
    return parser.parse_args()


def main():
    args = parse_args()
    processes = {
        'good': start_run(args, 'good', args.good, args.good_config),
        'bad': start_run(args, 'bad', args.bad, args.bad_config),
    }
    outputs = {
        who: process.communicate(timeout=560)[0].decode('utf-8', 'replace')
        for who, process in processes.items()
    }
    folders = {who: sorted(RUNS.glob(f'*_{args.tag}_{who}'))[-1] for who in processes}

    verdicts = {}
    for who, title in TITLES.items():
        folder = folders[who]
        reference = folders['good'] if who == 'bad' else None
        report = score_run(folder, reference, outputs[who])
        (folder / 'score.txt').write_text(report, encoding='utf-8')
        verdicts[who] = report.strip().splitlines()[-1]
        print(f'===== {title}  {folder.name}\n{report}')

    result = f'ИТОГ ПО ДОПОЛНЕНИЮ 2: {conclude(verdicts["good"], verdicts["bad"])}'
    print(result)
    (folders['good'] / 'pair.txt').write_text(
        f'здоровый {folders["good"].name}: {verdicts["good"]}\n'
        f'проблемный {folders["bad"].name}: {verdicts["bad"]}\n'
        f'{result}\n',
        encoding='utf-8',
    )


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
