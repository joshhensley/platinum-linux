# Platinum 1.0.0-rc.3 · Candidate verification

26 December 2026 · [Notes](../../RELEASE_NOTES.md) · [Inventory](../../dist/Platinum-1.0.0-rc.3.json) · [Desktop](v1.0.0-rc.3/desktop.png) · [About](v1.0.0-rc.3/about.png)

The owner supplied the Night Shift README banner, requested the publisher credit in About and authorized a downloads-only public RC3 push. Retain both older tags. The developer checkout and history stay private. Stable publication requires separate approval.

Recorded RC2 with python tools/migrations.py 1.0.0-rc.2. Updated the version, About, assets.json, download verification guide and release notes. Repeated the [RC1 procedure](G80.md) with the revised inputs. Both archives passed the extracted [smoke test](v1.0.0-rc.3/smoke.txt), including restoration and removal. [Nine archived upgrades](v1.0.0-rc.3/upgrade.txt) and [recovery](v1.0.0-rc.3/recovery.txt) passed against the extracted core.

- Core SHA-256 `0e3da570c7861ee8e429835c527b5bf41a10ad490999e843503848c472f5f1cd`
- Session SHA-256 `691812d7ac83b7a39d69542491d2dc623410f8855a1dbd5e21da67c6a0d3f47f`

The virtual X11 tests passed on [Debian](v1.0.0-rc.3/debian.txt), [Ubuntu](v1.0.0-rc.3/ubuntu.txt) and [Fedora](v1.0.0-rc.3/fedora.txt). Repeated the G03 preview harness with regression scripts system_test.py, accessibility.py, atspi.py and typography.py at 800 × 600. [System controls](v1.0.0-rc.3/system.txt), [keyboard and AT-SPI including the Save As dialog](v1.0.0-rc.3/accessibility.txt), [font presets](v1.0.0-rc.3/typography.txt) and [pixel scans](v1.0.0-rc.3/refinement.txt) passed. See [narrow](v1.0.0-rc.3/narrow.txt), [standard](v1.0.0-rc.3/standard.txt) and [double](v1.0.0-rc.3/double.txt) for geometry. No physical, speech or endurance pass is claimed.

[Idle measurements](v1.0.0-rc.3/idle.csv) used tests/performance/repeat.py --extensions --welcome. One interrupted run exited 143 at sample 42 and was discarded. Repeated with the same command in a transient user job. The three complete isolated logins passed all 183 samples. Median PSS was 94.086 MiB versus 112.765 MiB clean with [16 processes](v1.0.0-rc.3/processes.csv) and zero persistent helpers. [Qualification record](v1.0.0-rc.3/qualification.json).

## Public prerelease

The private signed v1.0.0-rc.3 tag points to 2f7f776c0b36d0178ffe3ebced943c951864da9c after make qualify. GitHub required SHA-256 Git objects. A separate one-commit repository in local-kits/platinum-linux-public contains only README.md, RELEASE_NOTES.md, desktop.png, platinum.svg and release-key.pub. Its signed public tag of the same name points to e0bff2c2ac5a2776e012e9f0bf86eeef9dba4f74f9c25ae8191d37ccc7c2d00e and records the signed manifest digest. Never push the private tag or main branch.

Published the [GitHub prerelease](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.3) with eight assets. A clean anonymous clone verified the public tag and the pinned key. Anonymous release metadata confirmed prerelease status and all eight assets. Downloaded each with curl without credentials. tools/authenticate.py --tag verified the detached signature and compared every listed file with the private signed tag. The [downloaded packages passed the isolated smoke test](v1.0.0-rc.3/public-smoke.txt) including restoration and removal. This publication covers RC3 only. G84 and G85 still require the stable release review and approval.
