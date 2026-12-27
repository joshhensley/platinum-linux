![Platinum for Xfce by not joshing.](platinum.svg)

# Platinum for Xfce

A **Mac OS 9-inspired desktop for Linux** with striped title bars, beveled controls, classic icons, and a folding Control Strip.

**Xfce on X11** · **x86-64 packages** · **1× and 2× desktop layouts**

[Install](#install-platinum) · [Activate](#activate-platinum) · [Restore](#restore-your-desktop) · [Screenshots](#screenshots) · [Help](#help)

## Install Platinum

**Current prerelease · [1.0.0-rc.11](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.11)**

| Your distribution | Download |
| --- | --- |
| Debian, Ubuntu, or Xubuntu | [DEB for x86-64](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/platinum_1.0.0-rc.11-1_amd64.deb) |
| Fedora | [RPM for x86-64](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/platinum-1.0.0-rc.11-1.x86_64.rpm) |
| Arch Linux | [Arch package for x86-64](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/platinum-1.0.0rc11-1-x86_64.pkg.tar.zst) |

Open the downloaded file in your software installer and choose **Install**. On Ubuntu, right-click the DEB and choose **Open With → App Center**. On Arch, use your package manager’s local install option or run `sudo pacman -U ./platinum-1.0.0rc11-1-x86_64.pkg.tar.zst` from the download folder.

[Portable edition](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/Platinum-1.0.0-rc.11.tar.gz) · [Signed checksums and verification](VERIFY.md) · [Release notes](RELEASE_NOTES.md)

## Activate Platinum

1. Open **Settings Manager → Personal → Platinum**, or search for **Platinum** in the Xfce Applications menu.
2. Choose **Include classic menu and Control Strip** for the layout pictured below. Leave it unchecked to keep your panels.
3. Click **Apply Platinum**, then **Done**.

If you already use Platinum, open it again and choose **Classic Desktop…** to try the classic layout. After upgrading, sign out and back in so Thunar loads the updated extension.

## Restore your desktop

Open **Platinum** and choose **Restore Previous Settings** to bring back your previous appearance and panels. Choose **Restore My Panels** to bring back your panels and launchers while keeping the theme. Restore your settings before removing the package.

## Screenshots

![Platinum RC11 on Xfce with two Thunar windows, Mac OS Background, and the Control Strip](desktop.png)

Turn on **Show application menus in the top bar** from **Platinum → Customize… → Menu** in the classic layout. The bar follows the active Thunar window and mirrors its File, Edit, View, and Go menus. From the same page, **Use a classic file manager layout** gives new Thunar windows a simpler icon view. [Thunar’s Go menu at 2×](finder.png)

<details>
<summary>More screenshots</summary>

![Thunar's File menu and striped title bars at 800 by 600 in RC11](thunar-menu.png)

![Classic file action and document icons at 1× and 4×](icons.png)

![Platinum’s top-left menu symbol picker](menu.png)

</details>

**Make it yours.** In **Customize…**, choose a top-left menu symbol or switch between **Classic** and **Smooth** text rendering. On first activation, Platinum selects **Mac OS Background**. Find the rest of the wallpapers and patterns under **Settings → Desktop → Background**.

### Optional startup screens

RC11 includes a Platinum LightDM GTK Greeter and Plymouth splash. Both start disabled. Each can be enabled and restored separately on a compatible system. [Startup setup and rollback](STARTUP-CHECKLIST.md) · [Login preview](login.png) · [Boot preview](boot.png)

## Help

- **Can’t find Platinum?** Press **Alt+F3** and search for **Platinum** in Application Finder. If the downloaded package opens as an archive, use **Open With** to choose a local package installer.
- **See an old Platinum Appearance shortcut?** Open **Platinum** and choose **Switch to Platinum** if offered. If an earlier portable setup still manages your desktop, restore and remove it with its original setup before using the native package.
- **APT says the local file is unsandboxed?** If the install succeeded, you can continue. [Fix an APT permissions warning](VERIFY.md#apt-warns-about-an-unsandboxed-download)

[Report a problem](https://github.com/joshhensley/platinum-linux/issues) · [All releases](https://github.com/joshhensley/platinum-linux/releases)

### Credits

Made by **not joshing.** · Independent of Apple and Xfce. Full credits and notices are included in the downloads. [not joshing.](https://notjoshing.com/)

Icon artwork draws on [grassmunk’s NineIcons](https://github.com/grassmunk/Platinum9/tree/d3d2080c1a2d5772714d089d1dc1daeeb41db008/NineIcons), [Platinum9’s Apple bitmap](https://github.com/timnetworks/Platinum9/blob/f0b7214e00a72ca8c0b71a949f1268db90dc216a/NineIcons/menu/apple.png), and [Simple Icons](https://github.com/simple-icons/simple-icons/tree/13.21.0/icons).
