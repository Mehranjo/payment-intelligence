"""Rebuild a deterministic portfolio case. Python 3.10+, standard library."""
import csv
import json
import random
import sqlite3
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BANKS = ('Atlas', 'Birch', 'Cedar', 'Delta')
HOURS = 168
N = 1_000_000


def events():
    rng = random.Random(841)
    for i in range(N):
        hour = rng.randrange(HOURS)
        bank = rng.choices(BANKS, weights=(46, 26, 18, 10))[0]
        if bank == 'Delta' and hour == 136:
            bank = 'Atlas'  # No Delta attempts recorded for one hour
        minute = rng.randrange(60)
        down = minute < outage(bank, hour)
        decline = .24 if bank == 'Birch' and 145 <= hour < 151 else .025
        x = rng.random()
        outcome = 'timeout' if down or x < .004 else 'declined' if x < decline+.004 else 'paid'
        ms = 5000 if outcome == 'timeout' else rng.randint(80, 650)
        if bank == 'Atlas' and 155 <= hour < 159:
            ms += 1600
        yield i, bank, hour, minute, outcome, rng.randint(100, 20000), ms


def outage(bank, hour):
    return {('Cedar', 130): 36, ('Atlas', 152): 12}.get((bank, hour), 0)


def build():
    with sqlite3.connect(':memory:') as db:
        db.executescript((ROOT/'schema.sql').read_text())
        db.executemany('INSERT INTO probes VALUES (?,?,?)',
                       ((b,h,outage(b,h)) for b in BANKS for h in range(HOURS)))
        db.executemany('INSERT INTO payments VALUES (?,?,?,?,?,?,?)', events())
        db.row_factory = sqlite3.Row
        rows = [dict(r) for r in db.execute((ROOT/'metrics.sql').read_text())]
    for r in rows:
        history = [v['attempts'] for v in rows if v['bank']==r['bank'] and
                   0 < r['hour_id']-v['hour_id'] <= 24]
        n = r['attempts']
        flags = []
        if len(history)==24 and n < statistics.median(history)*.25:
            flags.append('Traffic gap')
        if r['failed_minutes']:
            flags.append('Probe failure')
        if n >= 100:
            for key, threshold, label in [('timeouts',.03,'Timeouts'),('declines',.10,'Declines'),('slow',.15,'Latency')]:
                if r[key]/n > threshold:
                    flags.append(label)
        r['flags'] = ' / '.join(flags)
    assert len(rows)==672 and sum(r['attempts'] for r in rows)==N
    assert all(r['paid']+r['timeouts']+r['declines']==r['attempts'] for r in rows)
    with (ROOT/'hourly.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    page = (ROOT/'template.html').read_text(encoding='utf8')
    (ROOT/'index.html').write_text(page.replace('__ROWS__',json.dumps(rows)),encoding='utf8')


if __name__ == '__main__':
    build()
