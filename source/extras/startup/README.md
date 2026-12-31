# Login and boot screens

Both are optional and off by default. Each changes the whole computer. Install the native Platinum package first and **restore any screens you enable before uninstalling it**. Restoring the Xfce desktop changes only your account.

Before you begin, reboot once to see your usual screens. Try one change at a time on a machine you can recover. Encrypted boot and physical display hardware still need testing.

## Login screen

Use this only if you already sign in through **LightDM GTK Greeter**. Your accounts, passwords and session choices stay in place.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py apply login
```

Reboot, look for the patterned background and sign in to Xfce. To bring back your original greeter, run the following and reboot again.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py restore login
```

## Boot screen

Requires **Plymouth** already enabled, the spinner theme assets and `update-initramfs`. This step rebuilds the initial boot image. Wait for it to finish before restarting.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py apply boot
```

Reboot and look for **Welcome to Platinum** before the login screen. To restore your previous splash, run the following and reboot when it finishes.

```sh
sudo python3 /usr/share/doc/platinum/startup/setup.py restore boot
```

After each restore, check that the original screen returns and you can sign in. If Platinum reports a file changed since setup, keep the package installed and review the reported path before continuing.

## VM tests

Run tests/startup/vm.py from the source checkout. It expects a disposable Debian Xfce VM with the native Platinum package, LightDM GTK Greeter, Plymouth and Plymouth themes. The VM must expose a local QEMU monitor socket, SSH on a loopback port and a dedicated tester account. The fixture must explicitly create /var/lib/platinum-vm-ready. Use a private SSH key and a hexadecimal fixture password for the graphical sign-in check. Configure the VM to boot graphically with Plymouth enabled before running the boot check.

Apply each test to a clean disk overlay. The script captures the themed and restored greeter, enters the fixture password, verifies Xfce started, checks the initramfs, reboots the VM, captures the boot artwork and checks that rollback removes it and the VM still boots. Physical GPU, disk-unlock and hardware display checks are separate.
