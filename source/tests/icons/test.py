"""Validate the package and exercise the GTK 3 icon resolver without a desktop."""
import configparser
import argparse
from pathlib import Path
import shutil
import sys
import tempfile
import cairo
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gio, Gtk

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools import action_icons
from tools.icons import THEME, NAMES, SOURCE_NAMES, SOURCES

EXPECTED = {
    f"{size}x{size}" + (f"@{scale}" if scale != 1 else ""): (size, scale)
    for size in (16, 24, 32, 48) for scale in (1, 2, 3, 4)
}
REQUIRED = set("""folder folder-open folder-new inode-directory user-home user-trash
user-trash-full user-desktop drive-harddisk computer text-x-generic application-octet-stream
application-x-zerosize application-x-executable applications-system go-previous go-next go-up go-down edit-copy
edit-paste edit-cut edit-find edit-delete document-save document-new drive-optical drive-removable-media-usb printer application-pdf text-x-python""".split())
REQUIRED.update("""org.xfce.workspaces org.xfce.xfwm4-tweaks org.xfce.xfwm4
org.xfce.xfdesktop org.xfce.terminal-settings org.xfce.webbrowser org.xfce.terminalemulator
org.xfce.settings.editor org.xfce.settings.default-applications org.xfce.mailreader
org.xfce.filemanager org.xfce.settings.color org.xfce.settings.accessibility
org.xfce.settings.appearance org.xfce.settings.mouse org.xfce.settings.keyboard
org.xfce.settings.display xfsm-logout org.xfce.session org.xfce.panel org.xfce.appfinder
org.xfce.about org.xfce.thunar org.xfce.settings.manager org.xfce.terminal
folder-documents folder-pictures folder-recent folder-videos applications-internet
applications-office applications-graphics applications-development zoom-in zoom-out""".split())
REQUIRED.update("""org.xfce.power-manager org.xfce.screensaver org.xfce.notes
org.xfce.screenshooter org.xfce.xfburn org.xfce.settings.notifications file-manager
com.google.Chrome gtk-open gtk-save gtk-copy gtk-paste gtk-undo gtk-redo""".split())
names = [name for aliases in NAMES.values() for name in aliases.split()]


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def validate(root):
    # Reject all filesystem aliases before opening anything, including circular links.
    for entry in root.rglob("*"):
        check(not entry.is_symlink(), "symlink")
    index = configparser.ConfigParser()
    index.read(root/"index.theme")
    meta = index["Icon Theme"]
    check(meta["Inherits"] == "Adwaita,hicolor", "inheritance")
    check(REQUIRED <= set(names) and len(names) == len(set(names)), "required aliases")
    check({p.name for p in root.iterdir()} == set(EXPECTED) | {"index.theme"}, "unlisted path")
    for scaled, key in [(False,"Directories"), (True,"ScaledDirectories")]:
        check(set(meta[key].split(",")) == {k for k,v in EXPECTED.items() if (v[1] > 1) == scaled}, key)
    for folder, (size,scale) in EXPECTED.items():
        desc = index[folder]
        check(desc.getint("Size") == size and desc.getint("Scale") == scale and
              desc["Type"] == "Fixed", folder)
        d = root/folder
        check({p.name for p in d.iterdir()} == {n+".png" for n in names}, "missing or extra file")
        for sources, aliases in NAMES.items():
            first, *others = aliases.split()
            image = d/(first+".png")
            if '/' in sources:
                for source in sources.split():
                    original = SOURCES/source
                    if scale == 1 and cairo.ImageSurface.create_from_png(str(original)).get_width() == size:
                        check(image.read_bytes() == original.read_bytes(), source)
            bitmap = cairo.ImageSurface.create_from_png(str(image))
            check(bitmap.get_width() == bitmap.get_height() == size*scale, image)
            for alias in others:
                check(image.read_bytes() == (d/(alias+".png")).read_bytes(), alias)


