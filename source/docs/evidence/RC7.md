# RC7 · Appearance and wallpapers

27 December 2026 · [Milestone](../../goals/RC7.md)

## Menu

[Chooser](v1.0.0-rc.7/menu.png) · [Enlarged live panel crops](v1.0.0-rc.7/panel.png) · [Pixel checks](v1.0.0-rc.7/marks.txt)

The [12×15 rainbow bitmap](../../design/menu/apple.png) comes from [timnetworks/Platinum9](https://github.com/timnetworks/Platinum9/blob/f0b7214e00a72ca8c0b71a949f1268db90dc216a/NineIcons/menu/apple.png), SHA-256 184008e6d07337d01322876da3e0281eb41452615be71a771564a3c989b1dee9. The artist is unconfirmed. All 123 opaque pixels match the live 1× panel capture. The black silhouette shares its mask. This verifies the reference bitmap, not the provenance of an original Mac ROM.

The [pixel grids](../../design/menu/distro.json) adapt SUSE, Ubuntu, Red Hat, Debian, Arch Linux, Fedora, Linux Mint and Gentoo from [Simple Icons 13.21.0](https://github.com/simple-icons/simple-icons/tree/13.21.0/icons). Masks were sampled on a 16px grid, then adjusted for small details. Colors use the [reference palette](https://github.com/simple-icons/simple-icons/blob/13.21.0/_data/simple-icons.json) with SUSE green and light and dark edge accents. Black variants retain each silhouette. The offline [generator](../../tools/menu_symbols.py) emits SVG runs with hard edges. [Notices](../../NOTICES.md) cover the marks.

The selector checks the classic plugin type, desktop menu file and previous icon before writing. It leaves the original computer selected for new classic layouts. The control changes the current panel, independently of exported profiles. Restoring and reapplying the panel creates a fresh layout.

## Text rendering

[Fonts page](v1.0.0-rc.7/fonts.png) · [Raster comparison](v1.0.0-rc.7/rendering.txt) · [GTK tests](v1.0.0-rc.7/typography.txt)

At 96 dpi Classic changed the bundled Charcoal sample at 12 physical px. It preserved 24px output. For Geneva 10px, forcing full hinting and disabling antialiasing gave identical sample pixels at 10 and 20px. Geneva therefore retains its existing rendering. The Fonts page and selection are account-specific. Smooth removes the managed Fontconfig entry, so existing desktop smoothing settings apply. Reopen apps or sign in again for cached font settings.

## Wallpapers

Xfce [discovers image folders](https://github.com/xfce-mirror/xfdesktop/blob/master/settings/xfdesktop-background-settings.c) directly under backgrounds and backgrounds/xfce. The native packages add nine relative links to the latter. First activation sets Mac OS Background on the primary display at workspace 1, pauses cycling there and selects workspace 1 when shared workspace mode is enabled. Restore uses the previous typed values. Changing an icon or text option does not reapply the whole layout.

## Qualification

[Release checks](v1.0.0-rc.7/qualification.json) cover isolated Xfce sessions, display sizes and restore. Median desktop PSS was 96.918 MiB over three 120-second runs. Physical hardware, ARM64 and endurance testing remain outstanding.

## Published prerelease

Signed source tag v1.0.0-rc.7 at e415c3b and separate downloads-only public tag at ad1f510. All 13 downloads matched the local files byte for byte. A fresh clone verified the public signature and notes. Both [portable](v1.0.0-rc.7/SHA256SUMS) and [native](v1.0.0-rc.7/PACKAGES-1.sha256) manifests passed signature checks.

Two native builds matched exactly. [Package checks](v1.0.0-rc.7/packages.txt) used isolated Bubblewrap environments on x86-64 with cached distribution images because Podman could not map user IDs. Debian, Ubuntu and Fedora passed RC6 upgrades and removal. Arch also passed keyboard navigation and restore.
