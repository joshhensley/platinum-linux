# Platinum 0.1.0-rc.2 verification

[Release notes](../../RELEASE_NOTES.md) · [Archive](../../dist/Platinum-0.1.0-rc.2.tar.gz) · [SHA-256](../../dist/Platinum-0.1.0-rc.2.tar.gz.sha256)

The [cursor pack](G17.md) and [GTK 4 theme](G18.md) are independent options. All 471 original payload files match rc.1 byte for byte. The 75 cursor files and one GTK 4 stylesheet bring the payload to 547 files. The [visual audit](G21.md) adds no runtime files.

## Reproduction

Use the Arch x86-64 [G03](G03.md) fixture and [G16](G16.md) dependencies. Set the output directory to a fresh location. Run the performance check with no parallel test desktops.

~~~sh
out=$(mktemp -d)
python tests/installer/test.py
python tests/reference/audit.py | diff -u docs/evidence/G21-pixels.txt -
python tools/release.py
python tools/release.py --verify
python tests/release/check.py
tests/xfce/preview /tmp/g03test/root "$out" tests/release/smoke.sh
python tests/performance/repeat.py --extensions /tmp/g03test/root "$out/idle"
PYTHONPATH=tests/xfce python -c 'import summary, sys, pathlib; print(summary.summarize(pathlib.Path(sys.argv[1])))' "$out/idle/run1"
~~~

[Installer checks](rc2/installer.txt) covered partial failures, existing data, separate component selection, 2× activation and rollback. [Archive checks](rc2/build.txt) verified packaged documentation links, distinct installed file sets, byte-identical rebuilding and rejection of altered contents. The [live smoke test](rc2/smoke.txt) started from the extracted candidate, verified Xfce settings and installed GTK 4 CSS, exercised the active-session guard, then restored the original Xfwm configuration byte for byte and removed all 547 files.

[Login](rc2/login.png) · [Launcher](rc2/launcher.png) · [Control Strip](rc2/strip.png) · [Thunar](rc2/thunar.png) · [File menu](rc2/local-menu.png)

## Idle check

The initial performance run overlapped other test desktops. Shared pages lowered the observed PSS during these intervals, so that run was discarded. The replacement used the [G15 procedure](G15.md) for one login with both extensions installed and the cursor theme active. No GTK 4 application was open. See G18 for per-application samples.

[Profile hash](rc2/idle/run1/profile.txt) · [Collector log](rc2/idle/run1/session.log) · [Samples](rc2/idle/run1/raw.jsonl) · [Desktop](rc2/idle/run1/desktop.png)

All 61 samples passed validation after the 60-second settling period. Median PSS was **93.619 MiB** (93.536–93.632 MiB), with 16 processes and idle CPU below timer resolution. This single-login check is within the +25 MiB allowance against the G03 baseline of 112.765 MiB. It cannot isolate the cost of individual extensions or establish a speedup.
