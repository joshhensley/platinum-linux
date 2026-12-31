![Platinum for Xfce by not joshing.](platinum.svg)

# Platinum for Xfce

Bring the look of **Mac OS 9** to Linux, from the striped title bars and classic icons to the folding Control Strip.

[**Install**](#install-platinum) · [Activate](#activate-platinum) · [Restore](#restore-your-desktop) · [Screenshots](#screenshots) · [Help](HELP.md) · [Source and build instructions](#development)

## Install Platinum

For **Xfce on X11** · x86-64 · [1.0 release candidate 14](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.14)

| Distribution | Download |
| --- | --- |
| Debian, Ubuntu, Xubuntu | [DEB](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.14/platinum_1.0.0-rc.14-1_amd64.deb) |
| Fedora | [RPM](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.14/platinum-1.0.0-rc.14-1.x86_64.rpm) |
| Arch Linux | [Arch package](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.14/platinum-1.0.0rc14-1-x86_64.pkg.tar.zst) |

Open the download in your software installer and choose **Install**. On Ubuntu, right-click the DEB and choose **Open With → App Center**. [Arch and other install options](HELP.md#installation)

**Upgrading?** Install over your current package, then sign out and back in. Your choices stay in place.

## Activate Platinum

1. Open **Settings Manager → Personal → Platinum**.
2. To add the classic layout, check **Include classic menu and Control Strip**. Leave it unchecked to keep your panels.
3. Click **Apply Platinum**, then **Done**.

Reopen **Platinum** and choose **Customize…** to change wallpapers, fonts and [menu symbols](TOUR.md#menu-symbols).

## Restore your desktop

Open **Platinum → Restore Previous Settings** before uninstalling. To keep the theme and bring back just your panels and launchers, choose **Restore My Panels**.

## Screenshots

![Platinum on Xfce with two Thunar windows, the classic menu bar and Control Strip](desktop.png)

To put Thunar’s menus in the classic menu bar, open **Platinum → Customize… → Menu**, check **Show application menus in the top bar** and click **Apply**.

[Icon gallery and desktop tour](TOUR.md) · [Login and boot screens](STARTUP-CHECKLIST.md) · [Verify a download](VERIFY.md) · [Release notes](RELEASE_NOTES.md)

RC14 is the final planned candidate before 1.0. [Help test it on your Xfce desktop](TESTING.md).

Made by [not joshing.](https://notjoshing.com/) · [Credits](TOUR.md#credits) · [Report a problem](https://github.com/joshhensley/platinum-linux/issues)

## Development

The [development tree](source/README.md) contains the theme, installer, asset generators, packaging tools and tests. Start with GNU Make, Python 3.11 or later and Pycairo.

```sh
cd source
make check
```

See the [build guide](source/docs/build.md) for additional test dependencies and [notices](source/NOTICES.md) for credits and licensing terms. Release downloads, signatures and historical archives stay on the [releases page](https://github.com/joshhensley/platinum-linux/releases). For historical upgrade tests set `PLATINUM_FIXTURES` to the directory holding the original archives. The expected checksums are in `source/dist/`. Maintainer signing instructions refer to the original release workspace.
