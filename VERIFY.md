# Download verification

For one native package, save the matching checksum list beside it and run

```sh
sha256sum --ignore-missing -c PACKAGES-1.sha256
```

Look for your filename followed by **OK**. For the portable archive, use its matching `.sha256` file instead.

## Verify the publisher

The [published key](release-key.pub) has fingerprint `SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI`. Confirm the fingerprint independently before trusting the key.

This optional check requires OpenSSH and an independently trusted release public key. Save the key as `release-key.pub` and download the checksum list and its `.sig` file.

```sh
printf 'platinum %s\n' "$(cat release-key.pub)" > platinum.allowed
ssh-keygen -Y verify -f platinum.allowed -I platinum -n file -s PACKAGES-1.sha256.sig < PACKAGES-1.sha256
```

For the portable edition, substitute `SHA256SUMS` for `PACKAGES-1.sha256` in both commands.

## APT warns about an unsandboxed download

APT's download account may be unable to read a local file in a private Downloads folder. If installation succeeded, no reinstall is needed. To install from a readable temporary location without changing home directory permissions, run these commands from the download folder.

```sh
dir=$(mktemp -d) && chmod 755 "$dir" &&
install -m 644 platinum_1.0.0-rc.11-1_amd64.deb "$dir/platinum.deb" &&
sudo apt install "$dir/platinum.deb"
```
