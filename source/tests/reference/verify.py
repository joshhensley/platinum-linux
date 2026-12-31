"""Check the observed scene relationships in a saved measurement report."""
import sys
from pathlib import Path

report = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path(__file__).resolve().parents[2] / "docs/evidence/G01-pixels.txt"
)
scenes = {}
for line in report.read_text().splitlines():
    if not line:
        continue
    if line.startswith("["):
        scene = line[1:-1]
        scenes[scene] = []
    else:
        scenes[scene].append(line)


def check(condition, name):
    if not condition:
        raise SystemExit(f"Review scene measurements: {name}")
    print("PASS", name)


current, earlier = scenes["overlap"], scenes["old2"]
check(current[:5] == earlier[:5] and current[-4:] == earlier[-4:],
      "matching menu, frame and text probes in 9.0 and 8.5")
check(current[5] != earlier[5], "different vertical scroll layouts")
check(["restored " + current[2]] == scenes["unshade"] and
      "000000×2 eeeeee×3" in scenes["shade"][0], "shade and restore")
check("6666cc×1 333399×15" in scenes["open"][1] and
      "Print 777777 (59, 55) 29 9" in scenes["open"], "menu row and disabled item")
check("OK 000000 (457, 163) 15 9" in scenes["setup"] and
      [s.split(", ")[1].split(")")[0] for s in scenes["setup"]
       if s.startswith("message ")] == ["100", "116", "132"], "alert text and button")
check(scenes["main"] == scenes["restored"] != scenes["collapsed"],
      "Control Strip collapse and restore")
