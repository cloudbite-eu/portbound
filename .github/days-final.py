#!/usr/bin/env python3
"""Makes a date's day file final (round 14): the paper the day's run is built from, which never changes after.

The news task finalises tomorrow's file at 06:10 UTC (a catch-up at 07:10); this is the site's own safety net, run
from 08:30 UTC. A file already final is left alone; a draft becomes final with the news it has; with no file at all,
a quiet day's file is written (no real news: the game makes the day's headlines from the date, the same on every
phone). Usage: days-final.py <days folder> [YYYY-MM-DD] (default: see below). Prints what it did.

13 Dec 2026: GitHub started the scheduled runs 9 to 16 hours late. A run that started after midnight UTC took the day
after tomorrow for tomorrow and made it final before the news task's 06:10 pass could write it, so 11 to 14 December
had no fresh news and no lead. Without a date it now finalises today's file if that is not final yet (the day has
begun), and tomorrow's only from 08:00 UTC, after the news task's two passes.
"""
import datetime
import json
import os
import re
import sys


def finalise(folder, date, today):
    path = os.path.join(folder, date + '.json')
    if os.path.exists(path):
        with open(path, encoding='utf-8') as fh:
            day = json.load(fh)
        if day.get('final') is True:
            print('Already final: ' + date)
            return
        day['final'] = True
        what = 'Final with its %d real news: %s' % (len(day.get('events', [])), date)
    else:
        day = {'date': date, 'v': 1, 'seed': date, 'made': today.isoformat(), 'events': [], 'final': True}
        what = 'A quiet day, final: ' + date
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(day, ensure_ascii=False, indent=1) + '\n')
    print(what)
    if not any(e.get('lead') for e in day.get('events', [])):
        # The news task should have made this day final with a fresh lead. Shown as a warning on the run's page.
        print('::warning::%s went final from the safety net with no lead: check the news task' % date)


def main(folder, date=None, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    today = now.date()
    if date:
        if not re.fullmatch(r'20\d\d-[01]\d-[0-3]\d', date):
            print('REFUSED: not a date: ' + date)
            sys.exit(1)
        finalise(folder, date, today)
        return
    finalise(folder, today.isoformat(), today)
    tomorrow = (today + datetime.timedelta(days=1)).isoformat()
    if now.hour < 8:
        print('Not yet for %s: the news task writes it from 06:10 UTC; this net makes it final from 08:00 UTC' % tomorrow)
        return
    finalise(folder, tomorrow, today)


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        print('usage: days-final.py <days folder> [YYYY-MM-DD]')
        sys.exit(2)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 and sys.argv[2] else None)
