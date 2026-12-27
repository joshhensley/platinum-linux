# Platinum for Xfce · 1.0.0-rc.8

27 December 2026

## Changes

**Try a Mac-style menu bar.** With the classic layout active, open **Platinum → Customize… → Menu**, select **Show application menus in the top bar** and click **Apply**. Click the desktop for File, Edit, View, Special, Window and Help. Use Window to switch between open windows.

**Sharper at 1× and 2×.** The top bar has a black lower edge, and its symbols now fill the same space at both scales. Window titles, selected menu rows, scrollbars and default buttons follow measurements from Mac OS 9. The icon set covers 900 names. Native 48px folder and document artwork now serves 156 of them.

## Upgrading

Install the update for your distribution. Your current layout stays in place. Sign out and back in to refresh cached artwork. The menu bar is optional and starts off. Uncheck the same box to turn it off.

## Known limitations

Application menus are experimental on Xfce with X11. Platinum uses the desktop accessibility interface to mirror exposed commands and leaves local menus available. Xournal++ supports this. Thunar builds its menus on demand, so use File and Edit inside its window. Apps without accessible commands show a window switcher instead. The mirror only runs when enabled and needs AT-SPI and libwnck.

The tested scales are 1× and 2×. Mixed-density displays and physical hardware still need testing. Restore your settings before uninstalling.

## Verification

Signed checksums accompany both editions. See [Download verification](VERIFY.md).
