# RC6 · NineIcons for Xfce

27 December 2026 · [Goal](../../goals/RC6.md) · [Gallery](v1.0.0-rc.6/icons.png)

## Attribution and selection

The source is [grassmunk/Platinum9, NineIcons](https://github.com/grassmunk/Platinum9/tree/d3d2080c1a2d5772714d089d1dc1daeeb41db008/NineIcons). Individual image authors are unresolved where the repository supplies no credits. The timnetworks fork was reviewed for coverage. The 386 source PNGs are pinned in [SHA256SUMS](../../design/NineIcons/SHA256SUMS). The [mapping](../../design/NineIcons/map.json) lists their original relative paths and the desktop names they serve. Additional MIME aliases follow [shared-mime-info](https://gitlab.freedesktop.org/xdg/shared-mime-info) generic icon associations. The builds work offline.

855 icon names include 843 served by NineIcons and 12 by the previously shipped grid, list and viewer drawings. Multiple names can share a drawing. Broken upstream links were skipped. Regular files replace upstream links. Pixel-matched sizes use unchanged PNGs. Other sizes use nearest-neighbor scaling, including the 22px navigation arrows in the upstream 24px directory. The theme provides 16, 24, 32 and 48 logical pixels at 1× and 2×. Symbolic status indicators and missing device states retain system fallbacks so a static battery or speaker cannot mask a changing status.

Run tests/icons/test.py for GTK resolution, alias equality and source checks. Run tests/icons/contact.py for a 2× gallery. The Xfce fixture includes the 22 previously missing icon names.

## Release checks

- [GTK resolution](v1.0.0-rc.6/icons.txt) covered all 6,840 combinations. The [standard desktop](v1.0.0-rc.6/desktop.png), [standard log](v1.0.0-rc.6/standard.txt), [narrow](v1.0.0-rc.6/narrow.txt) and [double-density](v1.0.0-rc.6/double.txt) tests resolve 25 Xfce launcher names from the installed desktop files. See [reference scans](v1.0.0-rc.6/refinement.txt) and [typography](v1.0.0-rc.6/typography.txt).
- [Three idle logins](v1.0.0-rc.6/idle.csv) with all portable components and welcome enabled measured 97.966 MiB median PSS, 16 processes and no resident Python or Platinum helper. RC5 measured 92.055 MiB. This virtual desktop comparison does not isolate the source of the difference.
- [Native package previews](v1.0.0-rc.6/native-upgrades.txt) upgraded from public RC5 on Debian, Ubuntu, Fedora and Arch. [Active upgrades](v1.0.0-rc.6/active-upgrade.txt) kept the panel and custom accent on Debian and Ubuntu. The Arch test used the public package after the local revision 3 directory lacked an Arch build.
- The first portable upgrade dialog rendered the entire CLI plan, causing a GTK window-size warning and timeouts. The final archive summarizes the plan in the graphical confirmation. The CLI retains the detailed paths. The UI test now checks both dialog height and summary content.
- A test in the host temporary directory exceeded its storage quota. The next trial encountered the offline guard while a measurement desktop was running. Use a fresh private temporary directory with sufficient space and run offline installer tests separately from graphical sessions.

The bounded upgrade dialog passed on [Debian](v1.0.0-rc.6/debian.txt), [Ubuntu](v1.0.0-rc.6/ubuntu.txt) and [Fedora](v1.0.0-rc.6/fedora.txt). [Extracted smoke test](v1.0.0-rc.6/smoke.txt) · [12 archived upgrades](v1.0.0-rc.6/upgrade.txt) · [Qualification record](v1.0.0-rc.6/qualification.json).

No physical hardware, ARM64 or extended endurance result is claimed. Use the [physical checklist](../hardware-rc6.html) for follow-up.

## Signed candidate

The signed private tag v1.0.0-rc.6 points to cf2daa0. The separate downloads-only tag points to e1a0123. The environment changed during qualification and Podman could no longer create its user namespace. We retained the exact DEB, RPM and Arch packages tested in the upgrade matrix. [File comparisons](v1.0.0-rc.6/packages.txt) verified all 7,493 files in each against the signed portable release and tagged packaging inputs before signing the [native manifest](v1.0.0-rc.6/PACKAGES-1.sha256). A second native build was not performed.

The [switch check](v1.0.0-rc.6/switch.txt) invoked switch_from_setup in the extracted DEB for full RC3, RC5 and RC6 installations in disposable homes. An edited launcher blocked removal. Restoring its original contents allowed the switch and kept saved profiles.

## Publication

[GitHub prerelease](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.6) published with 13 assets. All anonymous downloads matched the signed files byte for byte. Both manifests verified. A clean HTTPS clone verified the public SSH tag at e1a0123 and the published notes matched the signed copy.
