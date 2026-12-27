# Platinum for Xfce · 1.0.0-rc.3

26 December 2026 · Third release candidate for Xfce on X11

## Changes

- The README features the new Platinum banner. About This Computer now credits **not joshing.** beside Close and Refresh.
- The installation guide explains how to verify signed downloads and which archives to extract.
- Upgrade directly from RC2, RC1, 0.9.0 and earlier supported builds. The installer retains selected components and saved appearance profiles.
- The candidate retains the RC2 accessibility labels and first-login wallpaper fix. The optional session pack still supplies the welcome artwork and sounds.

## Upgrading

Extract the verified core into a new directory. Back up personal settings, log out of Xfce and use the original account and XDG paths. Restore an active profile with `python3 install.py restore`. Run `python3 install.py upgrade --preview` before `python3 install.py upgrade`. Activate again with your preferred settings and matching session pack. For rollback, restore, uninstall and reinstall the previous package. See README.md inside the core for fresh installation and recovery.

## Known limitations

This candidate awaits physical display, accessibility and endurance qualification. X11 scaling is session-wide. Geneva 10px uses fallback glyphs for accented characters. Automatic wallpaper selection requires GDK 3 bindings. Review explicit monitor names after docking. See NOTICES.md in the core for credits and externally managed terms.

## Verification

Confirm the release key fingerprint independently. Verify SHA256SUMS.sig against SHA256SUMS before running `sha256sum --check --strict SHA256SUMS` with the six listed files in one directory. Stop on a failed check.
