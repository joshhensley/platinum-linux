# Platinum help

[Install and activate](README.md#install-platinum) · [Restore](README.md#restore-your-desktop) · [Desktop tour](TOUR.md)

## Installation

Choose the package for **Xfce on X11** on an x86-64 computer. If it opens as an archive, right-click it and use **Open With** to choose your software installer. Wait for the installer to show **Installed**.

**Arch Linux** users can choose the local package in a graphical package manager or run this in the download folder.

```sh
sudo pacman -U ./platinum-1.0.0rc14-1-x86_64.pkg.tar.zst
```

The [portable edition](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.14/Platinum-1.0.0-rc.14.tar.gz) installs for one account. Extract it and open the included README before running **Platinum Setup**. Activating it from Xfce requires signing out and using a text console. Use one edition at a time.

[APT warns about an unsandboxed download](VERIFY.md#apt-warns-about-an-unsandboxed-download)

## Where is Platinum?

Open **Settings Manager** and look for the little computer under **Personal**. You can also type `plat` in the search box and press **Enter**.

![Platinum in Xfce Settings under Personal, between Panel and Window Manager](settings.png)

If it’s missing, press **Alt+F3** and search for **Platinum**. Check that your software installer lists the package as installed. Choosing icons or a window theme by hand applies only that part of the desktop.

If you see an older **Platinum Appearance** entry, open **Platinum** and choose **Switch to Platinum** if offered. If a portable installation manages your desktop, use its original Setup to restore and uninstall it first.

## Why is the classic layout unavailable?

Close Panel Preferences and make sure Xfce Panel is running with a saved layout. Reopen Platinum. You can apply the theme now and choose **Classic Desktop…** later. The classic layout needs a local panel folder.

## Upgrading or removing Platinum

Install the new package over the old one, then sign out and back in to reload the panel, icons and Thunar. Your settings stay in place. If you change display scale, [select your Apple symbol again](TOUR.md#menu-symbols) and click **Apply**.

If you interrupted a restore, reopen Platinum and follow the recovery prompt.

Before removing the package, [restore any login or boot artwork](STARTUP-CHECKLIST.md), then choose **Restore Previous Settings** in each account that uses Platinum. If you removed the package first, reinstall it to access Restore.

[Report a problem](https://github.com/joshhensley/platinum-linux/issues) with your distribution, Xfce version and the full message you saw.
