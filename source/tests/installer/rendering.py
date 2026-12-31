"""Verify per-account Classic and Smooth behavior in an isolated portable profile."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    config = home/'config'
    env = dict(HOME=str(home), XDG_CONFIG_HOME=str(config), PATH=os.environ['PATH'])
    rule = config/'fontconfig/conf.d/99-platinum-rendering.conf'
    def run(*args):
        subprocess.run([sys.executable,'-B','install.py',*args],cwd=root,env=env,check=True)
    def set_mode(mode):
        code = "import appearance as a; a.set_rendering(%r); assert a.rendering()==%r" % (mode,mode)
        subprocess.run([sys.executable,'-B','-c',code],cwd=home/'.local/share/platinum',env=env,check=True)
    run('install','--components','theme')
    assert not rule.exists()
    run('activate')
    assert rule.read_bytes() == (root/'payload/platinum/classic.conf').read_bytes()
    set_mode('Smooth')
    assert not rule.exists()
    set_mode('Classic')
    run('restore')
    assert not rule.exists()
    run('activate')
    rule.write_text('<fontconfig/>')
    run('restore')
    assert rule.read_text()=='<fontconfig/>'
    run('activate')
    assert rule.read_text()=='<fontconfig/>'
    run('restore')
    run('uninstall')
    assert rule.read_text()=='<fontconfig/>'
    print('PASS portable Classic default, Smooth opt-out, restore, custom rule and edited rule protection')
