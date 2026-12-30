"""Pre-flight check for a paired run: the two login folders must belong to different accounts.

Also prints the plan, quota usage and whether GPT-6.3 Astra is available. Emails are masked and never stored.
Usage: python accounts.py --codex CODEX_EXE --work EMPTY_DIR CODEX_HOME_1 CODEX_HOME_2
"""
import argparse, os, sys
from codex_client import AppServer


def mask(m): n, _, d = m.partition('@'); return f'{n[:2]}***{n[-1:]}@{d[:1]}***.{d.rsplit(".", 1)[-1]}'


def look(exe, home, work):
    S = AppServer(exe, home, work, os.devnull, ['check_for_update_on_startup=false', 'analytics.enabled=false'])
    try:
        a = S.call('account/read').get('account') or {}
        if not a: return None, f'{home}: не вошли'
        w = S.call('account/rateLimits/read').get('rateLimits') or {}; ms = {m['model'] for m in S.call('model/list', {'limit': 100, 'includeHidden': True})['data']}
        return a.get('email', ''), f"{home}: {mask(a.get('email', ''))}, план {a.get('planType')}, Astra 6.3 {'есть' if 'gpt-6.3-astra' in ms else 'НЕТ'}, израсходовано {(w.get('primary') or {}).get('usedPercent')}% за 5 часов и {(w.get('secondary') or {}).get('usedPercent')}% за неделю"
    finally: S.close()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); ap = argparse.ArgumentParser(); ap.add_argument('--codex', required=True); ap.add_argument('--work', required=True); ap.add_argument('homes', nargs=2); a = ap.parse_args()
    R = [look(a.codex, h, a.work) for h in a.homes]; [print(t) for _, t in R]; ok = all(m for m, _ in R) and R[0][0].lower() != R[1][0].lower(); print('аккаунты разные:', 'ДА' if ok else 'НЕТ'); sys.exit(0 if ok else 1)
