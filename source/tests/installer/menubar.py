"""Portable startup ownership and restore, in a temporary account."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    env = dict(HOME=tmp,PATH=os.environ['PATH'],XDG_CONFIG_HOME=str(home/'config'))
    def run(*args):
        subprocess.run([sys.executable,'-B','install.py',*args],cwd=root,env=env,check=True)
    run('install','--components','theme','panel','icons')
    entry = home/'config/autostart/platinum-menubar.desktop'
    run('activate')
    assert not entry.exists()
    entry.parent.mkdir(parents=True,exist_ok=True)
    entry.write_bytes((root/'payload/platinum/menubar.desktop').read_bytes())
    run('restore')
    assert not entry.exists()
    run('activate')
    entry.write_bytes(b'custom')
    run('restore')
    assert entry.read_bytes()==b'custom'
    run('uninstall')
    print('PASS portable opt-in startup cleanup and preservation of custom entries')
