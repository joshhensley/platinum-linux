#!/bin/bash
# For tests/xfce/preview only. Test the optional cursor component in isolation.
set -euo pipefail
[[ $HOME == /home/test && $DISPLAY == :79 && $(cat /proc/1/comm) == bwrap ]]
exec > >(tee "/out/scale-$GDK_SCALE.txt") 2>&1
export PYTHONDONTWRITEBYTECODE=1
settings=$HOME/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml
mkdir -p "$(dirname "$settings")"
cat > /tmp/prior.xml <<'XML'
<channel name="xsettings" version="1.0">
  <property name="Gtk" type="empty">
    <property name="CursorThemeName" type="string" value="Adwaita"/>
    <property name="CursorThemeSize" type="int" value="32"/>
  </property>
</channel>
XML
cp /tmp/prior.xml "$settings"
python install.py install --components cursors
# Exercise higher-density pointers independently of the Xfwm scale.
activation_scale=$GDK_SCALE
if (( activation_scale > 2 )); then activation_scale=2; fi
python install.py activate --scale "$activation_scale"
Xvfb :79 -screen 0 1920x1200x24 -extension GLX -extension Composite -dpi 96 -nolisten tcp >/tmp/server.log 2>&1 &
server=$!
sleep 1
dbus-run-session -- bash -eu -c '
    cd "$HOME"
    xfce4-session > /tmp/xfce.log 2>&1 &
    session=$!
    sleep 5
    kill -0 "$session"
    if (( GDK_SCALE > 2 )); then
        xfconf-query -c xsettings -p /Gtk/CursorThemeSize -s "$((GDK_SCALE * 24))"
        sleep 1
    fi
    python -u /repo/tests/cursors/live.py
    xfce4-session-logout --logout --fast
    wait "$session"
' 2>/tmp/session.log || { tail /tmp/session.log; exit 1; }
kill "$server"
wait "$server" || true
sleep 1
python install.py restore
cmp /tmp/prior.xml "$settings"
python install.py uninstall
test ! -e "$HOME/.local/share/icons/Platinum-Cursors"
echo "PASS original Adwaita 32 configuration restored byte-for-byte and cursor files removed"
