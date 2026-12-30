"""Run the affected and the healthy account at the same time: one machine, one codex.exe, identical requests.

Decision rules: PREREG.md, addendum 2. Scoring: score.py.
Usage: python pair.py --codex CODEX_EXE --work EMPTY_DIR --good HEALTHY_CODEX_HOME --bad AFFECTED_CODEX_HOME
"""
import argparse, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; RUNS = HERE.parent / 'runs'; REAL, SWAP = 'МОДЕЛЬ НАСТОЯЩАЯ', 'ОТВЕЧАЕТ ДРУГАЯ МОДЕЛЬ'


def decide(good, bad):
    if REAL in good and SWAP in bad: return 'ПОДМЕНА ПОДТВЕРЖДЕНА СВОИМ ЭТАЛОНОМ: отличается только аккаунт'
    if SWAP in good and SWAP in bad: return 'ВЫВОД О ПОДМЕНЕ СНИМАЕТСЯ: здоровый аккаунт ведёт себя так же'
    return 'НЕ ДОКАЗАНО: результаты не подходят ни под одно правило'


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ('--codex', '--work', '--good', '--bad')]; ap.add_argument('--blocks', default='pre,meter,audio,audio2,know,stock'); ap.add_argument('--parallel', default='2'); ap.add_argument('--tag', default='pair')
    ap.add_argument('--config', action='append', default=[], help='settings shared by both accounts'); ap.add_argument('--bad-config', action='append', default=[]); ap.add_argument('--good-config', action='append', default=[]); ap.add_argument('--catalog'); a = ap.parse_args(); P = {}
    for who, home, cfg in (('good', a.good, a.good_config), ('bad', a.bad, a.bad_config)):
        P[who] = subprocess.Popen([sys.executable, 'run.py', '--codex', a.codex, '--home', home, '--work', a.work, '--tag', f'{a.tag}_{who}', '--parallel', a.parallel, '--blocks', a.blocks] + (['--catalog', a.catalog] if a.catalog else []) + sum([['--config', c] for c in a.config + cfg], []), cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = {w: p.communicate(timeout=560)[0].decode('utf-8', 'replace') for w, p in P.items()}; D = {w: sorted(RUNS.glob(f'*_{a.tag}_{w}'))[-1] for w in P}; res = {}
    for w, title in (('good', 'ЗДОРОВЫЙ АККАУНТ'), ('bad', 'ПРОБЛЕМНЫЙ АККАУНТ')):
        s = subprocess.run([sys.executable, 'score.py', str(D[w])] + (['--ref', str(D['good'])] if w == 'bad' else []), cwd=HERE, capture_output=True, text=True, encoding='utf-8'); t = s.stdout or s.stderr[-800:] + out[w][-800:]
        (D[w] / 'score.txt').write_text(t, encoding='utf-8'); res[w] = t.strip().splitlines()[-1]; print(f'===== {title}  {D[w].name}\n{t}')
    v = decide(res['good'], res['bad']); print('ИТОГ ПО ДОПОЛНЕНИЮ 2:', v); (D['good'] / 'pair.txt').write_text(f"здоровый {D['good'].name}: {res['good']}\nпроблемный {D['bad'].name}: {res['bad']}\nИТОГ ПО ДОПОЛНЕНИЮ 2: {v}\n", encoding='utf-8')


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
