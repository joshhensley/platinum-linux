# Login and boot screens

Both are optional and off by default. Each changes the whole computer. Install the native Platinum package first and **restore any screens you enable before uninstalling it**. Restoring the Xfce desktop changes only your account.

Before you begin, reboot once to see your usual screens. Try one change at a time on a machine you can recover. Encrypted boot and physical display hardware still need testing.

## Login screen

![Platinum LightDM sign-in screen](login.png)

Use this only if you already sign in through **LightDM GTK Greeter**. Your accounts, passwords and session choices stay in place.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py apply login
```

Reboot, look for the patterned background and sign in to Xfce. To bring back your original greeter, run the following and reboot again.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py restore login
```

## Boot screen

![Welcome to Platinum splash](boot.png)

Requires **Plymouth** already enabled, the spinner theme assets and `update-initramfs`. This step rebuilds the initial boot image. Wait for it to finish before restarting.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py apply boot
```

Reboot and look for **Welcome to Platinum** before the login screen. To restore your previous splash, run the following and reboot when it finishes.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py restore boot
```

After each restore, check that the original screen returns and you can sign in. If Platinum reports a file changed since setup, keep the package installed and review the reported path before continuing.
