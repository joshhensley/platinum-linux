# Platinum RC10 · Physical Xfce test

Use the [signed RC10 native package](https://github.com/joshhensley/platinum-linux/releases/tag/v1.0.0-rc.10) on Xfce with an X11 session. Start in a spare account if possible. Record the original wallpaper, themes and panel launchers so restore has a clear reference.

**Machine** · Distribution, Xfce and Thunar versions, graphics and driver, monitor resolutions and scaling, compositor setting, fresh install or upgrade, and the exact package filename.

- [ ] **Install and reboot.** Open the package in the software installer. Confirm there is a single usable Platinum launcher. Apply the classic layout, reboot and check that the wallpaper, top bar, window controls and Control Strip appear immediately after sign-in. On upgrade, check that existing choices survive.
- [ ] **Use the desktop at 1× and 2×.** At each available scale, open two Thunar windows. Enable the top menu and run File → New Window, Edit → Copy, View → Show Hidden Files and Go → Open Parent on expendable test files. Confirm commands follow focus and the switcher selects the correct window. Check that the middle of the bar stays gray with a menu open.
- [ ] **Check recovery.** Save your work, restart the Xfce panel, and verify top menus return. In-window commands should stay available. Fold and reopen the strip. If your setup supports it, repeat the panel and wallpaper checks after suspend and a monitor reconnect.
- [ ] **Check real file icons and keyboard use.** Create an empty file, a text document and a folder. Include a photo, an archive and a shortcut. Compare icon and list views and a file picker. Use Tab, Enter and Escape in Platinum and verify larger text and a long accented filename stay legible.
- [ ] **Restore before uninstalling.** First choose **Restore My Panels** and verify your previous launchers and panel placement while Platinum appearance stays selected. Then choose **Restore Previous Settings** and confirm your original appearance and wallpaper return after signing back in. Keep the package installed if restore fails.

If a check fails, record the shortest steps to reproduce it, expected and actual results, and whether it recovers after relogin. Include the scale and monitor when relevant. Screenshots can omit account names and personal files. Mark unavailable equipment and configurations as untested.
