"""Check an activated, extracted release with no session-side theme overrides."""
from pathlib import Path
from subprocess import check_output
import gi
from input_x11 import Gdk, Gtk, click, key, move, shot, wait

gi.require_version("GdkX11", "3.0")
from gi.repository import GdkX11


def query(channel, name):
    value = check_output(["xfconf-query", "-c", channel, "-p", name], text=True).strip()
    print(channel, name, repr(value))
    return value


def require(value, expected):
    if value != expected:
        raise RuntimeError(f"Expected {expected!r} but found {value!r}")


# A user attempting rollback from the running session must keep their backup.
import subprocess
import os
guard = subprocess.run(["python","install.py","restore"], cwd=Path("/tmp") / os.environ["release"],
                       capture_output=True,text=True)
assert guard.returncode and "Log out of Xfce" in guard.stderr, guard
assert (Path.home()/".local/state/platinum-theme/profile.json").is_file()
print("PASS active desktop blocked restoration without losing its backup")
shot("login")
for channel, name in (("xsettings", "/Net/ThemeName"), ("xsettings", "/Net/IconThemeName"),
                      ("xfwm4", "/general/theme")):
    require(query(channel, name), "Platinum-Lagoon" if name == "/Net/ThemeName" else "Platinum")
require(query("xsettings", "/Gtk/CursorThemeName"), "Platinum-Cursors")
require(query("xsettings", "/Gtk/CursorThemeSize"), "24")
settings = Gtk.Settings.get_default()
for prop in ("gtk-theme-name", "gtk-icon-theme-name"):
    require(settings.get_property(prop), "Platinum-Lagoon" if prop == "gtk-theme-name" else "Platinum")
require(query("xfce4-desktop","/backdrop/screen0/monitorscreen/workspace0/last-image"),
        str(Path.home()/".local/share/backgrounds/Platinum/Graph.png"))
home = Path.home()
icon = Gtk.IconTheme.get_default().lookup_icon("folder", 32, 0)
require(Path(icon.get_filename()).resolve(),
        (home / ".local/share/icons/Platinum/32x32/folder.png").resolve())
for panel, ids in [(1, ["1","2","3","4","5"]), (2, ["25","20","21","22","23","24","26"])]:
    values = query("xfce4-panel", f"/panels/panel-{panel}/plugin-ids")
    require([line.strip() for line in values.splitlines() if line.strip().isdigit()], ids)
screen = Gdk.Screen.get_default()
require(sum(w.get_width() == 1280 and w.get_height() == 20 for w in screen.get_window_stack()), 1)
move(10, 799)
wait(1)
shot("strip")
click(9, 788)
move(400, 400)
wait(.5)
shot("folded")
click(9, 788)
move(400, 400)
wait(.5)
shot("unfolded")
click(10, 9)
shot("launcher")
click(54, 56)
for _ in range(45):
    wait(.1)
    active = screen.get_active_window()
    if active and "Thunar" in check_output(["xprop", "-id", str(active.get_xid()), "WM_CLASS"], text=True):
        break
else:
    shot("unexpected")
    raise RuntimeError("The launcher did not focus Thunar")
wait(.6)
shot("thunar")
key("F10")
key("Down")
shot("local-menu")
key("Escape")
key("Escape")
print("PASS live Xfce and GTK settings, installed folder icon, panels and Thunar launcher")
