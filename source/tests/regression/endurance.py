"""Eight hours of file operations and profile changes in the disposable preview."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import time

if (Path.home()!=Path('/home/test') or Path('/proc/1/comm').read_text().strip()!='bwrap'
        or os.getenv('DISPLAY')!=':79' or not __debug__):
    raise SystemExit('Use tests/xfce/preview with assertions enabled')

required = {'xfce4-session','xfwm4','xfsettingsd','xfce4-panel','Thunar','xfdesktop'}
folder = Path.home()/'Café'
folder.mkdir()
backup = Path.home()/'.local/state/platinum-theme/profile.json'
original = backup.read_bytes()
version = (Path('/repo/VERSION')).read_text().strip()
assert (Path.home()/'.local/share/platinum/version').read_text().strip()==version
subprocess.run(['thunar',str(folder)],check=True,timeout=10)
time.sleep(3)
profiles = ['Classic Platinum','Highland','Lagoon Grid','Evening']
change = """
from pathlib import Path
import sys
from input_x11 import wait
sys.path.insert(0,str(Path.home()/'.local/share/platinum'))
import appearance as app
panel = app.Appearance()
panel.show_all()
wait(.3)
name=sys.argv[1]
panel.list_profiles(name)
panel.save()
wait(.6)
accent,pattern=app.PRESETS[name]
assert app.current(app.THEME)==app.theme(accent),panel.status.get_text()
assert app.current(panel.wall)==str(app.tile(pattern)),panel.status.get_text()
panel.destroy()
wait(.2)
"""


def sample():
    values = {}
    for proc in Path('/proc').glob('[0-9]*'):
        if int(proc.name) in (1,os.getpid()):
            continue
        try:
            name=(proc/'comm').read_text().strip()
            fields=(proc/'stat').read_text().rsplit(')',1)[1].split()
            if fields[0]=='Z' or name=='Xvfb':
                continue
            pss=int((proc/'smaps_rollup').read_text().split('Pss:')[1].split()[0])
            values[proc.name] = [name,int(fields[19]),pss]
        except (FileNotFoundError,ProcessLookupError):
            continue
    names={v[0] for v in values.values()}
    assert required<=names, required-names
    assert not any(n.lower().startswith(('python','platinum')) for n in names),names
    return values


def core(values):
    return {(pid,name,start) for pid,(name,start,_) in values.items() if name in required}


def exercise(index):
    content=(f'Platinum {index} · Résumé\n'*2048).encode()
    src=folder/'Résumé.txt'
    dst=folder/'München.txt'
    renamed=folder/'São Paulo.txt'
    src.write_bytes(content)
    shutil.copy2(src,dst)
    dst.rename(renamed)
    assert renamed.read_bytes()==content
    renamed.unlink()
    src.unlink()
    assert backup.read_bytes()==original


short = Path('/out/trial').exists()
interval,cycles=(12,2) if short else (300,96)
started=time.monotonic()
baseline=core(sample())
with Path('/out/samples.jsonl').open('x') as log:
    for i in range(cycles+1):
        time.sleep(max(0,started+i*interval-time.monotonic()))
        elapsed=time.monotonic()-started
        assert elapsed-i*interval < 10, 'Delayed session, check host suspension'
        state=sample()
        row=dict(seconds=round(elapsed,3),version=version,cycles=i,
                 pss_kib=sum(v[2] for v in state.values()),processes=state)
        print(json.dumps(row,sort_keys=True),file=log,flush=True)
        assert core(state)==baseline,'Desktop process restarted'
        assert backup.read_bytes()==original
        if i==cycles:
            break
        exercise(i)
        subprocess.run([sys.executable,'-c',change,profiles[i%len(profiles)]],
                       check=True,timeout=20)
        if i%12==0:
            print('Completed cycle',i+1,flush=True)
assert time.monotonic()-started >= interval*cycles
shutil.copyfile('/tmp/session.log','/out/session.log')
print('PASS',cycles,'cycles over',interval*cycles,'seconds',version,flush=True)
