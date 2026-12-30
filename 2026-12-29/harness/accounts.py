"""Pre-flight check for a paired run: the two login folders must belong to different accounts.

Also prints the plan, quota usage and whether GPT-6.3 Astra is available. Emails are masked and
never stored.
Usage: python accounts.py --codex CODEX_EXE --work EMPTY_DIR CODEX_HOME_1 CODEX_HOME_2
"""

import argparse
import os
import sys

from codex_client import AppServer
from common import ASTRA


def mask(email):
    """Keep the edges of the name and of the domain, hide the rest."""
    name, _, domain = email.partition('@')
    zone = domain.rsplit('.', 1)[-1]
    return f'{name[:2]}***{name[-1:]}@{domain[:1]}***.{zone}'


def check(exe, home, workdir):
    """Returns the email (None without a login) and a one-line summary of the account."""
    settings = ['check_for_update_on_startup=false', 'analytics.enabled=false']
    with AppServer(exe, home, workdir, os.devnull, settings) as server:
        account = server.call('account/read').get('account') or {}
        if not account:
            return None, f'{home}: не вошли'
        limits = server.call('account/rateLimits/read').get('rateLimits') or {}
        models = server.call('model/list', {'limit': 100, 'includeHidden': True})['data']

    email = account.get('email', '')
    has_astra = any(model['model'] == ASTRA for model in models)
    five_hours = (limits.get('primary') or {}).get('usedPercent')
    week = (limits.get('secondary') or {}).get('usedPercent')
    return email, (
        f'{home}: {mask(email)}, план {account.get("planType")}, '
        f'Astra 6.3 {"есть" if has_astra else "НЕТ"}, '
        f'израсходовано {five_hours}% за 5 часов и {week}% за неделю'
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--codex', required=True, help='path to codex.exe')
    parser.add_argument('--work', required=True, help='empty working directory')
    parser.add_argument('homes', nargs=2, help='CODEX_HOME of each account')
    args = parser.parse_args()

    emails = []
    for home in args.homes:
        email, summary = check(args.codex, home, args.work)
        emails.append(email)
        print(summary)
    different = all(emails) and emails[0].lower() != emails[1].lower()
    print('аккаунты разные:', 'ДА' if different else 'НЕТ')
    return 0 if different else 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
