"""Validate the repeated measurements and compare idle costs by process name."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import median
import sys

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tests/xfce"))
from summary import summarize


def load(folder):
    results = []
    samples = []
    names = set()
    for index in range(1, 4):
        login = folder / f"run{index}"
        results.append(summarize(login))
        totals = []
        for line in (login / "raw.jsonl").read_text().splitlines():
            memory = Counter()
            counts = Counter()
            for process in json.loads(line)["processes"]:
                name = process["name"]
                memory[name] += process["pss_kib"]
                counts[name] += 1
                names.add(name)
            totals.append((memory, counts))
        samples.append(totals)
    stats = tuple(median(column) for column in zip(*results))
    # Aggregate multiple workers of the same name before taking medians.
    by_name = {
        name: tuple(median(median(row[i][name] for row in login) for login in samples)
                    for i in range(2))
        for name in names
    }
    return stats, by_name


def compare(clean, installed, output):
    base, before = load(clean)
    theme, after = load(installed)
    print("                    clean   installed      delta")
    for label, i in [("PSS, MiB", 0), ("processes", 3), ("CPU, % one core", 4)]:
        print(f"{label:16} {base[i]:9.3f} {theme[i]:10.3f} {theme[i]-base[i]:+10.3f}")
    names = before.keys() | after.keys()
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["process", "clean_count", "installed_count", "clean_kib",
                         "installed_kib", "delta_kib"])
        for name in sorted(names, key=lambda k: (-after.get(k, (0, 0))[0], k)):
            old, old_n = before.get(name, (0, 0))
            new, new_n = after.get(name, (0, 0))
            writer.writerow([name, old_n, new_n, old, new, new-old])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("installed", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--clean", type=Path, default=REPO / "docs/evidence/g03")
    options = parser.parse_args()
    compare(options.clean, options.installed, options.output)
