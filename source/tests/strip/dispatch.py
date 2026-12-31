"""Isolate optional desktop tools behind harmless stand-ins."""
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

script = Path(__file__).resolve().parents[2] / "payload/platinum/strip-control.sh"
with TemporaryDirectory() as directory:
    def add(tool):
        binary = Path(directory) / tool
        binary.write_text('#!/bin/sh\necho "${0##*/}" "$@"\n')
        binary.chmod(0o700)

    def action(role):
        return check_output(['/bin/sh', script, role], env={'PATH': directory}, text=True).strip()

    add("notify-send")
    for role in ["volume", "network"]:
        assert action(role).startswith("notify-send Control Strip No ")
    add("pwvucontrol")
    assert action("volume") == "pwvucontrol"
    add("pavucontrol")
    assert action("volume") == "pavucontrol"
    add("nm-connection-editor")
    assert action("network") == "nm-connection-editor"
    print('PASS: no-terminal feedback and native editor routing')
