import csv
from generate import ROOT, BANKS, HOURS, outage, events

for name, rows in [('probes', ((b,h,outage(b,h)) for b in BANKS for h in range(HOURS))),
                   ('payments',events())]:
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        csv.writer(f).writerows(rows)
