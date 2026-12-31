"""Run with tests/xfce/preview. Each toolkit gets a fresh process."""
from input_x11 import shot, key, wait
from pathlib import Path
import os
import subprocess as sp
import sys

home=Path.home()
folder=home/'Documents'
folder.mkdir(exist_ok=True)
(folder/'Notes.txt').write_text('Fixture')
out=Path('/out')
launcher=home/'.local/share/platinum/qt/launch.py'
env=dict(os.environ,QT_QPA_PLATFORM='xcb',QT_SCALE_FACTOR=os.environ['GDK_SCALE'],
         QT_AUTO_SCREEN_SCALE_FACTOR='0',GSK_RENDERER='cairo',GTK_A11Y='none')
log=(out/'results.txt').open('w')
def check(name, command, mode, **settings):
    child=sp.Popen([*command,mode],env=env|settings,stdout=sp.PIPE,stderr=sp.PIPE,text=True)
    try:
        wait(1.2)
        if child.poll() is None:
            if name.startswith('qt'):
                maps=Path(f'/proc/{child.pid}/maps').read_text()
                assert ('libkvantum.so' in maps)==name.endswith('-kv'),name
            if mode=='open':
                shot(name)
            key('Return' if mode=='open' else 'Escape')
        stdout,stderr=child.communicate(timeout=6)
        print(name,mode,stdout,stderr,flush=True)
        assert child.returncode==0,(name,mode)
        if name.endswith('-kv'):
            assert 'kvantum' in stdout.lower()
        if name.startswith('qt'):
            expected=0 if name.endswith(('-after','-stock')) else 1
            assert f'sheet={expected}' in stdout
        if name.endswith('-missing'):
            assert 'kvantum' not in stdout.lower()
        print(('PASS '+name+' '+mode+' '+stdout.strip().replace('\n',' ')).strip(),file=log,flush=True)
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()

for version in ('5','6'):
    exe='/tmp/qt'+version
    flags=sp.check_output(['pkg-config','--cflags','--libs','Qt'+version+'Widgets'],text=True)
    sp.run(['g++','-std=c++17','-fPIC','tests/integration/chooser.cpp','-o',exe,*flags.split()],check=True)
    name='qt'+version
    check(name+'-stock',[exe],'open')
    for mode in ('open','cancel'):
        check(name,[sys.executable,launcher,exe],mode)
    path=Path('/opt/kvantum')/('qt' if version=='5' else 'qt6')/'plugins'
    if path.exists():
        check(name+'-kv',[sys.executable,launcher,'--kvantum',exe],'open',QT_PLUGIN_PATH=str(path))
    check(name+'-missing',[sys.executable,launcher,'--kvantum',exe],'cancel')
    check(name+'-after',[exe],'cancel')
for version in ('3','4'):
    for mode in ('open','cancel'):
        check('gtk'+version,[sys.executable,'tests/integration/gtk.py',version],mode,
              GTK_THEME='Platinum' if version=='3' else 'Platinum4')
