"""Collect one extra login, optionally with cursors, GTK 4, Qt and optional welcome."""
import argparse
import sys
sys.dont_write_bytecode = True
import measure as fixture
import shutil
from pathlib import Path
import shlex
import subprocess
import tempfile


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
parser.add_argument("target", type=Path)
parser.add_argument("--extensions", action="store_true")
parser.add_argument("--runs", type=int, choices=(1,3), default=1)
parser.add_argument("--welcome", action="store_true")
args = parser.parse_args()
root, target = args.root.resolve(), args.target.resolve()
install = fixture.INSTALL
if args.extensions:
    if install.count('"install"]') != 1:
        raise RuntimeError("Check installer command in G15 fixture")
    install = install.replace('"install"]', '"install", "--components", "theme", "icons", "desktop", "panel", "strip", "gtk4", "qt", "cursors"]')
if args.welcome:
    if install.count('"activate",') != 1:
        raise RuntimeError("Check activation command in G15 fixture")
    install = install.replace('"activate",', '"activate", "--session", "/repo/session",')
target.mkdir()
with tempfile.TemporaryDirectory(prefix="g15-replacement-") as temp:
    stage = Path(temp)
    fixture.prepare(fixture.CLEAN / "login", stage / "login", '--ro-bind "$PWD" /harness',
                    f"--ro-bind {shlex.quote(str(fixture.REPO))} /repo ")
    fixture.prepare(fixture.CLEAN / "collect.py", stage / "collect.py",
                    'server = sp.Popen(["Xvfb"', install)
    loop = stage / "measure"
    shutil.copy(fixture.CLEAN / "measure", loop)
    if loop.read_text().count("for i in 1 2 3; do") != 1:
        raise RuntimeError("Check G03 loop structure")
    if args.runs == 1:
        loop.write_text(loop.read_text().replace("for i in 1 2 3; do", "for i in 1; do"))
    subprocess.run([loop, root, target], check=True)
