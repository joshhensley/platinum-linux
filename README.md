![Platinum for Xfce — a classic desktop by not joshing.](platinum.svg)

# Platinum for Linux

**1.0.0-rc.3 · Release candidate**  |  [Release notes](RELEASE_NOTES.md)  |  [Report an issue](https://github.com/joshhensley/platinum-linux/issues)

Platinum brings the look of Mac OS 9 to Xfce on X11. Striped title bars, pixel icons and a folding Control Strip sit alongside Thunar and your usual Linux applications. The desktop uses standard Xfce components and adds no resident Platinum service.

![Platinum desktop with two Thunar windows, the top menu panel and Control Strip](desktop.png)

## [Download 1.0.0-rc.3](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.3)

Save the eight attached files in a new folder. The core includes the theme, fonts, desktop artwork and setup tools. The optional session package adds a welcome screen and sounds. Download both packages for the full verification below.

Use a spare user account. Activation replaces your panel and desktop settings until you restore them. Physical display and extended session testing are still pending.

You’ll need Xfce on X11, Xfwm4, Xfdesktop, Thunar, GTK 3, Python 3.11 or newer and PyGObject. The installer runs offline as your regular user. This repository distributes downloads only. GitHub’s automatic source archives do not contain the installer.

## Verify your download

Save the [public key](release-key.pub) as `release-key.pub` one directory above the downloads. Check its Ed25519 fingerprint with `ssh-keygen -lf ../release-key.pub` from the downloads directory. Confirm the fingerprint independently with the publisher.

```text
SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI
```

Use OpenSSH and GNU coreutils to check the signature and file contents.

```sh
printf 'platinum %s\n' "$(cat ../release-key.pub)" > ../allowed_signers
ssh-keygen -Y verify -f ../allowed_signers -I platinum -n file -s SHA256SUMS.sig < SHA256SUMS &&
sha256sum --check --strict SHA256SUMS
```

Continue only after a good signature and six OK results for 1.0.0-rc.3.

## Preview and install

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
