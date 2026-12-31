# RC5 · One graphical installation

27 December 2026 · Xfce on X11 · [Milestone](../../goals/RC5.md)

The native packages now use the portable edition's existing menu, panel definitions and Control Strip. New installations can select **Include classic menu and Control Strip**. Appearance-only activation preserves the existing panel layout. Existing RC4 users can choose **Classic Desktop… → Switch Layout** while keeping their accent and fonts. **Restore My Panels** switches only the layout. **Restore Previous Settings** restores panels and appearance.

## Recovery

Close Panel Preferences before switching. Platinum asks Xfce Panel to exit and restarts it after changing settings. The original typed panel properties are recorded in the account's state directory in platinum-theme/native-panels.json. The original launcher folder moves into a private .platinum-panel-* directory beside the panel folder. The active layout uses separate launchers. On restoration, the classic folder is retained there to preserve any edits. The original folder moves back. No new background process is installed.

If interrupted, open Platinum again from Application Finder (Alt+F3) and choose **Restore Previous Settings**. Restore before removing the package. If removed early, reinstall the same package to reach recovery. Preserve the state directory and panel backup. Linked panel directories are unsupported.

## Verification

Built unsigned native previews using tools/packages.py. Ran tests/packages/run and tests/packages/arch with RC4 revision 2 followed by RC5. [Native upgrades](v1.0.0-rc.5/native-upgrades.txt) cover offline Debian and Ubuntu APT, Fedora RPM and an isolated Arch pacman root with prepared dependencies. The tests launch a real Xfce panel with a 43-pixel layout, preserve a personal launcher, exercise both restore paths and inject a write failure. The Arch fixture opens About from the menu, folds and unfolds the strip, and drives the new choices using Tab and Space with external AT-SPI readback.

The portable archive passed [11 direct upgrades](v1.0.0-rc.5/upgrade.txt), [rollback](v1.0.0-rc.5/recovery.txt), [extracted smoke](v1.0.0-rc.5/smoke.txt), [reference comparisons](v1.0.0-rc.5/refinement.txt), [keyboard](v1.0.0-rc.5/accessibility.txt), [AT-SPI](v1.0.0-rc.5/atspi-dialog.txt) and [typography](v1.0.0-rc.5/typography.txt). The first historical upgrade run hit a temporary storage quota. The full run passed with a workspace temporary directory.

The [hardware report](../hardware-rc5.html) passed offline form export in Chromium with all 17 rows. Virtual x86-64 results do not establish ARM64 compatibility, physical display behavior or screen reader speech. Endurance remains deferred.

Three isolated full portable logins with extensions and welcome enabled measured [92.055 MiB median PSS](v1.0.0-rc.5/idle.csv) versus 112.765 MiB clean. No resident Platinum helper was sampled. [Verified archive and evidence digests](v1.0.0-rc.5/qualification.json).

## Native upgrade with an active desktop

Ran [the active-upgrade fixture](../../tests/packages/active-upgrade) as a second check using network-disabled disposable images for Debian and Ubuntu. Mount the RC4 revision 2 packages at /old, RC5 at /new, tests/packages at /checks and a tmpfs at /home. Run bash /checks/active-upgrade. Xfce stayed open while dpkg upgraded the files. Both [runs](v1.0.0-rc.5/active-upgrade.txt) kept the Plum accent and byte-identical appearance backup, activated the classic layout and returned to the 39-pixel panel and original Adwaita theme.

The first final package check completed the keyboard actions but timed out waiting five seconds for the test window manager to exit. Signing stopped. The harness now waits for the replacement panel to release its bus name before ending the isolated window manager and allows 15 seconds for exit. No package bytes changed.

## Signed prerelease

The full repeat [package checks](v1.0.0-rc.5/packages.txt) passed. Both builds from private signed tag v1.0.0-rc.5 at a0ad495 matched byte for byte. The [public prerelease](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.5) uses a separate downloads-only Git tag at 06fab53. The public tag and both manifests verified with the pinned SSH key. Anonymous retrieval matched all 13 assets. A clean HTTPS clone verified the public tag and all relative file and release asset links. Extraction matched 1,606 files in each native package against the signed portable inputs and package templates, with a single Settings entry. [Package hashes](v1.0.0-rc.5/PACKAGES-1.sha256) · [Signature](v1.0.0-rc.5/PACKAGES-1.sha256.sig).

## Three-session native package check

The [relogin results](v1.0.0-rc.5/relogin.txt) cover the anonymous public downloads after signature verification. Ran the [container fixture](../../tests/packages/relogin) and [session assertions](../../tests/packages/relogin.py) on the Debian, Ubuntu and Fedora images. Each uses a fresh non-root home, then keeps that home across three separate Xvfb servers, D-Bus sessions and xfce4-session processes. The starting panel uses a personal launcher at ID 25, which the Control Strip also uses. On the second login the wallpaper pixel check passed and the strip folded and unfolded. After full restore and a third login, the original appearance and launcher contents matched, with no active receipts. Package removal passed. This measures session persistence, not physical reboot or suspend behavior.

From the checkout with the prepared offline test images and verified packages in PACKAGES, repeat with

~~~sh
for distro in debian ubuntu fedora; do
    timeout 115 podman run --rm --network=none --pull=never --tmpfs /home \
        -v "$PACKAGES:/packages:ro" -v "$PWD/tests/packages:/checks:ro" \
        "localhost/platinum-test:$distro" bash /checks/relogin "$distro" || exit 1
done
~~~

## Local package revision 2 · Launcher conflict

A user reported seeing only Platinum Appearance and a request to activate first. The public RC5 DEB contains /usr/bin/platinum. Its installation status on the affected machine remains unknown. In a disposable Debian account, installing RC3's per-user files before installing the public RC5 DEB caused Gio to resolve platinum-appearance.desktop to the home directory. The old launcher cannot apply the native desktop. Selecting individual themes in Xfce does not create the native activation receipt.

The private packaging tag v1.0.0-rc.5-pkg.2 uses com.notjoshing.Platinum.desktop for the Settings entry and the native panel references. Open **Platinum** from Settings Manager. If prompted, **Switch to Platinum** removes the verified inactive copy before activation. Saved appearance profiles are preserved. Active or interrupted portable installations require the original recovery tool. Modified files prevent switching. Manual Xfce selections are the starting point for subsequent restoration.

The [coexistence fixture](../../tests/packages/shadow) creates the old local shortcut using RC3 Setup and repeats with RC5 portable files. It checks both desktop identifiers, cancellation, active profile refusal, edit protection, explicit switching, profile retention and restoration of a manually selected theme. These checks reproduce the launcher collision independently of the user's machine.

[Local revision 2 checks](v1.0.0-rc.5/package-repair.txt) passed for two identical builds, isolated installation and removal, Debian upgrade from revision 1, and the Debian and Ubuntu coexistence scenarios. The [checksum list](v1.0.0-rc.5/PACKAGES-2.sha256) and its signature verified. This revision has not been published.

## Local package revision 3 · Optional Setup components

The affected Ubuntu 26.04 machine reported no installed package after GDebi closed. App Center installed revision 1, then revision 2 exposed the separate launcher. Switching reached the component and receipt check. The exact component selection remains unconfirmed.

Revision 3 accepts verified inactive Setup copies that include GTK 4 or Qt. Switching removes those managed per-user files with the rest of the old copy. Unknown file lists still block removal and now report the release and selected components. The coexistence test includes a full installation and a deliberately altered receipt.
