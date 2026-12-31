#!/usr/bin/env python3
"""Build or verify the local Platinum release candidate, without publishing it."""
import argparse
import gzip
from hashlib import sha256
from io import BytesIO
import json
import re
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text().strip()
if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:[.](?:0|[1-9][0-9]*)){2}(?:-(?:alpha|beta|rc)[.][1-9][0-9]*)?", VERSION):
    raise ValueError("Use MAJOR.MINOR.PATCH with optional -alpha.N, -beta.N or -rc.N")
NAME = "Platinum-" + VERSION
ARCHIVE = NAME + ".tar.gz"
SESSION = "Platinum-Session-" + VERSION
EXTRAS = {
    "VERSION": "VERSION",
    "migrations.json": "migrations.json",
    "install.py": "install.py",
    "Platinum Setup": "Platinum Setup",
    "extras/startup/README.md": "extras/startup/README.md",
    "extras/startup/setup.py": "extras/startup/setup.py",
    "extras/startup/login.png": "extras/startup/login.png",
    "extras/startup/platinum.plymouth": "extras/startup/platinum.plymouth",
    "extras/startup/watermark.png": "extras/startup/watermark.png",
    "setup.py": "setup.py",
    "screenshots/picture.png": "docs/evidence/v1.0.0-rc.12/picture.png",
    "screenshots/qt.png": "docs/evidence/v070/apps1/qt6.png",
    "screenshots/upgrade.png": "docs/evidence/v1.0.0-rc.14/setup-upgrade.png",
    "screenshots/default.png": "docs/evidence/v080/normal/desktop.png",
    "screenshots/foam.png": "docs/evidence/v080/normal/wallpaper1.png",
    "screenshots/puma.png": "docs/evidence/v080/normal/wallpaper2.png",
    "screenshots/setup.png": "docs/evidence/v1.0.0-rc.14/setup-install.png",
    "screenshots/recovery.png": "docs/evidence/v1.0.0-rc.14/setup-recovery.png",
    "screenshots/profiles.png": "docs/evidence/typography/profiles-transfer.png",
    "assets.json": "assets.json",
    "session.json": "session.json",
    "screenshots/panels.png": "docs/evidence/v060/normal/panels.png",
    "screenshots/about.png": "docs/evidence/v060/normal/about.png",
    "screenshots/switch.png": "docs/evidence/v060/normal/switch.png",
    "screenshots/controls.png": "docs/evidence/v060/normal/controls.png",
    "screenshots/welcome.png": "docs/evidence/v040/welcome.png",
    "tools/check-assets.py": "tools/check-assets.py",
    "README.md": "PORTABLE.md",
    "VERIFY.md": "VERIFY.md",
    "RELEASE_NOTES.md": "RELEASE_NOTES.md",
    "NOTICES.md": "NOTICES.md",
    "screenshots/appearance.png": "docs/evidence/v1.0.0-rc.12/appearance.png",
    "screenshots/cursors.png": "docs/evidence/v070/cursors.png",
    "screenshots/gtk4.png": "docs/evidence/v070/gtk4/gtk-on.png",
    "screenshots/platinum.svg": "docs/art/platinum.svg",
    "screenshots/font-preview.png": "docs/evidence/typography/font-preview.png",
    "screenshots/desktop.png": "docs/evidence/v1.0.0-rc.12/desktop-portable.png",
    "screenshots/widgets.png": "docs/evidence/g06/normal.png",
    "screenshots/scenes.png": "docs/evidence/v080/display/scenes.png",
    "screenshots/icons.png": "docs/evidence/rc14/icons.png",
    "screenshots/menu-symbols.png": "docs/evidence/v1.0.0-rc.14/chooser-2x.png",
}


def contents():
    """Check the full distribution payload, then collect only approved inputs."""
    subprocess.run([sys.executable, ROOT / "tools/check-assets.py", ROOT / "payload"], check=True)
    if (ROOT / 'payload/platinum/version').read_text().strip() != VERSION:
        raise ValueError("Match About This Computer to VERSION")
    notes = (ROOT / "RELEASE_NOTES.md").read_text()
    if not notes.startswith(f"# Platinum for Xfce · {VERSION}\n"):
        raise ValueError("Release notes must match VERSION")
    for heading in ("Changes", "Upgrading", "Known limitations", "Verification"):
        section = notes.partition(f"\n## {heading}\n")[2].split("\n## ")[0].strip()
        if not section or section in ("TODO", "TBD"):
            raise ValueError(f"Missing release notes for {heading}")
    edition = f"Release notes · {VERSION}"
    if edition not in (ROOT / "README.md").read_text():
        raise ValueError("Update the development README release link")
    portable = (ROOT / EXTRAS["README.md"]).read_text()
    if ARCHIVE + ".sha256" not in portable or edition not in portable:
        raise ValueError("Update the portable guide's release link and commands")
    sources = EXTRAS.copy()
    # The historical library travels alongside the theme, outside its install tree.
    library = ROOT / 'fonts'
    hashes = {}
    for line in (library / 'SHA256SUMS').read_text().splitlines():
        digest, relative = line.split('  ', 1)
        path = Path(relative)
        if (not re.fullmatch('[a-f0-9]{64}', digest) or relative in hashes or
                path.is_absolute() or '..' in path.parts or path.as_posix() != relative):
            raise ValueError(f'Invalid font record: {relative}')
        hashes[relative] = digest
    records = {'SHA256SUMS', 'README.md', 'comparisons.tsv', 'specimen.png'}
    actual = {p.relative_to(library).as_posix() for p in library.rglob('*')
              if p.is_symlink() or not p.is_dir()}
    if actual != set(hashes) | records:
        raise ValueError('Font library differs from inventory')
    for relative in actual:
        sources['fonts/' + relative] = 'fonts/' + relative
    for item in json.loads((ROOT / "assets.json").read_text())["files"]:
        key = "payload/" + item["path"]
        sources[key] = key
    files = {}
    for key, path in sorted(sources.items()):
        src = ROOT / path
        if not src.is_file() or src.resolve() != src or src.stat().st_size == 0:
            raise ValueError(f"Expected nonempty regular file: {path}")
        data = src.read_bytes()
        if key.startswith('fonts/') and key[6:] in hashes and sha256(data).hexdigest() != hashes[key[6:]]:
            raise ValueError(f'Font checksum mismatch: {key}')
        if key in {"README.md", "RELEASE_NOTES.md"}:
            # Keep relative preview links valid in the checkout and in the tarball.
            for packed, original in EXTRAS.items():
                if packed.startswith("screenshots/"):
                    data = data.replace(f"({original})".encode(), f"({packed})".encode())
            if b"PERFORMANCE_RESULTS" in data:
                raise ValueError("Complete the performance report before packaging")
        files[f"{NAME}/{key}"] = data
    return files


