# Platinum for Xfce · 1.0.0-rc.14

31 December 2026 · Final planned release candidate before 1.0

## Changes

**Thunar menus stay open when the clock changes.** You can leave Go open across a minute change and still choose Open Parent. Switching windows dismisses the old menu, and long sessions keep their commands available.

**The whole icon theme gets the high-resolution treatment.** All 902 icon names now render from scalable drawings at 2×, 3× and 4×. The original artwork stays at its native 1× sizes. Look for sharper folders, file types, toolbar buttons, cursors and window controls. Platinum Setup and About are sharper too, and the optional LightDM sign-in background is now 4K.

Features are frozen for 1.0. We’ll issue another candidate only if a release-blocking fix needs testing.

## Upgrading

Install the new package over your current version, then sign out and back in to reload Thunar, the panel and your icons. Your settings stay in place. Portable users can follow the upgrade steps in the extracted README.

To go back, choose **Platinum → Restore Previous Settings** before removing the package.

## Known limitations

Native packages target x86-64 and Xfce on X11. The desktop supports 1× and 2×. Mixed-density and fractional scaling are outside the 1.0 support scope. If you change scale with an Apple symbol selected, select it again in **Customize… → Menu** and click **Apply**.

## Verification

The release includes SSH-signed SHA-256 lists for the native packages and portable downloads. [Verify a download](VERIFY.md).
