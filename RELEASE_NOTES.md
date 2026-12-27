# Platinum for Xfce · 1.0.0-rc.11

27 December 2026

## Changes

**Optional startup artwork.** Add a matching patterned LightDM login and a Platinum welcome card during Plymouth boot. The two extras can be enabled and restored separately. The desktop installer leaves system login and boot settings alone.

## Upgrading

Install the update and reopen Platinum after signing in. Your existing appearance and panel settings stay in place. Startup instructions are in /usr/share/doc/platinum/startup for native packages and extras/startup in the portable archive.

## Known limitations

Platinum targets Xfce on X11. The startup extras require LightDM GTK Greeter or a Plymouth setup with the spinner theme and update-initramfs. Confirm the VM verification and prerequisites before enabling either feature. Restore an extra before removing its files.

## Verification

Signed checksums accompany both editions. See [Download verification](VERIFY.md).