def mode(path):
    return 0o755 if path == NAME + '/Platinum Setup' else 0o644


def build(archive, files):
    # Fixed order, paths, modes, owners, timestamps and gzip headers.
    with archive.open("wb") as stream:
        with gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0, compresslevel=9) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
                for path, data in files.items():
                    info = tarfile.TarInfo(path)
                    info.size = len(data)
                    info.mode = mode(path)
                    tar.addfile(info, BytesIO(data))


def checksum(archive):
    return f"{sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n"


def verify(archive, files):
    with tarfile.open(archive, "r:gz") as tar:
        if tar.getnames() != list(files):
            raise ValueError("Archive member list does not match the release inputs")
        for item in tar.getmembers():
            data = files[item.name]
            if (item.type != tarfile.REGTYPE or item.mode != mode(item.name) or
                    item.size != len(data) or tar.extractfile(item).read() != data):
                raise ValueError(f"Unexpected type, mode or contents: {item.name}")
    if f"{NAME}/assets.json" in files:
        for item in json.loads(files[f"{NAME}/assets.json"])["files"]:
            if sha256(files[f"{NAME}/payload/" + item["path"]]).hexdigest() != item["sha256"]:
                raise ValueError(f"Changed during packaging: {item['path']}")


def package(dist, filename, files, checking):
    archive = dist / filename
    digest = dist / (filename + ".sha256")
    with TemporaryDirectory(dir=dist) as tmp:
        candidate = Path(tmp) / filename
        build(candidate, files)
        verify(candidate, files)
        if checking:
            if candidate.read_bytes() != archive.read_bytes():
                raise ValueError("Archive differs from the local rebuild")
        else:
            sidecar = Path(tmp) / digest.name
            sidecar.write_text(checksum(candidate))
            candidate.replace(archive)
            sidecar.replace(digest)
    if digest.read_text() != checksum(archive):
        raise ValueError("Sidecar does not match the archive")
    print(f"Verified {len(files)} files in {filename}")
    print(digest.read_text(), end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="rebuild in temporary storage and compare")
    args = parser.parse_args()
    dist = ROOT / "dist"
    if dist.is_symlink():
        raise ValueError("The output directory must not be a link")
    if not args.verify and (ROOT/'.git').exists():
        tags = subprocess.check_output(['git','tag','--list','v'+VERSION],cwd=ROOT,text=True)
        if tags.strip():
            sys.exit('Tagged release is immutable. Use --verify or advance VERSION.')
    files = contents()
    subprocess.run([sys.executable, ROOT/"tools/check-assets.py", ROOT/"session",
                    "--manifest", ROOT/"session.json"], check=True)
    media = {}
    for item in json.loads(files[f"{NAME}/session.json"])["files"]:
        data = (ROOT/"session"/item["path"]).read_bytes()
        if sha256(data).hexdigest() != item["sha256"]:
            raise ValueError("Session media changed during packaging")
        media[f"{SESSION}/{item['path']}"] = data
    if not args.verify:
        dist.mkdir(exist_ok=True)
    package(dist, ARCHIVE, files, args.verify)
    package(dist, SESSION + ".tar.gz", media, args.verify)
    inventory = dist / (NAME+'.json')
    entries = []
    for filename, optional in ((ARCHIVE,False), (SESSION+'.tar.gz',True)):
        archive = dist/filename
        entries.append(dict(filename=filename, optional=optional, bytes=archive.stat().st_size,
                            sha256=sha256(archive.read_bytes()).hexdigest()))
    data = json.dumps(dict(version=VERSION,archives=entries),indent=2,sort_keys=True)+'\n'
    if not args.verify:
        with TemporaryDirectory(dir=dist) as tmp:
            candidate = Path(tmp)/inventory.name
            candidate.write_text(data)
            candidate.replace(inventory)
    if inventory.read_text()!=data:
        raise ValueError("Release inventory differs from the archives")
    print("Verified", inventory.name)


if __name__ == "__main__":
    main()
