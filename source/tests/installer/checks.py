"""Check diagnostics when neither desktop packages nor a display are available."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as home:
    result = subprocess.run(
        [sys.executable, '-S', 'setup.py', '--check'],
        cwd=Path(__file__).resolve().parents[2],
        env={'PATH': '', 'HOME': home, 'XDG_SESSION_TYPE': 'wayland'},
        text=True, capture_output=True)
    assert result.returncode == 1, result
    for expected in ('Missing   Xfce', 'Missing   Setup window', 'Barlow', 'Fira Sans', 'wayland'):
        assert expected in result.stdout, result.stdout
    assert not list(Path(home).iterdir())
    print('PASS missing desktop and GTK, bundled fonts, Wayland notice, no writes')
