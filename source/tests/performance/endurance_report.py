"""Validate a complete eight-hour series, including desktop process identity."""
import json
from pathlib import Path
from statistics import median
import sys

root = Path(__file__).resolve().parents[2]
version = (root/'VERSION').read_text().strip()
out = Path(sys.argv[1])
rows = [json.loads(line) for line in (out/'samples.jsonl').read_text().splitlines()]
required = {'xfce4-session','xfwm4','xfsettingsd','xfce4-panel','Thunar','xfdesktop'}
if len(rows)!=97 or not (out/'session.log').is_file():
    raise SystemExit('Incomplete eight-hour run')
identities = set()
memory = []
counts = []
for i,row in enumerate(rows):
    if (row['cycles']!=i or row['version']!=version
            or not 300*i<=row['seconds']<300*i+10):
        raise ValueError(f'Wrong version or sample time at {i}')
    procs=row['processes']
    names={v[0] for v in procs.values()}
    if not required<=names or any(n.lower().startswith(('python','platinum')) for n in names):
        raise ValueError(f'Missing desktop or resident helper at {i}')
    identities.add(frozenset((pid,n,start) for pid,(n,start,_) in procs.items() if n in required))
    total=sum(v[2] for v in procs.values())
    if total!=row['pss_kib']:
        raise ValueError(f'PSS mismatch at {i}')
    memory.append(total/1024)
    counts.append(len(procs))
if len(identities)!=1:
    raise ValueError('Desktop restart')
print('PASS',version,'96 cycles, 97 samples, no core process restart or sampled Platinum helper')
print('Process count range',min(counts),max(counts))
print('PSS MiB range',round(min(memory),3),round(max(memory),3))
for hour in range(8):
    start=1+12*hour
    print(f'Hour {hour+1} median PSS {median(memory[start:start+12]):.3f} MiB')
print('Review session.log and launcher output for incidental failures.')
