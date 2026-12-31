"""Exercise actual legacy receipts and upgrade rollback in temporary XDG trees."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from release_fixture import historical_release
import tempfile

root=Path(__file__).resolve().parents[2]
failure="""
from unittest.mock import patch
import os, runpy, sys
replace=os.replace
def fail(src,dst):
    if str(dst).endswith('/installed.json'):
        raise OSError('receipt write failed')
    replace(src,dst)
sys.argv[0]='install.py'
with patch('os.replace',fail):
    runpy.run_path('install.py',run_name='__main__')
"""

with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)/'Account & Data'
    home.mkdir()
    with historical_release('0.7.0') as tar:
        tar.extractall(tmp,filter='data')
    old=Path(tmp)/'Platinum-0.7.0'
    state=home/'.local/state/platinum-theme'
    data=home/'.local/share'
    env=dict(HOME=str(home),PATH=os.environ['PATH'])

    def run(*args,source=root,error=None,fail=False):
        cmd=['-c',failure] if fail else ['install.py']
        result=subprocess.run([sys.executable,*cmd,*args],cwd=source,env=env,text=True,capture_output=True)
        if error:
            assert result.returncode and error in result.stderr,result
        else:
            assert result.returncode==0,result
        return result.stdout

    def snapshot():
        return {str(f.relative_to(home)):(f.stat().st_mode,hashlib.sha256(f.read_bytes()).digest())
                for f in home.rglob('*') if f.is_file()}

    assert 'Not installed' in run('status') and not list(home.iterdir())
    run('install',source=old)
    run('activate',source=old)
    active=snapshot()
    run('upgrade',error='Restore')
    assert active==snapshot()
    run('restore')
    saved=state/'appearance-profiles.json'
    saved.write_text('{"Ocean":["Lagoon","Graph"]}')
    before=snapshot()
    preview = run('upgrade','--preview')
    assert '0.7.0' in run('status') and 'files to add' in preview and 'Geneva10px/geneva-10px.ttf' in preview
    assert snapshot()==before
    oldfile=data/'platinum/appearance.py'
    original=oldfile.read_bytes()
    oldfile.write_text('edited')
    run('upgrade',error='modified file')
    assert oldfile.read_text()=='edited'
    oldfile.write_bytes(original)
    newfile=data/'backgrounds/Platinum/Quantum Foam.jpg'
    newfile.write_text('mine')
    run('upgrade',error='Conflict')
    assert newfile.read_text()=='mine'
    newfile.unlink()
    run('upgrade',fail=True,error='receipt write failed')
    assert snapshot()==before
    run('upgrade')
    assert 'Installed: '+(root/'VERSION').read_text().strip() in run('status')
    assert 'Already current' in run('upgrade')
    assert json.loads(saved.read_text())['Ocean']==['Lagoon','Graph']
    print('PASS active guard, read-only status and preview, edits, conflict, final-write rollback and idempotence')
    entry=home/'.config/autostart/platinum-wallpaper.desktop'
    channel=home/'.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml'
    run('activate','--keep-wallpaper')
    assert 'last-image' not in channel.read_text() and not entry.exists()
    run('restore')
    entry.parent.mkdir(exist_ok=True,parents=True)
    entry.write_text('prior')
    run('activate',error='Existing wallpaper')
    assert entry.read_text()=='prior'
    entry.unlink()
    for picture in ('Mac OS Background','Quantum Foam','Cheetah Puma'):
        run('activate','--monitor','screen','--wallpaper',picture)
        assert picture+'.jpg' in channel.read_text() and not entry.exists()
        run('restore')
    run('uninstall')
    assert saved.exists()
    print('PASS wallpaper opt-out, autostart conflict, three explicit choices and saved profiles')
    for parts in [('icons',),('desktop',),('theme',),('qt','gtk4','cursors')]:
        run('install','--components',*parts,source=old)
        run('upgrade')
        assert set(json.loads((state/'installed.json').read_text())['parts'])==set(parts)
        run('uninstall')
    print('PASS component selection retained for four partial installations')
