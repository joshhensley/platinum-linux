#!/bin/bash
# Must be launched via tests/xfce/preview. Operates only on an extracted candidate.
set -euo pipefail
[[ $HOME == /home/test && $DISPLAY == :79 && $(cat /proc/1/comm) == bwrap ]]
exec > >(tee /out/smoke.txt) 2>&1
release=Platinum-$(cat /repo/VERSION)
export release
cd /repo/dist
sha256sum --check "$release.tar.gz.sha256"
bsdtar -xzf "$release.tar.gz" -C /tmp
media=Platinum-Session-$(cat /repo/VERSION)
sha256sum --check "$media.tar.gz.sha256"
bsdtar -xzf "$media.tar.gz" -C /tmp
cd "/tmp/$release"
export PYTHONDONTWRITEBYTECODE=1
python tools/check-assets.py payload
"./Platinum Setup" --check
test ! -e "$HOME/.local/share/themes/Platinum"
# Xvfb lacks hardware compositing. Keep G03's single display preference
# and require byte-for-byte restoration of this pre-existing file.
channels="$HOME/.config/xfce4/xfconf/xfce-perchannel-xml"
mkdir -p "$channels"
cat > /tmp/original.xml <<'XML'
<channel name="xfwm4" version="1.0">
  <property name="general" type="empty">
    <property name="use_compositing" type="bool" value="false"/>
  </property>
</channel>
XML
cp /tmp/original.xml "$channels/xfwm4.xml"
for channel in xfce4-desktop xsettings; do
    printf '<channel name="%s" version="1.0"><property name="prior" type="string" value="retain"/></channel>\n' "$channel" > "/tmp/$channel.xml"
    cp "/tmp/$channel.xml" "$channels/$channel.xml"
done
# Require a real 0.7.0 upgrade before exercising the full installation.
test -f /repo/dist/Platinum-0.7.0.tar.gz
{
    (cd /repo/dist && sha256sum --check Platinum-0.7.0.tar.gz.sha256)
    bsdtar -xzf /repo/dist/Platinum-0.7.0.tar.gz -C /tmp
    (cd /tmp/Platinum-0.7.0 && python install.py install && python install.py activate --monitor screen &&
        python install.py restore)
    python install.py upgrade --preview
    python install.py upgrade
    python install.py status
    python install.py uninstall
    echo "PASS previous 0.7.0 installation, restore, upgrade and removal"
}
python install.py preview
test ! -e "$HOME/.local/share/themes/Platinum"
python install.py install --components theme icons desktop panel strip cursors gtk4 qt
test -s "$HOME/.local/share/themes/Platinum4/gtk-4.0/gtk.css"
test -s "$HOME/.local/share/platinum/qt/Platinum.qss"
test ! -e "$HOME/.config/gtk-4.0/gtk.css"
python install.py activate --monitor screen --accent Lagoon --pattern Graph --session "/tmp/$media"

Xvfb :79 -screen 0 1280x800x24 -extension GLX -extension Composite -dpi 96 -nolisten tcp &
server=$!
sleep 1
PYTHONPATH=/repo/tests/xfce dbus-run-session -- bash -eu -c '
    cd "$HOME"
    xfce4-session > /tmp/xfce.log 2>&1 &
    session=$!
    python -u /repo/tests/release/welcome.py || { tail /tmp/xfce.log; exit 1; }
    sleep 1
    kill -0 "$session"
    python -u /repo/tests/release/live.py
    xfce4-session-logout --logout --fast
    wait "$session"
'
kill "$server"
wait "$server" || true
# dbus-run-session closes the temporary bus. Wait for the user configuration daemon.
python - <<'PY'
import time
from pathlib import Path
for _ in range(100):
    active = []
    for p in Path("/proc").glob("[0-9]*/comm"):
        try:
            if p.read_text().strip() in {"xfconfd","xfce4-session","xfce4-panel"}:
                if (p.parent/"stat").read_text().rsplit(")",1)[1].split()[0] != "Z":
                    active.append(p)
        except (FileNotFoundError, ProcessLookupError):
            pass
    if not active:
        break
    time.sleep(.1)
else:
    raise SystemExit(f"Session still live: {active}")
PY
python install.py restore
test ! -e "$HOME/.config/autostart/platinum-welcome.desktop"
test ! -e "$HOME/.local/state/platinum-theme/session/welcome.svg"
cmp /tmp/original.xml "$channels/xfwm4.xml"
cmp /tmp/xsettings.xml "$channels/xsettings.xml"
cmp /tmp/xfce4-desktop.xml "$channels/xfce4-desktop.xml"
test ! -e "$HOME/.local/state/platinum-theme/profile.json"
python install.py uninstall
test ! -e "$HOME/.local/state/platinum-theme/installed.json"
python - <<'PYTHON'
from pathlib import Path
import json
files = json.loads(Path("assets.json").read_text())["files"]
for record in files:
    path = Path.home()/".local/share"/record["path"]
    if path.exists() or path.is_symlink():
        raise SystemExit(f"Managed file still present: {path}")
print(f"PASS byte-identical settings restoration and removal of {len(files)} managed files")
PYTHON
echo "PASS extracted release preview, install, activation, Xfce login, launcher, Thunar, restore and uninstall"
