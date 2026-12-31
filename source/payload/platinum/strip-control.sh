#!/bin/sh
# Native launcher fallback for optional devices. No daemon or persistent settings.
case "$1" in
  volume)
    for app in pavucontrol pwvucontrol; do
      if command -v "$app" >/dev/null; then exec "$app"; fi
    done
    if command -v alsamixer >/dev/null && command -v xfce4-terminal >/dev/null &&
        [ -d /dev/snd ]; then
      exec xfce4-terminal -x alsamixer
    fi
    message="No audio mixer is available. Connect an audio device or install pavucontrol."
    ;;
  network)
    if command -v nm-connection-editor >/dev/null; then exec nm-connection-editor; fi
    if command -v nmtui >/dev/null && command -v nmcli >/dev/null &&
        command -v xfce4-terminal >/dev/null &&
        LC_ALL=C nmcli -t -f RUNNING general 2>/dev/null | grep -qx running; then
      exec xfce4-terminal -x nmtui
    fi
    message="No network editor is available. Check NetworkManager or install nm-connection-editor."
    ;;
  *) exit 2 ;;
esac
if command -v zenity >/dev/null; then
  exec zenity --info --title="Control Strip" --text="$message"
fi
if python3 -c 'import gi; gi.require_version("Gtk","3.0")' 2>/dev/null; then
  exec python3 - "$message" <<'PY'
import gi, sys
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
dialog = Gtk.MessageDialog(title="Control Strip", buttons=Gtk.ButtonsType.OK, text=sys.argv[1])
dialog.set_default_response(Gtk.ResponseType.OK)
dialog.run()
dialog.destroy()
PY
fi
exec notify-send 'Control Strip' "$message"
