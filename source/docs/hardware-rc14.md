# Platinum RC14 · Xfce test sheet

**Test on the separate Xfce machine.** Use an X11 session and keep a copy of the package until you have restored your original desktop. Use the [signed RC14 downloads](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.14) and record the exact package tested.

Record the package filename, distribution, Xfce version, GPU and driver, screen resolutions, scale and compositor setting. A photo of your original desktop makes it easy to compare after restore.

## About ten minutes

- [ ] **Install and sign in.** On Ubuntu, open the DEB with App Center. For an upgrade, install over RC13, then sign out and back in. Open **Settings Manager → Personal → Platinum**. Verify that there is one entry. On a fresh account select **Include classic menu and Control Strip** and apply. On an upgrade check that your custom choices survived.
- [ ] **Hold a menu open.** In **Platinum → Customize… → Menu**, enable application menus in the top bar. Open two Thunar windows in different folders. Open **Go**, wait until the panel clock changes minute, then choose **Open Parent**. The menu should stay open and only the active window should move up a folder.
- [ ] **Try quick commands.** Toggle **View → Show Hidden Files**. Immediately use **Edit → Select All** and **File → New Window**. Repeat a few times. Press Escape to close a menu and switch windows. Check that the next command goes to the newly focused window.
- [ ] **Compare displays.** Look at Home, the drive, a folder, a text file and an archive in Thunar, then open an icon picker and Settings Manager. Check the window buttons, pointer tip, rotating watch, desktop labels, menu symbols and Control Strip. Try 1× and 2× where available. Check that the top bar stays continuous.
- [ ] **Use the keyboard.** Use Tab, Enter and Escape in Platinum, turn on large text and try a long accented filename. Report clipped labels or missing focus outlines. If using a screen reader, note any unlabeled controls.

## Recovery and hardware

- [ ] **Resume and reconnect.** Suspend and wake, change outputs or reconnect a dock, and sign in from a cold boot. Check wallpaper, panel placement, menus, icons and pointer. Repeat with the compositor toggled if available. Mark unavailable setups untested. X11 mixed and fractional scaling are outside the 1.0 support scope.
- [ ] **Check the optional extras only if already enabled.** Follow the [login and boot guide](../extras/startup/README.md) to check the greeter, boot prompts and rollback. Neither extra is required for the desktop.
- [ ] **Restore before removing.** Choose **Restore My Panels** and verify your original panels and launchers. Then choose **Restore Previous Settings**, sign out and back in, and compare with your original desktop. Remove the package only after a successful restore.

Record **pass**, **fail** or **untested** for each item, plus the shortest steps to reproduce any issue. Include which monitor was active and whether it recovered on the next login. Keep passwords and private file names out of screenshots.
