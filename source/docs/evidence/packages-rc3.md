# RC3 · Package revision 1

26 December 2026 · [Release inputs](RC3.md) · [Repeatable packaging procedure](../releases.md#native-packages-for-rc3-and-every-subsequent-release)

Built from the eight authenticated portable RC3 files with make packages. Repeated builds matched byte for byte. make sign-packages ran the isolated checks and signed the [three checksums](v1.0.0-rc.3/PACKAGES-1.sha256) using the existing SSH identity. Existing RC3 tag and portable files were unchanged.

| Package | x86-64 test | Scope |
|---|---|---|
| DEB all | Debian 13 and Ubuntu 24.04 | dpkg installation and removal in disposable X11 containers |
| RPM noarch | Fedora 44 | rpm installation and removal in a disposable X11 container |
| Arch any | Arch Xfce fixture | pacman temporary database and root, G03 runtime, no dependency solving |

The preliminary packages duplicated the Appearance entry. The final set uses the theme's existing per-user desktop file exclusively. After a missing xwininfo utility on Fedora, the test switched to launching via Gio and checking the window title with Xlib. All four runs passed the Setup dependency check, preview, user installation, status, activation, Settings launch, restore, uninstall and package removal. [Test excerpts](v1.0.0-rc.3/packages.txt) cover the final builds. The Arch fixture supplied dependencies, and all distro tests used virtual X11. ARM64 and physical desktops remain untested.

Published the five additional assets to the existing RC3 prerelease and updated the separate public README at signed commit 60376d7. A fresh anonymous clone verified that commit. Downloaded every package link plus the package manifest and detached signature without credentials. All bytes matched the tested set. OpenSSH and GNU sha256sum validated all three files. tests/packages/contents.py compared all 1,631 core files per package with the signed release and checked both command wrappers. No ongoing service or system-wide installer menu entry was added.
