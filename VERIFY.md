# Verify a download

For a DEB, RPM or Arch package, save [PACKAGES-1.sha256](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.13/PACKAGES-1.sha256) next to your download. In that folder, run

```sh
sha256sum --ignore-missing -c PACKAGES-1.sha256
```

Look for your filename followed by **OK**. For the portable edition, use [SHA256SUMS](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.13/SHA256SUMS) in the same command.

## Verify the publisher

With OpenSSH, you can also check who signed the checksum list. Save the [release key](release-key.pub) and [package signature](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.13/PACKAGES-1.sha256.sig) in the same folder. Confirm the key fingerprint independently before trusting it.

```text
SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI
```

```sh
printf 'platinum %s\n' "$(cat release-key.pub)" > platinum.allowed
ssh-keygen -Y verify -f platinum.allowed -I platinum -n file -s PACKAGES-1.sha256.sig < PACKAGES-1.sha256
```

For the [portable signature](https://github.com/joshhensley/platinum-linux/releases/download/v1.0.0-rc.13/SHA256SUMS.sig), replace both occurrences of `PACKAGES-1.sha256` with `SHA256SUMS` in the second command.

## APT warns about an unsandboxed download

If installation succeeded, open **Platinum** in Settings Manager. There’s no need to reinstall.

APT’s download account may be unable to read a private Downloads folder. If installation failed for that reason, try **Open With → App Center** on Ubuntu. From a terminal, you can also install a readable temporary copy without changing your home folder permissions.

```sh
dir=$(mktemp -d) && chmod 755 "$dir" &&
install -m 644 platinum_1.0.0-rc.13-1_amd64.deb "$dir/platinum.deb" &&
sudo apt install "$dir/platinum.deb"
```
