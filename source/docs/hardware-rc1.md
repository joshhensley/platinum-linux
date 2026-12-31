# Platinum 1.0.0-rc.1 · Physical X11 test sheet

Use a dedicated, non-admin test account on a physical Xfce/X11 machine. Save work before logging out or suspending. The profile temporarily replaces the panel and appearance. Keep your normal account separate. Stop if verification fails, another Platinum installation exists or restoration fails. Do not delete the private state directory.

## 1 · Verify before installing

Transfer the entire kit. From its top directory, compare the key fingerprint below with the one supplied in chat. Check each command succeeds before continuing. The public key belongs outside the downloads folder.

~~~sh
ssh-keygen -lf release-key.pub
# SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI
printf 'platinum %s\n' "$(cat release-key.pub)" > allowed_signers
cd downloads
ssh-keygen -Y verify -f ../allowed_signers -I platinum -n file -s SHA256SUMS.sig < SHA256SUMS
sha256sum --check --strict SHA256SUMS
~~~

Expect a good signature and six OK results. Confirm the core digest starts with a9ffd463085ff4f0 and the session digest with a5f2646a2a3379d1. Extract in an empty location. The optional welcome pack can remain archived for this test.

~~~sh
tar -xzf Platinum-1.0.0-rc.1.tar.gz
cd Platinum-1.0.0-rc.1
"./Platinum Setup" --check
python3 install.py preview
~~~

## 2 · Record the starting desktop

While logged into Xfce, record your original wallpaper, panel positions, icon theme, window buttons, compositor and scaling. Use the following commands as available. Record only relevant values. Omit hostnames, hardware serial numbers, account names and personal files. Repeat on Intel and AMD if available.

~~~sh
echo "$XDG_SESSION_TYPE"
grep PRETTY_NAME /etc/os-release
uname -r
xfce4-panel --version
lspci -k | grep -EA3 'VGA|Display controller|3D controller'
glxinfo -B | grep -E 'OpenGL (renderer|version)'
xrandr --listmonitors
xfconf-query -c xfwm4 -p /general/use_compositing
~~~

Expect x11. Record the kernel version for in-kernel graphics drivers and the Mesa or vendor driver version. Start with one connected display and a normal desktop resolution. Note the extracted directory location for use outside Xfce.

## 3 · Activate and observe

Log **out** of Xfce completely. Sign in on a text console as the same test user, change to the extracted core directory and run each command separately.

~~~sh
python3 install.py install
python3 install.py activate --scale 1
python3 install.py status
~~~

Sign in to Xfce. After settling, check Mac OS Background is visible on the primary display. Check the menu panel, Control Strip, Thunar, About, Appearance, menus, title buttons and corners. Reboot for a cold login. Check again before manually touching wallpaper settings. Record any blank picture, delay, overlap or cut-off text. Use Window Manager Tweaks to test both compositor states and restore your original setting. Suspend and resume with no work open. Check for duplicate panels and lingering helpers.

Connect a second monitor, extend the desktop, change the primary monitor, disconnect and reconnect. Repeat with a dock when available. Record which screen has wallpaper and panels at each step. Check both displays remain usable. X11 has one session-wide toolkit scale. Mixed density is exploratory. Record any need for manual adjustment.

To test 2×, log out and use the same text console and extracted directory. Run `python3 install.py restore` followed by `python3 install.py activate --scale 2`. Repeat on a suitable high-resolution display with compositor on and off. If controls are inaccessible, log out and restore from the console.

## 4 · Restore and report

Reset manual display changes. Log out of Xfce. From the same console and directory, run these in order. Stop on an error and record the message before proceeding.

~~~sh
python3 install.py restore
python3 install.py uninstall
~~~

Log back in and compare the original settings. Report unexpected changes or managed files left over. Xfce rewrites some XML, so an edits backup alone is expected. Keep the kit until recovery is confirmed.

### Return this section per machine

Use Pass, Fail or Untested with a reason. Include steps and a cropped, redacted screenshot for failures if practical. Do not send full logs or backups.

- Candidate, signature and six checksums —
- Distribution, kernel, Xfce, GPU and driver versions —
- Displays, resolutions, connections, dock and scales —
- Original settings and compositor —
- 1× single display, compositor on / off —
- Cold login, time to visible wallpaper and panel placement —
- Suspend and resume —
- Dual displays and primary change —
- Disconnect, reconnect and dock —
- 2×, compositor on / off —
- Mixed density and clipping —
- Restore, uninstall and original settings after login —
- Other issues or unavailable checks —