def check_density():
    # No HiDPI variant should be a block enlargement of the 1× artwork.
    # Independent of the renderers, check real device pixels, including
    # interiors. Rectangular silhouettes can legitimately have hard edges.
    total = 0
    for sources, aliases in NAMES.items():
        file = aliases.split()[0] + ".png"
        rendered = {}
        for folder, (size, scale) in EXPECTED.items():
            if scale == 1:
                continue
            side = size * scale
            path = THEME/folder/file
            image = cairo.ImageSurface.create_from_png(str(path))
            data = bytes(image.get_data())
            pixels = memoryview(data).cast('I')
            check(any(v >> 24 == 255 for v in pixels), (path, "no opaque detail"))
            check(any(v == 0 for v in pixels), (path, "no transparent margin"))
            check(data == rendered.setdefault(side, data), (file, side, "density mismatch"))
            # A perfect nearest-neighbor copy would have constant pixels
            # inside every scale × scale block.
            resolved = any(pixel != pixels[(i//side//scale)*scale*side + (i%side//scale)*scale]
                           for i,pixel in enumerate(pixels))
            check(resolved, (file, folder, "no new subpixel detail"))
            total += len(aliases.split())
    print(f"PASS {total} high-density icons from {len(NAMES)} drawings, physical detail at 2×–4×")


def check_arrows():
    def bounds(file):
        image = cairo.ImageSurface.create_from_png(str(file))
        width = image.get_width()
        pixels = image.get_data().cast("I")
        points = ((i % width, i // width) for i, pixel in enumerate(pixels) if pixel >> 24)
        x, y = zip(*points)
        return min(x), min(y), max(x), max(y)
    check(bounds(SOURCES/"actions/24/go-next.png") == (4, 5, 17, 17), "forward padding")
    for directory in EXPECTED:
        root = THEME/directory
        check(bounds(root/"go-previous.png") == bounds(root/"go-next.png"), directory)
    print("PASS matching forward and back bounds at all sizes and densities")


def check_masters():
    """Reject smoothing outside the reviewed cast shadow on each 48px master."""
    names = set()
    masters = set()
    for sources, aliases in SOURCE_NAMES.items():
        for source in sources.split():
            if '/48/' not in source:
                continue
            masters.add(source)
            names.update(aliases.split())
            path = SOURCES/source
            image = cairo.ImageSurface.create_from_png(str(path))
            check(image.get_width() == image.get_height() == 48, source)
            # All coordinates are zero-based, measured on the upstream canvas.
            if path.name.startswith('user-trash'):
                left, top = 18, 30
            elif source.startswith('places/'):
                left, top = 36, 29
            else:
                left, top = 37, 32
            for index, pixel in enumerate(image.get_data().cast('I')):
                if 0 < pixel >> 24 < 255:
                    check(index % 48 >= left and index // 48 >= top, (source, index))
    check({'folder', 'folder-videos', 'image-jpeg', 'user-trash', 'application-pdf',
           'user-home', 'text-x-generic'} <= names, 'missing native 48px sources')
    print("PASS", len(masters), "native 48px masters,", len(names),
          "names, partial alpha confined to shadow bounds")


def check_actions():
    """Check readability constraints and the exact mirrored undo/redo pair."""
    for size in (16, 24, 32, 48):
        seen = set()
        for drawing, aliases in action_icons.ALIASES.items():
            path = THEME/f"{size}x{size}"/(aliases.split()[0] + ".png")
            image = cairo.ImageSurface.create_from_png(str(path))
            pixels = image.get_data().cast("I")
            palette = set(pixels)
            check(0 in palette and all(p == 0 or p >> 24 == 255 for p in palette), path)
            check(len(palette) >= 4 and len(palette) <= 9, (path, len(palette)))
            check(0xff232433 in palette, (path, "outline"))
            body = bytes(image.get_data())
            check(body not in seen, (path, "duplicate action"))
            seen.add(body)
        undo = action_icons.draw("action-undo", size)
        redo = action_icons.draw("action-redo", size)
        left, right = (image.get_data().cast("I") for image in (undo, redo))
        for y in range(size):
            check(tuple(left[y*size:(y+1)*size]) == tuple(reversed(right[y*size:(y+1)*size])),
                  ("Undo/Redo mirror", size))
    print("PASS original file action palette, distinct silhouettes and Undo/Redo reflection")


def lookups(decode=False):
    theme = Gtk.IconTheme.new()
    theme.set_search_path([str(THEME.parent), "/usr/share/icons"])
    theme.set_custom_theme("Platinum")
    with tempfile.TemporaryDirectory() as tmp:
        document = Path(tmp)/"empty.txt"
        document.touch()
        info = Gio.File.new_for_path(str(document)).query_info(
            "standard::icon", Gio.FileQueryInfoFlags.NONE, None)
        for scale in (1, 2, 3, 4):
            icon = theme.lookup_by_gicon_for_scale(info.get_icon(), 32, scale, 0)
            directory = "32x32" + (f"@{scale}" if scale != 1 else "")
            expected = THEME/directory/"application-x-zerosize.png"
            check(icon and Path(icon.get_filename()) == expected, "empty file icon")
            check(expected.read_bytes() != expected.with_name("text-x-generic.png").read_bytes(),
                  "empty file should have its own blank document artwork")
    print("PASS empty file resolves to the Platinum document at all four densities")
    for directory,(size,scale) in EXPECTED.items():
        for name in names:
            item = theme.lookup_icon_for_scale(name, size, scale, 0)
            check(item and Path(item.get_filename()) == THEME/directory/(name+".png"), name)
            if decode:
                icon = item.load_icon()
                check(icon.get_width() == icon.get_height() == size*scale, (name, directory))
        fallback = theme.lookup_icon_for_scale("dialog-information", size, scale, 0)
        check(fallback and not Path(fallback.get_filename()).is_relative_to(THEME), "stock fallback")
        check(not theme.lookup_icon_for_scale("platinum-intentionally-missing",size,scale,0), "unknown")
        print(directory, len(names), "native lookups, fallback:", fallback.get_filename())
    if decode:
        print("PASS", len(names)*len(EXPECTED), "GTK decodes at requested physical dimensions")


def corruptions():
    with tempfile.TemporaryDirectory() as tmp:
        root = shutil.copytree(THEME,Path(tmp)/"Platinum")
        file = root/"16x16/folder.png"
        data = file.read_bytes()
        def reject(reason):
            try:
                validate(root)
            except ValueError as exc:
                check(str(exc) == reason, exc)
                return
            raise ValueError("undetected corruption " + reason)
        file.unlink()
        reject("missing or extra file")
        for target in ["absent.png","folder.png"]:
            file.symlink_to(target)
            reject("symlink")
            file.unlink()
        file.write_bytes(data)
        (root/"unlisted").mkdir()
        reject("unlisted path")
        print("Rejected missing file, dangling link, circular link and unlisted directory")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--decode", action="store_true", help="also exercise GdkPixbuf loaders")
    validate(THEME)
    check_density()
    check_arrows()
    check_masters()
    check_actions()
    lookups(parser.parse_args().decode)
    corruptions()
