"""Use the G03 fixture with the default per-user installation in each fresh home."""
import argparse
from hashlib import sha256
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[2]
CLEAN = REPO / "tests/xfce"
INSTALL = r'''
sp.run(["python", "/repo/install.py", "install"], check=True)
sp.run(["python", "/repo/install.py", "activate", "--monitor", "screen"], check=True)
# Record the actual runtime inputs. Exclude installer receipts that Xfce never reads.
from hashlib import sha256
installed = sha256()
for directory in [Path(".local/share"), Path(".config/xfce4")]:
    for file in sorted(directory.rglob("*")):
        if file.is_file():
            installed.update(str(file).encode() + b"\0" + sha256(file.read_bytes()).digest())
Path("/out/profile.txt").write_text(installed.hexdigest() + "\n")
'''


def prepare(src, dest, before, extra):
    """Add one hook to a temporary copy. Fail closed if the G03 fixture changes."""
    source = src.read_text()
    if source.count(before) != 1:
        raise RuntimeError(f"Check G03 integration point in {src}")
    dest.write_text(source.replace(before, extra + before))
    shutil.copymode(src, dest)


def fingerprint():
    files = [REPO / "install.py", REPO / "assets.json", REPO / "tools/check-assets.py",
             CLEAN / "pkgs.lock",
             CLEAN / "collect.py", CLEAN / "login", CLEAN / "measure",
             Path(__file__).resolve()]
    files.extend(sorted(f for f in (REPO / "payload").rglob("*") if f.is_file()))
    hashes = [f"{sha256(f.read_bytes()).hexdigest()}  {f.relative_to(REPO)}" for f in files]
    return sha256("\n".join(hashes).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="prepared G03 test root")
    parser.add_argument("output", type=Path, help="new directory for raw evidence")
    args = parser.parse_args()
    start = fingerprint()
    args.output.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="g15-") as scratch:
        fixture = Path(scratch)
        prepare(CLEAN / "login", fixture / "login", '--ro-bind "$PWD" /harness',
                f"--ro-bind {shlex.quote(str(REPO))} /repo ")
        prepare(CLEAN / "collect.py", fixture / "collect.py", 'server = sp.Popen(["Xvfb"', INSTALL)
        shutil.copy(CLEAN / "measure", fixture / "measure")
        subprocess.run([fixture / "measure", args.root.resolve(), args.output.resolve()], check=True)
    profiles = {(args.output / f"run{i}/profile.txt").read_text() for i in range(1, 4)}
    if len(profiles) != 1:
        raise RuntimeError("The installed profiles differ between runs")
    if fingerprint() != start:
        print("Source changed. Verify the current installed profile against run1/profile.txt.")
    (args.output / "fingerprint.txt").write_text(start + "\n")
    with (args.output / "summary.csv").open("w") as output:
        subprocess.run(["python", CLEAN / "summary.py", args.output], stdout=output, check=True)


if __name__ == "__main__":
    main()
