# RC4 · Native installation

26 December 2026 · Local qualification for Xfce on X11. No package repository or public upload.

## Installation

The package **platinum** provides the system theme, window borders, cursors, icons, wallpapers, six active font faces, the complete offline font library and one Settings entry. The native edition preserves Thunar navigation and the panel layout. The portable archive remains the full desktop edition. Restore each user's appearance before removing the system package. If it was removed first, reinstall it and select **Restore Previous Settings**. The saved settings live in the user's state directory.

The [build procedure](../releases.md) covers package names, prerelease ordering, signing and future repository delivery. The [verification guide](../../VERIFY.md) covers APT and checksums.

## Tests

On x86-64, built two unsigned revisions of RC4 with `python tools/packages.py OUTPUT --revision N`. Ran `bash tests/packages/run REV1 REV2` and `bash tests/packages/arch REV1 XFCE_ROOT REV2` for [package upgrades](v1.0.0-rc.4/upgrade-packages.txt). The optional second package directory exercises an upgrade before the user session. Arch uses an isolated pacman database and a prepared dependency overlay. Debian, Ubuntu and Fedora use offline containers. No native ARM64 run or physical display test.

The GTK fixture opens the Settings entry, exercises the Apply and Restore buttons, saves an accent, checks repeated activation and injects a write failure. Xfconf reported PropertyNotFound when rollback reset a property never written. Restoration now checks existence first. The fixture checks the original theme, panel size and Thunar view.

Portable checks include [ten prior versions](v1.0.0-rc.4/upgrade.txt), [extracted archive](v1.0.0-rc.4/smoke.txt), [typography](v1.0.0-rc.4/typography.txt), [keyboard access](v1.0.0-rc.4/accessibility.txt), [AT-SPI](v1.0.0-rc.4/atspi-dialog.txt) and [reference comparisons](v1.0.0-rc.4/refinement.txt). The short idle runs measure the full portable desktop with extensions and welcome enabled. Endurance remains deferred.

## Research credits

Reviewed 26 December 2026. Microsoft's [VS Code for Linux](https://code.visualstudio.com/docs/setup/linux) informed the separation of direct downloads and package feeds. Mozilla's [Firefox 140 release notes](https://www.mozilla.org/en-US/firefox/140.0/releasenotes/) informed the shorter change summary. The Xfce project's [Appearance guide](https://docs.xfce.org/xfce/xfce4-settings/appearance) informed the Settings placement. These references supplied design guidance only.

The [native preview results](v1.0.0-rc.4/preview.txt) include live GTK theme, icon and font checks through xfsettingsd. APT installed a mode 0644 local file under a fresh 0755 temporary directory without a sandbox notice in either Debian or Ubuntu. Private download folders can still cause this notice. No change to user permissions is required.

Implementation spans packaging/, tools/native_stage.py, tools/packages.py, tools/package_signatures.py, install.py, payload/platinum/appearance.py and tests/packages/. The portable installer and native preferences share the appearance settings definitions. Packaging templates are checked against the signed Git tag before a release build.

Three virtual logins with `python tests/performance/repeat.py --extensions --welcome --runs 3 XFCE_ROOT OUT` measured [93.412 MiB median PSS](v1.0.0-rc.4/idle.csv) against the 112.765 MiB clean fixture. No resident Platinum helper was detected. This comparison applies to the isolated full desktop only. [Recorded checks and archive digests](v1.0.0-rc.4/qualification.json).

## Signed local build

Tag `v1.0.0-rc.4` at `940d017` passed `make qualify` and SSH verification. Two independent builds produced byte-identical DEB, RPM and Arch packages. [Final package tests](v1.0.0-rc.4/packages.txt) passed against the tag. [Revision 1 checksums](v1.0.0-rc.4/PACKAGES-1.sha256) and their [SSH signature](v1.0.0-rc.4/PACKAGES-1.sha256.sig) verified. Local artifacts are in `local-kits/packages-rc4` and `local-kits/portable-rc4`. Revision 1 stayed local and is superseded by revision 2.

## Public RC4 · 27 December 2026

Published the [downloads-only prerelease](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.4) from the separate public checkout at 9ed1698. The signed v1.0.0-rc.4 public tag records both manifest digests. Anonymous retrieval of all 13 assets matched the local files byte for byte. The portable archives retain their original RC4 signatures. The native packages use [revision 2](v1.0.0-rc.4/PACKAGES-2.sha256) from signed private tag v1.0.0-rc.4-pkg.2 at d98ac88. Two independent builds matched. No distro repository listing.

Correction to revision 1 results: the original fixture verified saved values but missed a background xfsettingsd crash when clearing a previously absent xfwm4 button_layout. Reproduced by restoring individual properties. Revision 2 leaves an absent layout alone and uses the Xfwm default for older receipts with a missing layout. [Updated checks](v1.0.0-rc.4/packages-2.txt) verify process survival and the restored theme through a new GTK client. They also reproduce the missing RC3 menu entry on Debian and Ubuntu, install the new package alongside it, remove the old setup tool and exercise Cancel, Apply, Done, Customize and Restore. The Arch overlay checks both menus using Garcon. These tests use virtual X11 sessions and local package managers. They do not automate a graphical software store or test physical hardware.
