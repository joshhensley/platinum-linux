"""Induce process death between writes and verify user edits survive."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as temp:
    home = Path(temp)
    env = dict(HOME=temp, PATH=os.environ['PATH'], XDG_DATA_HOME='relative',
               XDG_CONFIG_HOME='relative', XDG_STATE_HOME='relative')

    def run(*args, code=0):
        result = subprocess.run([sys.executable, *args], cwd=root, env=env,
                                capture_output=True, text=True)
        assert result.returncode == code, result
        return result.stdout + result.stderr

    def cli(*args, **kwargs):
        return run('install.py', *args, **kwargs)

    run('-c', """
import os, sys, install
write = install.write
def interrupt(path, *args):
    write(path, *args)
    if path == install.TRACK:
        os._exit(44)
install.write = interrupt
sys.argv = ['install.py', 'install', '--components', 'theme']
install.main()
""", code=44)
    state = home/'.local/state/platinum-theme'
    journal = state/'transaction.json'
    assert journal.stat().st_mode & 0o777 == 0o600
    assert 'recover first' in cli('status', code=1)
    target = home/'.local/share/platinum/version'
    original = target.read_bytes()
    target.write_text('user edit')
    assert 'preserving' in cli('recover', code=1)
    assert journal.exists() and target.read_text() == 'user edit'
    target.write_bytes(original)
    cli('recover')
    assert not journal.exists() and not target.exists()
    assert 'Not installed' in cli('status')
    cli('install','--components','theme')
    target.unlink()
    other = home/'.local/share/platinum/appearance.py'
    other.write_text('user edit')
    assert 'Repaired missing files: 1' in cli('repair')
    assert target.read_bytes() == original and other.read_text() == 'user edit'
    cli('uninstall')
    assert other.read_text() == 'user edit'
    print('PASS XDG fallback, interrupted install, recovery conflict, repair and edit preservation')
