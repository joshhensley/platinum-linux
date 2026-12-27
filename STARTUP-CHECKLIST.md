# RC11 startup checklist

1. **Baseline.** Install the RC11 native package and reboot once with both extras off. Note the current login and boot screens. Test login only if you already use LightDM GTK Greeter. Test boot only if Plymouth already appears at startup and your system uses the spinner theme assets and `update-initramfs`. Use a spare or recoverable system for the boot test. Encrypted boot is still untested.
2. **Login.** Open a terminal and run the following, then reboot. Look for the patterned Platinum background and sign in to Xfce.
   ```sh
   cd /usr/share/doc/platinum/startup
   sudo python3 setup.py apply login
   ```
3. **Boot.** Roll back the login artwork first and confirm the original greeter returns. Then run the following and reboot. Look for the **Welcome to Platinum** card and confirm you still reach the greeter.
   ```sh
   cd /usr/share/doc/platinum/startup
   sudo python3 setup.py apply boot
   ```
4. **Rollback.** From the same directory, run `sudo python3 setup.py restore login` or `sudo python3 setup.py restore boot` after testing each extra. Reboot after each restore and compare with your baseline. Confirm you can still sign in. Keep Platinum installed until rollback passes.

Record your distro, which extra you tested, and whether the themed screen and the original screen both appeared. If anything differs from the baseline after rollback, include what appeared instead.
