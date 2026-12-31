"""Validate measurements and report per-login statistics and their medians."""
from pathlib import Path
import json
import struct
import sys
from statistics import median


def summarize(folder):
    if not (folder / "session.log").read_text().endswith("Collector exited with status 0\n"):
        raise ValueError(f"Collector did not exit successfully in {folder}")
    with (folder / "desktop.png").open("rb") as image:
        header = image.read(24)
        if not header.startswith(b"\x89PNG") or struct.unpack(">II", header[16:]) != (1280, 800):
            raise ValueError(f"Invalid capture in {folder}")
    rows = [json.loads(line) for line in (folder / "raw.jsonl").read_text().splitlines()]
    if len(rows) != 61:
        raise ValueError(f"Incomplete sampling in {folder}")
    totals, counts = [], []
    previous = {}
    ticks = 0
    for i, row in enumerate(rows):
        if not 60 + i <= row["seconds"] < 60.25 + i:
            raise ValueError(f"Bad sample time in {folder}, row {i}")
        procs = row["processes"]
        names = {p["name"] for p in procs}
        if not {"xfce4-session", "xfwm4", "xfsettingsd", "xfce4-panel", "Thunar", "xfdesktop"} <= names:
            raise ValueError(f"Missing core process in {folder}, row {i}")
        totals.append(sum(p["pss_kib"] for p in procs) / 1024)
        counts.append(len(procs))
        current = {(p["pid"], p["start"]): p["ticks"] for p in procs}
        if previous:
            ticks += sum(t - previous.get(key, 0) for key, t in current.items())
        previous = current
    elapsed = rows[-1]["seconds"] - rows[0]["seconds"]
    cpu = 100 * ticks / rows[0]["hz"] / elapsed
    return median(totals), min(totals), max(totals), median(counts), cpu


if __name__ == "__main__":
    print("run,median_pss_mib,min_pss_mib,max_pss_mib,median_process_count,cpu_pct_one_core")
    results = []
    for i in range(1, 4):
        result = summarize(Path(sys.argv[1]) / f"run{i}")
        results.append(result)
        print(i, *(f"{x:.3f}" for x in result), sep=",")
    print("median", *(f"{median(xs):.3f}" for xs in zip(*results)), sep=",")
