"""Exercise two independent GTK processes under tests/xfce/preview."""
import os
from pathlib import Path
import subprocess
import sys

if os.environ.get("DISPLAY") != ":79" or Path("/proc/1/comm").read_text().strip() != "bwrap":
    raise SystemExit("Use tests/xfce/preview")
out = Path("/out")
css = Path("themes/Platinum4/gtk-4.0/gtk.css")


def fixture(kind, dest):
    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("GdkX11", "4.0")
    from gi.repository import GdkX11, GLib, Gtk
    print("GTK", Gtk.get_major_version(), Gtk.get_minor_version(), Gtk.get_micro_version())
    if kind == "adw":
        gi.require_version("Adw", "1")
        from gi.repository import Adw
        print("Adw", Adw.get_major_version(), Adw.get_minor_version(), Adw.get_micro_version())
        app = Adw.Application()
    else:
        app = Gtk.Application()
    app.register()
    if dest == "parse":
        errors = []
        provider = Gtk.CssProvider()
        provider.connect("parsing-error", lambda _, section, error: errors.append(str(error)))
        provider.load_from_path(str(Path(os.environ["XDG_DATA_HOME"]) / css))
        assert not errors, errors
        print("PASS 0 CSS diagnostics")
        return
    layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    if kind == "adw":
        win = Adw.ApplicationWindow(application=app)
        layout.append(Adw.HeaderBar())
        win.set_content(layout)
    else:
        win = Gtk.ApplicationWindow(application=app)
        win.set_titlebar(Gtk.HeaderBar())
        win.set_child(layout)
    win.set_title("Copy Items")
    win.set_default_size(360, -1)
    body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                   margin_top=16, margin_bottom=16, margin_start=16, margin_end=16)
    layout.append(body)
    body.append(Gtk.Label(label="Copying 12 items to Documents", xalign=0))
    body.append(Gtk.ProgressBar(fraction=.62))
    body.append(Gtk.Entry(text="Projects", editable=True))
    body.append(Gtk.CheckButton(label="Preserve modification dates", active=True))
    buttons = Gtk.Box(spacing=10, halign=Gtk.Align.END)
    for title in ("Skip", "Cancel", "Copy"):
        button = Gtk.Button(label=title, sensitive=title != "Skip")
        if title == "Copy":
            button.add_css_class("suggested-action")
        buttons.append(button)
    body.append(buttons)
    win.present()
    win.set_focus(None)
    loop = GLib.MainLoop()
    GLib.timeout_add(700, loop.quit)
    loop.run()
    xid = GdkX11.X11Surface.get_xid(win.get_surface())
    subprocess.run(["import", "-silent", "-window", str(xid), "-strip", str(out / dest)], check=True)
    print(Path("/proc/self/smaps_rollup").read_text().splitlines()[2])
    win.destroy()


if len(sys.argv) > 1:
    fixture(*sys.argv[1:])
    sys.exit()

home = Path("/tmp/gtk4-test")
home.mkdir()
env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home / "data"),
           XDG_CONFIG_HOME=str(home / "config"), XDG_STATE_HOME=str(home / "state"),
           GSK_RENDERER="cairo", GDK_BACKEND="x11", GTK_A11Y="none")
env.pop("GTK_THEME", None)
with (out / "checks.txt").open("w") as log:
    def run(script, *args, theme=None):
        print(*args, theme or "default", file=log, flush=True)
        child = env if theme is None else dict(env, GTK_THEME=theme)
        result = subprocess.run([sys.executable, script, *args], env=child,
                                capture_output=True, text=True)
        print(result.stdout, result.stderr, file=log, sep="", end="", flush=True)
        result.check_returncode()
        assert "Theme parser" not in result.stderr

    run("install.py", "install", "--components", "gtk4")
    installed = home / "data" / css
    assert installed.read_bytes() == (Path("payload") / css).read_bytes()
    run(__file__, "gtk", "parse")
    for kind in ("gtk", "adw"):
        for label, theme in (("before", None), ("on", "Platinum4"), ("after", None)):
            run(__file__, kind, f"{kind}-{label}.png", theme=theme)
        before = (out / f"{kind}-before.png").read_bytes()
        assert before == (out / f"{kind}-after.png").read_bytes()
        changed = before != (out / f"{kind}-on.png").read_bytes()
        print(kind, "styled" if changed else "unchanged", "PASS restored", file=log)
        if kind == "gtk":
            assert changed
    run("install.py", "uninstall")
    assert not installed.exists()
    assert not (home / "config/gtk-4.0/gtk.css").exists()
    run(__file__, "gtk", "missing.png", theme="Platinum4")
    assert (out / "missing.png").read_bytes() == (out / "gtk-before.png").read_bytes()
    print("PASS missing theme fallback, no global stylesheet", file=log)
