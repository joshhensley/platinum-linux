![Platinum for Xfce — a classic desktop by not joshing.](platinum.svg)

# Platinum for Linux

**1.0.0-rc.3 · Release candidate**  |  [Release notes](RELEASE_NOTES.md)  |  [Report an issue](https://github.com/joshhensley/platinum-linux/issues)

Platinum brings the look of Mac OS 9 to Xfce on X11. Striped title bars, pixel icons and a folding Control Strip sit alongside Thunar and your usual Linux applications. The desktop uses standard Xfce components and adds no resident Platinum service.

![Platinum desktop with two Thunar windows, the top menu panel and Control Strip](desktop.png)

## [Download 1.0.0-rc.3](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.3)

Use a spare user account. Activation replaces your panel and desktop settings until you restore them. Physical display and extended session testing are still pending.

You’ll need Xfce on X11, Xfwm4, Xfdesktop, Thunar, GTK 3, Python 3.11 or newer and PyGObject. The installer runs offline as your regular user. This repository distributes downloads only. GitHub’s automatic source archives do not contain the installer.

### Choose one package or the portable archive

| System | Package | Install after verification |
|---|---|---|
| Debian 13 · Ubuntu 24.04 | [DEB · all](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.3/platinum-setup_1.0.0-rc.3-1_all.deb) | `sudo apt install ./platinum-setup_1.0.0-rc.3-1_all.deb` |
| Fedora 44 | [RPM · noarch](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.3/platinum-setup-1.0.0-rc.3-1.noarch.rpm) | `sudo dnf install ./platinum-setup-1.0.0-rc.3-1.noarch.rpm` |
| Arch Linux | [pacman · any](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.3/platinum-setup-1.0.0rc3-1-any.pkg.tar.zst) | `sudo pacman -U ./platinum-setup-1.0.0rc3-1-any.pkg.tar.zst` |

These packages use your distro’s Python and GTK. They contain the same RC3 core, with no CPU-specific executables. Tests ran on x86-64. ARM64 is untested. Package managers may need network access for dependencies. The optional welcome artwork and sounds are in the separate session archive.

## Verify your download

Save the [public key](release-key.pub) as `release-key.pub` one directory above the downloads. Check its Ed25519 fingerprint with `ssh-keygen -lf ../release-key.pub` from the downloads directory. Confirm the fingerprint independently with the publisher.

```text
SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI
```

### Distro packages

Save **one** package with [PACKAGES-1.sha256](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.3/PACKAGES-1.sha256) and [its signature](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.3/PACKAGES-1.sha256.sig) in a new folder. Run these commands there.

```sh
printf 'platinum %s\n' "$(cat ../release-key.pub)" > ../allowed_signers
ssh-keygen -Y verify -f ../allowed_signers -I platinum -n file -s PACKAGES-1.sha256.sig < PACKAGES-1.sha256 &&
sha256sum --check --strict --ignore-missing PACKAGES-1.sha256
```

Require a good signature and an **OK** line for the exact package you chose. Stop on any error. The detached signature covers the checksum list. The packages have no embedded distro signatures. Keep your system’s normal signature policy.

1. Run the install command in the table. This adds setup tools without changing your desktop.
2. As your regular user, run `platinum-setup` for graphical setup or `platinum-theme preview` and `platinum-theme install` in a terminal.
3. Log out of Xfce. In a text console as the same user, run `platinum-theme activate`. Sign back in and open **Settings → Platinum Appearance** to change colors, wallpaper, fonts and profiles.

**Upgrading** · Restore an active profile outside Xfce before upgrading the package. Then run `platinum-theme upgrade --preview`, `platinum-theme upgrade` and `platinum-theme activate`. Review each step before continuing.

**Removing** · Outside Xfce, run `platinum-theme restore` if active, then `platinum-theme uninstall`. Do this for each user before removing `platinum-setup` with the package manager. The full guide is in `/usr/share/platinum-setup/README.md`.

### Portable archive

For a user-only install, download the two tar.gz archives, their two .sha256 files, the JSON inventory, RELEASE_NOTES.md, SHA256SUMS and SHA256SUMS.sig in a separate folder. The session archive is optional to install. Use all eight files for this verification.

```sh
printf 'platinum %s\n' "$(cat ../release-key.pub)" > ../allowed_signers
ssh-keygen -Y verify -f ../allowed_signers -I platinum -n file -s SHA256SUMS.sig < SHA256SUMS &&
sha256sum --check --strict SHA256SUMS
```

Continue only after a good signature and six OK results for 1.0.0-rc.3.

### Preview and install the portable archive

```sh
tar -xzf Platinum-1.0.0-rc.3.tar.gz
cd Platinum-1.0.0-rc.3
"./Platinum Setup" --check
python3 install.py preview
```

Read the enclosed README before upgrading an existing installation. For a fresh install, run `python3 install.py install`. Save your work and log out of Xfce. From a text console, return to the extracted directory as the same user and run `python3 install.py activate`. Sign in to Xfce to see the desktop.

**To undo**, log out of Xfce and run `python3 install.py restore` from the same directory. After successful restoration run `python3 install.py uninstall`.

## Support and credits

When reporting a problem, include the Platinum version, Linux distribution, Xfce version, display scaling and steps to reproduce. Remove personal information from screenshots and logs.

Made by [**not joshing.**](https://notjoshing.com/) · An independent project unaffiliated with Apple or Xfce. See NOTICES.md and fonts/README.md in the core archive for artwork, font credits and terms. Preserve the bundled notices.
