"""Run only through login, inside its private PID namespace."""
import json
import os
import subprocess as sp
import time
from pathlib import Path

if os.getuid() != 1001 or os.getpid() != 2 or Path("/proc/1/comm").read_text().strip() != "bwrap":
    raise SystemExit("Run inside the test namespace")

os.chmod("/run/test", 0o700)
for name in ["/tmp/.X11-unix", "/tmp/.ICE-unix", "/home/test/Desktop"]:
    os.mkdir(name)
config = Path(".config/xfce4/xfconf/xfce-perchannel-xml")
config.mkdir(parents=True)
(config / "xfce4-session.xml").write_text("""<channel name="xfce4-session" version="1.0">
<property name="startup" type="empty">
  <property name="gpg-agent" type="empty"><property name="enabled" type="bool" value="false"/></property>
  <property name="ssh-agent" type="empty"><property name="enabled" type="bool" value="false"/></property>
</property></channel>""")
(config / "xfwm4.xml").write_text("""<channel name="xfwm4" version="1.0">
<property name="general" type="empty">
  <property name="use_compositing" type="bool" value="false"/>
</property></channel>""")

server = sp.Popen(["Xvfb", ":79", "-screen", "0", "1280x800x24",
                   "-extension", "GLX", "-extension", "Composite",
                   "-dpi", "96", "-nolisten", "tcp"])
time.sleep(1)
session = sp.Popen(["dbus-run-session", "--", "xfce4-session"])
required = {"xfce4-session", "xfwm4", "xfsettingsd", "xfce4-panel", "Thunar", "xfdesktop"}


def processes():
    for path in Path("/proc").glob("[0-9]*"):
        if int(path.name) in {1, os.getpid(), server.pid}:
            continue
        try:
            if path.stat().st_uid != os.getuid():
                continue
            fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
            if fields[0] == "Z":
                continue
            name = (path / "comm").read_text().strip()
            pss = (path / "smaps_rollup").read_text().split("\nPss:")[1].split()[0]
            yield dict(pid=int(path.name), name=name, start=int(fields[19]),
                       ticks=int(fields[11]) + int(fields[12]), pss_kib=int(pss))
        except (FileNotFoundError, ProcessLookupError):
            continue


for i in range(30):
    time.sleep(1)
    if required <= {p["name"] for p in processes()}:
        break
else:
    raise RuntimeError("Session failed to start")
ready = time.monotonic()
hz = os.sysconf("SC_CLK_TCK")
with open("/out/raw.jsonl", "w", buffering=1) as log:
    for i in range(61):
        time.sleep(max(0, ready + 60 + i - time.monotonic()))
        procs = list(processes())
        if session.poll() is not None or not required <= {p["name"] for p in procs}:
            raise RuntimeError("Lost Xfce process")
        print(json.dumps(dict(seconds=time.monotonic()-ready, hz=hz, processes=procs)), file=log)
sp.run(["xwd", "-root", "-silent", "-out", "/out/desktop.xwd"], check=True)
