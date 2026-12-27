# Platinum for Xfce · 1.0.0-rc.9

## Changes

**Thunar menus in the top bar.** With the classic layout active, open **Platinum → Customize… → Menu**, select **Show application menus in the top bar** and click **Apply**. The native package connects the top bar to the active Thunar window and builds File, Edit, View and Go from its actual commands.

**Classic file manager layout.** On the same page, choose **Use a classic file manager layout**. Open a new Thunar window for the simplified icon view and folder title. Clear the option to restore your previous settings.

## Upgrading

Install the update for your distribution and sign out and back in so Thunar loads the new extension. You can keep an existing classic panel layout or restore your panels and apply **Classic Desktop…** again to add the native menu slot and app-name switcher.

## Known limitations

The Thunar bridge and native panel modules are included in the x86-64 packages for Xfce on X11. The portable edition retains the accessibility-based menu mirror. App coverage depends on the commands each app exposes. Restore your settings before uninstalling.

## Verification

Signed checksums accompany both editions. See [Download verification](VERIFY.md).
