"""Compare G01 native guest probes to aligned G14 narrow scene pixels at 1×."""
from functools import cache
from pathlib import Path
import argparse
from subprocess import check_output

evidence = Path(__file__).resolve().parents[2] / "docs/evidence"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--samples", type=Path, default=evidence / "G01-pixels.txt")
parser.add_argument("--narrow", type=Path, default=evidence / "g14/narrow")
parser.add_argument('--compact', action='store_true', help='Use the 0.2.0 dialog and menu geometry')
args = parser.parse_args()
scans = {}
ink = {}
for line in args.samples.read_text().splitlines():
    if line.startswith("["):
        scene = line[1:-1]
    elif line:
        name, _, values = line.partition(" (")
        tail = values.split(") ")[1].split()
        if tail[0] in ("down", "right"):
            colors = []
            for item in tail[1:]:
                color, count = item.split("×")
                colors.extend([color] * int(count))
            scans[scene, name] = (tail[0], colors)
        else:
            ink[scene, name.rsplit(" ", 1)[0]] = tuple(map(int, tail))


@cache
def load(scene):
    path = args.narrow / (scene + ".png")
    if check_output(["magick", "identify", "-format", "%wx%h", path]) != b"800x600":
        raise ValueError(f"Use the 800×600 captures for {path}")
    return check_output(["magick", path, "-depth", "8", "rgb:-"])


def pixel(scene, x, y):
    i = (y * 800 + x) * 3
    return load(scene)[i:i+3].hex()


def compare(label, guest, sample, start, length, xfce, x, y):
    direction, colors = scans[guest, sample]
    expected = colors[start:start+length]
    if len(expected) != length:
        raise ValueError(f"Short probe for {label}")
    observed = [pixel(xfce, x + i*(direction == "right"), y + i*(direction == "down"))
                for i in range(length)]
    diff = ["." if a == b else "X" for a, b in zip(expected, observed)]
    print(f"{label:20} {diff.count('.') :2}/{length:2}  {''.join(diff)}")
    print(f"  {guest}/{sample}+{start} vs {xfce} ({x},{y}) {direction}")
    for i, (a, b) in enumerate(zip(expected, observed)):
        if a != b and (i == 0 or (a, b) != (expected[i-1], observed[i-1])):
            print(f"  @{i} #{a} -> #{b}")


print("RGB matches by position (. equal, X different), mismatch runs start at @offset")
compare("Inactive top", "overlap", "frame", 1, 16, "overlap", 153, 44)
compare("Active title", "overlap", "frame", 17, 22, "overlap", 150, 209)
compare("Close", "overlap", "close", 0, 20, "overlap", 100, 213)
compare("Zoom and shade", "overlap", "right", 0, 37, "overlap", 676, 213)
compare("Shaded lower edge", "shade", "shaded", 0, 7, "shaded", 150, 225)
compare("Top panel", "overlap", "bar", 0, 20, "overlap", 330, 0)
compare("Local menu bar", "overlap", "bar", 0, 20, "menu", 500 if args.compact else 160, 231)
compare("File and first row", "open", "highlight", 0, 38, "menu", 109, 231)
compare("Separator", "open", "separator", 3, 2, "menu", 160, 285 if args.compact else 295)
compare("Alert title", "setup", "alert", 3, 22, "dialog", 321, 243)
compare("Default ring", "setup", "button", 4, 26, "dialog", 460 if args.compact else 441, 359)
compare("Strip left", "main", "strip", 3, 24, "strip", 2, 576)
compare("Collapsed left", "collapsed", "strip", 3, 24, "hidden", 2, 576)
compare("Collapsed tab", "collapsed", "tip", 0, 18, "hidden", 0, 588)


def extent(scene, x, y, dx, dy, test):
    for i in range(100):
        if not test(pixel(scene, x + dx*i, y + dy*i)):
            return i
    raise ValueError("Missing end of feature")


print("\nAdditional Xfce dimensions in px")
print("First selected row", extent("menu", 109, 251, 0, 1, lambda c: c in ("6666cc", "333399")))
ring = [x for x in range(418, 520) if pixel("dialog", x, 371) == "000000"]
print("OK ring width", max(ring) - min(ring) + 1)
if not args.compact:
    print("Hidden edge", extent("hidden", 2, 599, 0, -1, lambda c: c in ("cccccc", "000000")))

print("\nGuest solid vs Xfce solid and Xfce half coverage (width × height in px)")
for label, guest, scene, x, y, w, h, color in [
    ("Developer", "overlap", "overlap", 365 if args.compact else 367, 211, 69 if args.compact else 63, 16, "000000"),
    ("Infinite HD", "overlap", "overlap", 260, 47, 86, 14, "777777"),
    ("File", "overlap", "overlap", 109, 232, 24, 16, "000000"),
    ("OK", "setup", "dialog", 459 if args.compact else 450, 365, 32, 13, "000000"),
]:
    # Half-coverage estimate assumes sRGB interpolation over the #ddd field.
    threshold = (int(color[:2], 16) + 0xdd) // 2
    def bounds(test):
        xs, ys = zip(*[(i, j) for i in range(x, x+w) for j in range(y, y+h)
                       if test(pixel(scene, i, j))])
        return f"{max(xs)-min(xs)+1}×{max(ys)-min(ys)+1}"

    solid = bounds(lambda c: c == color)
    half = bounds(lambda c: max(bytes.fromhex(c)) <= threshold)
    a, b = ink[guest, label]
    print(f"{label:15} {a}×{b} vs {solid} and {half}")
