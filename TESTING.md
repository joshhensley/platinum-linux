# Testing Platinum RC14 on Xfce

[Install Platinum](README.md#install-platinum) · [Help](HELP.md) · [Report a problem](https://github.com/joshhensley/platinum-linux/issues)

RC14 is the last planned candidate before 1.0. A few minutes on a real Xfce desktop will help us check that the menus, icons and recovery controls work on your hardware.

Use an X11 session. Keep the package until you’ve restored your desktop. A screenshot of your original panels and wallpaper makes them easy to compare later.

## Try the desktop

- [ ] **Sign in.** Install the package and open **Settings Manager → Personal → Platinum**. Choose the classic menu and Control Strip. If you upgraded, sign out and back in and check your existing choices.
- [ ] **Wait for the clock.** In **Platinum → Customize… → Menu**, enable application menus in the top bar. Open two Thunar windows. Leave **Go** open through a minute change, then click **Open Parent**. Only the active window should navigate.
- [ ] **Switch windows.** Toggle **View → Show Hidden Files**, then try **Edit → Select All** and **File → New Window**. Switch windows and check that commands follow the active one.
- [ ] **Look at the detail.** Compare folders, text files, an archive, the pointer and the window controls at 1× and 2× where available. Check keyboard focus and large text in Platinum.
- [ ] **Wake and reconnect.** After sleep or reconnecting a monitor, check the wallpaper, menu bar and Control Strip.

## Restore your desktop

- [ ] Try **Restore My Panels**. Your old panels and launchers should return while Platinum’s appearance stays active.
- [ ] Choose **Restore Previous Settings** before uninstalling. Sign out and back in to compare with your original desktop.
- [ ] If you enabled the optional login or boot artwork, follow the [startup checklist](STARTUP-CHECKLIST.md) to restore it before removing the package.

If something goes wrong, keep Platinum installed for recovery. Include your distribution, Xfce version, display scale, monitor setup and steps to reproduce the issue in your report. Remove personal details from screenshots.
