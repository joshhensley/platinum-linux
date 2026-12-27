![Platinum for Xfce by not joshing.](platinum.svg)

# Platinum for Xfce

Classic Mac OS window borders, icons, fonts and desktop pictures for **Xfce on X11**. Add the classic menu and folding Control Strip, or keep your own panels.

## Download Platinum · 1.0 RC11

**[Debian, Ubuntu or Xubuntu (.deb)](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/platinum_1.0.0-rc.11-1_amd64.deb)**  ·  [Fedora (.rpm)](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/platinum-1.0.0-rc.11-1.x86_64.rpm)  ·  [Arch Linux (.pkg.tar.zst)](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/platinum-1.0.0rc11-1-x86_64.pkg.tar.zst)

1. **Install** — On Ubuntu, right-click the .deb and select **Open With → App Center**. On other distributions, use your software installer. Click **Install** and wait for it to finish.
2. **Open Platinum** — Open the Xfce Applications menu and search for **Platinum**. You can also open **Settings Manager → Personal → Platinum**.
3. **Choose your layout** — Check **Include classic menu and Control Strip** for the desktop pictured below. Leave it unchecked to keep your panels.
4. **Apply** — Click **Apply Platinum**, then **Done**.

**Upgrading from RC10?** Install the update and sign out and back in to refresh cached artwork. The optional menu bar starts off.

![Platinum desktop with classic menu and Control Strip](desktop.png)

The classic layout saves your panels and launchers before switching. To bring them back and keep the theme, choose **Restore My Panels**. Choose **Restore Previous Settings** before uninstalling to bring back the whole desktop.

### Bring menus to the top bar

Open **Platinum → Customize… → Menu** in the classic layout. Check **Show application menus in the top bar** and click **Apply**. Click the desktop to get File, Edit, View, Special, Window and Help. Use Window to switch apps.

![Thunar’s Go menu open beneath the continuous 2× panel](finder.png)

The x86-64 packages connect File, Edit, View and Go to the active Thunar window. Sign out and back in after upgrading so Thunar loads the extension. Choose **Use a classic file manager layout** on the same page for an icon view with fewer controls. Open a new Thunar window to see the layout. Local menus are available during a panel restart.

### Higher-density artwork

Document and file action icons use clearer shapes at small sizes. Platinum includes four icon densities through 4×, plus 72px and 96px cursor images. The desktop layout supports 1× and 2×.

### Optional login and boot artwork

RC11 adds a Platinum backdrop for LightDM GTK Greeter and a welcome card for Plymouth. Enable each extra separately on a compatible setup. The desktop package leaves both disabled by default. [Test and roll back startup artwork](STARTUP-CHECKLIST.md)

![Platinum LightDM greeter in a Debian Xfce VM](login.png)

### Make it yours

**Menu symbol** · With the classic layout enabled, open **Platinum → Customize… → Menu**. Keep the computer, choose the rainbow or black Apple, or pick a color or black emblem for SUSE, Ubuntu, Red Hat, Debian, Arch Linux, Fedora, Linux Mint or Gentoo. Click **Apply** to see it in your panel.

![The Menu tab with all 18 optional symbols and the original computer](menu.png)

**Text rendering** · In **Customize… → Fonts**, Classic sharpens Charcoal at 12 pixels. Smooth uses your system settings. New activations default to Classic. Click **Apply**, then sign out and back in to refresh all apps. Other fonts and larger sizes keep their existing rendering.

**Wallpapers** · In **Settings → Desktop → Background**, select the Xfce folder for the three pictures and six patterns. Mac OS Background is the default on first activation.

### Icons

Platinum uses [NineIcons from grassmunk’s Platinum9](https://github.com/grassmunk/Platinum9/tree/d3d2080c1a2d5772714d089d1dc1daeeb41db008/NineIcons). The theme covers 902 icon names, including Xfce Settings Manager, Thunar and common file types. The 24px size fits compact toolbars. The icon theme provides 1× through 4× artwork.

![Documents and common file actions at 1× and 4×](icons.png)

### Need help?

**Seeing Platinum Appearance?** Open **Platinum** instead. Choose **Switch to Platinum** to remove a verified inactive Setup copy and its old shortcut. Your saved profiles stay in place. If Setup is still managing your desktop, restore it in Setup first.

**Installed the old RC3 package?** If you installed `platinum-setup` and nothing appeared, install the new package above. On Debian and Ubuntu, you can remove the old setup tool afterward. If you already applied a portable installation, restore and remove it first.

**Can’t find Platinum?** Press **Alt+F3** to open Xfce’s Application Finder and search for **Platinum**. If your package installer opened an archive instead, right-click the downloaded file and select **Open With** to choose a software installer that supports local packages. Some distributions require a separate package installer.

**Prefer to choose individual parts?** Use **Settings → Appearance → Style** for the theme, **Appearance → Icons** for icons and **Window Manager → Style** for borders. Select **Platinum** in each.

### Portable edition

The [portable archive](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.11/Platinum-1.0.0-rc.11.tar.gz) is available for manual installations and existing portable users. The regular packages include the classic layout. Use one edition per account.

[Release notes](RELEASE_NOTES.md) · [Verify a download](VERIFY.md) · [Report an issue](https://github.com/joshhensley/platinum-linux/issues)

Menu artwork uses [Platinum9’s Apple bitmap](https://github.com/timnetworks/Platinum9/blob/f0b7214e00a72ca8c0b71a949f1268db90dc216a/NineIcons/menu/apple.png) and custom pixel adaptations of [Simple Icons](https://github.com/simple-icons/simple-icons/tree/13.21.0/icons). All marks belong to their respective owners.

Made by [**not joshing.**](https://notjoshing.com/) · Independent of Apple and Xfce. Credits and notices are included in the downloads.
