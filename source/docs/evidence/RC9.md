# RC9 · Thunar and application menus

[Milestone and acceptance checks](../../goals/RC9.md)

RC8 uses AT-SPI to mirror menu commands. Thunar constructs its command lists when a submenu opens, so inspection before opening the submenu can miss the commands. The RC9 release gate requires working commands on the focused folder window and local access during panel failure.

- [Thunar command and provider tests](RC9-thunar.md)
- [Finder layout and settings restoration](RC9-finder.md)

The Arch X11 fixture passed File, Edit, View and Go commands with the existing spacer layout at 1× and 2×. Initial Debian, Ubuntu and Fedora staging tests failed while exposing the first menu heading through the new native slot. Package qualification remains open while the slot is verified.

[Application compatibility](RC9-apps.md) covers GTK, Qt, browsers and Writer. The provider selection checks for the focused Thunar window first, then uses the accessibility mirror for apps that expose conventional menus. The switcher stays available when an app exposes neither. The standard D-Bus exporter remains a compatibility path to investigate.

The native Thunar command suite now runs in a separate Xfce session before the package preference suite. This keeps other test dialogs from intercepting input. Debian 13, Ubuntu 24.04 and Fedora 44 all passed File, Edit, View and Go, switching between Thunar windows and local and mirrored access before and after panel restart. The Arch fixture also passed the native sequence at 1× and 2×. Package logs preserve the installed Thunar version.

The [native panel and memory report](RC9-panel.md) includes the switcher, panel restart and paired optional-menu samples. At 1× the full native fixture rose from 121.230 MiB median PSS to 147.576 MiB when enabled, an increase of 26.346 MiB. The 10 MiB target remains open. Both 10-second idle windows recorded zero CPU ticks. The menu option starts off.

The portable default-session median was 96.958 MiB PSS across three 120-second Xfce logins. See [memory results](v1.0.0-rc.9/idle.csv).

## Signed public prerelease

The signed source tag points to 3982fe2. The separate downloads-only tag points to 74d0e31. All 13 files matched the local builds after public download. The public tag, both checksum manifests, the notes and the screenshot verified.

Two x86-64 builds matched byte for byte across DEB, RPM and Arch. The [package results](v1.0.0-rc.9/packages.txt) cover 7,891 expected files per format, RC8 upgrades, settings restoration and removal. The [final Thunar tests](v1.0.0-rc.9/final-gate) passed on Debian 13, Ubuntu 24.04, Fedora 44 and Arch using the release builds in Xfce on X11. The tests used disposable Bubblewrap fixtures. Physical desktop, mixed-DPI and ARM64 testing remain outside this candidate’s verification.
