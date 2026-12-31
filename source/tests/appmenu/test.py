"""Probe a disposable Platinum session, disconnect its panel and inspect the result."""
from input_x11 import wait, key, shot, click
import subprocess as sp
from pathlib import Path

record = Path("/out/probe.txt")


def log(*items):
    with record.open("a") as f:
        print(*items, file=f)


def command(*cmd):
    return sp.check_output(cmd,text=True).strip()


def costs(label):
    rows = {}
    for f in Path('/proc').glob('[0-9]*/comm'):
        try:
            proc = f.read_text().strip()
            if proc in ('xfce4-panel','wrapper-2.0','appmenu-registr'):
                if proc == 'wrapper-2.0':
                    proc = (f.parent/"cmdline").read_bytes().split(b'\0')[1].split(b'/')[-1].decode()
                rows[proc] = int((f.parent/'smaps_rollup').read_text().split('Pss:')[1].split()[0])
        except (FileNotFoundError,ProcessLookupError):
            pass
    log(label, "KiB", rows, "total", sum(rows.values()))
    return rows


def focus():
    wid = command("xprop","-root","_NET_ACTIVE_WINDOW").split("# ")[1].split(",")[0]
    return wid,command("xprop","-id",wid,"_NET_WM_NAME","WM_CLASS").replace("\n"," ")


def capture(label):
    wait(.7)
    shot(label)
    log(label,*focus())


def action(x, label):
    click(x,10)
    shot(label+"_drop")
    key("Down")
    key("Return")
    capture(label+"_action")


record.write_text(command("chromium","--version")+"\n")
before = costs("before")
assert 'libappmenu-xfce.so' not in before
command("xfce4-panel","--quit")
wait(.5)
# Replace the expanding spacer with AppMenu, which requests expansion itself.
command("xfconf-query","-c","xfce4-panel","-p","/plugins/plugin-6","-n","-t","string","-s","appmenu")
command("xfconf-query","-c","xfce4-panel","-p","/panels/panel-1/plugin-ids",
        *[arg for i in "16345" for arg in ("-t","int","-s",i)])
panel = sp.Popen(["xfce4-panel"])
wait(1)
command("xfce4-appmenu-plugin-enable")
wait(3)
after = costs("after")
assert "libappmenu-xfce.so" in after and "appmenu-registr" in after
log("panel group delta KiB",sum(after.values())-sum(before.values()))
gtk = sp.Popen(["python","tests/appmenu/gtk.py","menu"])
wait(.8)
action(84,"gtk")
header = sp.Popen(["python","tests/appmenu/gtk.py","header"])
wait(.8)
click(490,314)
shot("header_drop")
key("Down")
key("Return")
capture("header_action")
qt = sp.Popen(["qt-probe"])
wait(1.5)
action(104,"qt")
browser = sp.Popen(["chromium","--user-data-dir=/tmp/chrome","--no-first-run","--disable-gpu",
                    "--disable-background-networking","--no-default-browser-check","about:blank"])
wait(4)
# Dismiss first-run keyring creation prompts without creating a keyring.
for _ in range(6):
    if "Chromium" in focus()[1]:
        break
    key("Escape")
    wait(.5)
capture("browser")
assert "Chromium" in focus()[1]
key("Alt_L","f")
shot("browser_local")
key("Escape")
key("Alt_L","F4")
wait(1)
capture("switch")
command("xfce4-panel","--quit")
wait(2)
capture("lost_qt")
qt.terminate()
wait(.6)
header.terminate()
wait(.6)
capture("lost_gtk")
