# RC8 · Visual fidelity and the menu bar

[Goal](../../goals/RC8.md) · [Visual comparisons](RC8-visual.md) · [Icon coverage](RC8-density.md) · [Menu checks](RC8-menus.md) · [Application compatibility](RC8-apps.md)

## G87 · Panel

The earlier 1× panel ended in #9B9B9B. The new GTK border image supplies the black edge at y=19 below the #999999 shadow. The other rows retain the white highlight and #DDDDDD surface in the [Mac OS 9.0 sample](../reference.md). Giving each menu SVG a 32px intrinsic size while keeping a 16-unit grid lets Xfce request both densities. The computer previously remained 12 physical pixels wide at 2×.

Run tests/xfce/preview with tests/panel/geometry.py at 1280x800 1 and 2560x1600 2. The [live scans](v1.0.0-rc.8/panel.txt) check the bar height, all 20 logical rows and launcher width. The [narrow desktop test](v1.0.0-rc.8/refinement.txt) separately checks nine reference lines through active and inactive decorations and menu items.

## G86–G89 · Sharpness

[Source comparison](RC8-sharpness.md) · [1× desktop](v1.0.0-rc.8/desktop-1.png) · [2× desktop](v1.0.0-rc.8/desktop-2.png)

The two desktop captures came from tests/regression/menubar.py in tests/xfce/preview using 1280×800 at 1× and 2560×1600 at 2×. The [login launcher](v1.0.0-rc.8/livebar-1.txt) and [double-density run](v1.0.0-rc.8/livebar-2.txt) used the installed preferences and Gio desktop entry. Both checked that disabling the mirror removed its autostart file and released its bus name. tests/icons/menu.py compares the live Apple glyph against the source PNG at all 123 and 492 foreground pixels respectively.

## G94–G95 · Compatibility and performance

All [14 portable upgrade paths](v1.0.0-rc.8/upgrade.txt) passed tests/installer/history.py, including direct RC7 upgrades. Enabling top menus leaves the local menus intact. Xournal++ opened a document chooser, while Thunar retained its dynamic commands in the window. The Qt fixture retained its local shortcut and command during a panel outage. Some apps exposed only a subset of commands. See the app and menu reports above for the observed GTK and GDK diagnostics.

The optional helper accounted for about 25.3 MiB proportional set size in a short isolated measurement. This is separate from the default desktop budget. The helper is absent unless enabled. The clean login test uses tests/performance/measure.py and records the default profile at 96 dpi. Preliminary runs before the 48px addition and the overlapping desktop test were excluded. Physical desktops, mixed-density monitors, ARM64 and extended endurance remain outside this candidate’s verification.

Default desktop median PSS was 97.245 MiB over [three 120-second logins](v1.0.0-rc.8/idle.csv) with 16 processes. The [qualification record](v1.0.0-rc.8/qualification.json) binds the evidence to the release archives.

## G96 · Signed public prerelease

The source tag v1.0.0-rc.8 points to f3d50ce. The downloads-only repository has a separate signed tag at 974a12b. All 13 public assets were downloaded and compared byte for byte. A fresh clone verified the public tag, release notes and desktop screenshot. Both [portable](v1.0.0-rc.8/SHA256SUMS) and [native](v1.0.0-rc.8/PACKAGES-1.sha256) signature checks passed.

Two package builds were identical. [Native checks](v1.0.0-rc.8/packages.txt) cover 7,883 matching files per format, RC7 upgrades and removal on Debian 13, Ubuntu 24.04, Fedora 44 and Arch. The tests used disposable Bubblewrap overlays and the distribution package managers on x86-64. Ubuntu and Debian overlays included AT-SPI packages checked against their APT metadata. The Arch checks included keyboard interaction and panel recovery.
