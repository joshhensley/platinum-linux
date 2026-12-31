"""Run manifest checks against temporary files, without touching release data."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

checker = Path(__file__).with_name("check-assets.py")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    stage = root / "stage"
    stage.mkdir()
    manifest = root / "test.json"

    def expect(status, message):
        run = subprocess.run([sys.executable, checker, stage, "--manifest", manifest],
                             capture_output=True, text=True)
        output = (run.stdout + run.stderr).strip()
        if run.returncode != status or message not in output:
            raise AssertionError(output)
        print("PASS", output)

    doc = {"schema": 1, "files": []}
    manifest.write_text(json.dumps(doc))
    expect(0, "OK:")
    p = stage / "unknown.css"
    p.write_bytes(b"/* test */")
    expect(1, "unlisted file: unknown.css")
    item = dict(path=p.name, origin="generated test fixture", license="fixture",
                evidence="tools/test-assets.py", attribution="test", use="testing",
                category="code", decision="approved",
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    doc["files"].append(item)
    manifest.write_text(json.dumps(doc))
    expect(0, "OK:")
    p.write_text("changed")
    expect(1, "hash mismatch")
    p.unlink()
    expect(1, "missing file")
    p.symlink_to(manifest)
    expect(1, "symlink")
    item["decision"] = "pending"
    manifest.write_text(json.dumps(doc))
    expect(1, "unapproved file")
