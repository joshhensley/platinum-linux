"""Sample after the same delay in a top-only or combined preview."""
from pathlib import Path
import json
import os
import statistics
import time

def sample(tag):
    if os.environ.get('DISPLAY') != ':79' or Path('/proc/1/comm').read_text().strip() != 'bwrap':
        raise RuntimeError('Use tests/xfce/preview')
    rows = []
    time.sleep(3)
    for _ in range(7):
        entries = []
        for path in Path('/proc').glob('[0-9]*'):
            if int(path.name) in (1,os.getpid()):
                continue
            try:
                name = (path/'comm').read_text().strip()
                if name=='Xvfb' or (path/'status').stat().st_uid != os.getuid():
                    continue
                pss = int((path/'smaps_rollup').read_text().split('\nPss:')[1].split()[0])
                entries.append((name,pss))
            except (FileNotFoundError, ProcessLookupError):
                continue
        panel = [v for n,v in entries if n=='xfce4-panel']
        assert len(panel)==1, entries
        rows.append(dict(panel_kib=panel[0],session_kib=sum(v for _,v in entries),
                         processes=entries))
        time.sleep(.25)
    Path('/out/'+tag+'.json').write_text(json.dumps(rows,indent=1)+'\n')
    print(tag, {k:statistics.median(r[k] for r in rows) for k in ['panel_kib','session_kib']})

if __name__=='__main__':
    sample('top-only')
