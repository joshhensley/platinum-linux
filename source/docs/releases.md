# Local releases

Use [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). The compatibility surface is the installer CLI, components, managed paths and restoration behavior. Until 1.0 these can evolve. Document upgrade steps each time.

| Change | Project convention |
|---|---|
| New features before 1.0 | Advance the minor number and reset patch, e.g. 0.2.0 → 0.3.0 |
| Compatible fixes only | Advance patch, e.g. 0.2.0 → 0.2.1 |
| Feature freeze for 1.0 | Use 1.0.0-rc.1, then 1.0.0-rc.2 for a revised candidate |
| Approved first stable version | Release 1.0.0 |
| After 1.0 | Patch for compatible fixes, minor for compatible features, major for breaking changes |

The earlier 0.1.0-rc.2 tag stays intact. It was a candidate for 0.1.0. New feature work moved the project to 0.2.0. Build metadata such as +42 does not affect precedence. Use the Git commit for individual builds. Rebuilding unchanged inputs keeps the same version and checksum. Never replace an already released archive or move a tag.

## Procedure

1. Set the next version in [VERSION](../VERSION) without a v prefix and copy it to [the About version](../payload/platinum/version). Update the [development README](../README.md), the [portable guide](../PORTABLE.md) that ships as the archive's README, and [release notes](../RELEASE_NOTES.md). Keep the version heading, date, Changes, Upgrading, Known limitations and Verification sections. Include user-visible effects, optional dependencies and rollback. Historical notes remain available through each tag, e.g. `git show v0.1.0-rc.2:RELEASE_NOTES.md`.
2. Refresh reviewed payload entries and screenshots. Run the relevant goal suites, installer, display and performance checks. Build with `python tools/release.py`, then run `python tools/release.py --verify` and `python tests/release/check.py`. Smoke-test the extracted package before tagging. Check both the core and optional session archives. See [0.8.0 verification](evidence/v080.md).
3. Commit the reviewed files including both archives, checksums, the versioned JSON inventory, notes and verification evidence. Run `python tools/tag.py` for a dry run or `python tools/tag.py --create` to check and tag. This checks version ordering, changed notes, cleanliness, tracked artifacts, reproducibility and package integrity. It creates a local SSH-signed annotated tag. No remote publication is performed.


## Upgrade compatibility

Before changing versions, run `python tools/migrations.py VERSION_NUMBER` for the previous built archive. Keep migrations.json under review. It captures all managed digests and composed GTK variants, and rejects replacing an existing snapshot. Keep the same component mapping for old paths. Verify upgrades and skipped releases with `python tests/installer/history.py`. Use old installers for unsupported sources.

## Release gates

Follow the [build guide](build.md). Capture the final release under docs/evidence/vVERSION. Keep the full three-login idle runs under idle and run tests/xfce/summary.py to produce idle.csv. Retain the three distribution logs, three display results, narrow refinement output, typography test, archived upgrade log and extracted smoke results using the names in tools/qualify.py. Run `python tools/qualify.py --record` after reviewing the evidence. The checks bind the exact core and session archive hashes to the recorded results. This is local integrity checking, not signed attestation.

Run `make qualify` before tagging. tools/tag.py repeats it and rejects dirty releases, stale evidence and disabled assertions. The release builder refuses to write an existing tagged version in a Git checkout. For development previews retain notes with the milestone commit and leave candidates untagged. Keep the current inventory and SHA-256 sidecars with both archives.

For performance qualification run `python tests/performance/repeat.py --runs 3 --extensions --welcome ROOT OUTPUT`. Allow at least seven minutes. With shorter execution windows use three sequential single-run invocations, each with a fresh output path. Place their run1 folders under idle as run1, run2 and run3. Keep desktop.png, session.log, profile.txt and raw.jsonl from each. Reject overlapping sampling windows, missing success markers or mismatched profile fingerprints. The three samples are required even when replacing a failed measurement.

## Authentication from 1.0.0-rc.1

Use Git with SSH signing support, OpenSSH with ssh-keygen -Y and Python 3.11+. The owner selected the Ed25519 [public key](../tools/release-key.pub) with fingerprint `SHA256:zfmktsJHFkI4VbiYESCge/H0hVQWM/emTxhF/tybSOI`. Confirm this fingerprint independently with the owner before trusting a download. Never use a key or verification script from an unverified archive as the sole trust source.

For maintainers, load the matching key into the SSH agent outside the project. Run `bash tests/release/authenticate.sh` to rehearse in a disposable repository. Step 3 above now creates an SSH-signed annotated tag. After tagging, use a **new** staging directory. Discard incomplete staging directories after any error.

~~~sh
version=$(cat VERSION)
python3 tools/authenticate.py "$version" "../Platinum-$version-downloads" --stage
python3 tools/authenticate.py "$version" "../Platinum-$version-downloads" --tag
~~~

Staging reads only the authenticated tag. It signs SHA256SUMS over the two archives, both sidecars, inventory and release notes. Keep these six files with SHA256SUMS and SHA256SUMS.sig. No upload is performed.

For recipients, put the eight files in an otherwise empty directory. From an independently trusted checkout, run `python3 tools/authenticate.py 1.0.0-rc.1 /path/to/downloads` with the expected version. Add `--tag` if that signed Git tag is available locally. Verification requires no signing agent. Stop on any error.

For manual verification, obtain the public key separately, confirm its fingerprint and run these commands from the downloads directory. Check that the signed list names the expected version and all six files before using them.

~~~sh
ssh-keygen -lf ../release-key.pub
printf 'platinum %s\n' "$(cat ../release-key.pub)" > ../allowed_signers
ssh-keygen -Y verify -f ../allowed_signers -I platinum -n file -s SHA256SUMS.sig < SHA256SUMS &&
sha256sum --check --strict SHA256SUMS
~~~

## Native packages for RC3 and every subsequent release

After signing the portable release, build **platinum** as DEB, RPM and Arch for the verified CPU architecture. Use separate directories for portable and package artifacts. Do not mix package files into the eight-file portable signature check. The release is ready for review only after both sets pass.

Use the Arch build environment with Python 3.11+ including tarfile data filters, GNU Make, binutils, desktop-file-utils, appstreamcli, rpmbuild, rpm2cpio, libarchive, makepkg, fakeroot, pacman, bubblewrap, Podman and OpenSSH. Prepare the G03 Xfce root and local Debian, Ubuntu and Fedora images as for the desktop tests. The Debian container supplies dpkg-deb when absent on the host. Use a normal account with the release SSH agent. Begin with the signed private tag and matching version in the checkout.
The RC9 native build also needs a C compiler, pkg-config, GTK 3, libwnck 3 and libxfce4panel 2 development headers. Run the real Thunar menu suite on each native target. The gate verifies File, Edit, View and Go, switching windows and recovery during a panel restart.

~~~sh
export DOWNLOADS=/absolute/path/to/signed-portable-files
export PACKAGES=/absolute/path/to/new-packages-directory
export XFCE_ROOT=/absolute/path/to/prepared-xfce-root
export PKGREV=1
make packages
make packages PACKAGES="$PACKAGES-repeat"
diff -qr "$PACKAGES" "$PACKAGES-repeat"
make sign-packages
python3 tools/package_signatures.py "$PACKAGES" --revision "$PKGREV"
~~~

Stop on any failure. make sign-packages runs make check-packages first. It compares the staged filesystem with the signed core and packaging templates, checks the launcher, tests DEB and RPM in offline disposable containers and runs pacman in a temporary root with a separate database. The Arch test uses the G03 dependency overlay and skips dependency solving. Check native dependency changes separately. Republish a packaging-only fix with an incremented PKGREV, a new signed checksum filename and new asset names. Never replace previously published files. Reset PKGREV to 1 when the upstream version changes. DEB and RPM encode candidate precedence with a tilde and Arch uses rcN.

Attach the three packages and PACKAGES-N.sha256 plus its .sig alongside the original eight files after approval. Update the separate public README with exact asset links and tested platforms. Verify all five new downloads anonymously against the pinned key and compare bytes with the local set. Run tests/packages/contents.py with the portable and package directories. Keep the full portable installation available. The original release manifest authenticates portable files only. The package manifest uses the same SSH identity and is separate from distro-native package signatures.

The package installs shared theme assets in /usr/share and one Settings entry. Each user applies or restores their appearance independently. Restore before removal. For unsigned local previews, run `python3 tools/packages.py /tmp/platinum-preview` with a fresh directory.

## Future package repositories

Keep direct downloads until a separate publishing decision. Reserve the binary name **platinum** across formats and check name availability again before submission. Use separate stable and testing channels. Keep release candidates in testing and verify upgrades to the final version.

| Target | Preparation | Eventual install |
|---|---|---|
| Debian and Ubuntu | Publish signed InRelease metadata and a scoped Signed-By keyring per supported suite | `sudo apt install platinum` |
| Fedora | Sign RPMs and repository metadata, enable both signature checks in the repository file | `sudo dnf install platinum` |
| Arch | Sign packages and the pacman database, test key enrollment and a full system upgrade | `sudo pacman -S platinum` |

Before launch, validate dependency resolution on clean x86-64 and ARM64 systems, audit distribution-specific packaging and redistribution requirements, and rehearse key rotation, rollback and mirror updates. Keep repository signing keys separate from the SSH release key. Publish packages before switching metadata atomically. Verify unattended upgrades preserve the user's settings.

### Package-only releases

With the portable version unchanged, increment PKGREV. For revision 2 and later, sign a private annotated tag named `vVERSION-pkg.N` on the reviewed packaging commit. Build with `make packages PKGREV=N`. The builder verifies the original portable tag and the packaging tag independently. Pass the same revision to check-packages, sign-packages and the signature verifier. To reproduce the original revision, use the corresponding tagged checkout.

For the RC3 Debian handoff, set RC3_PACKAGES to the directory containing the old DEB when running the checks. The fixture installs that package, confirms the missing menu entry, installs Platinum and removes the old setup tool. Both Xfce menus are checked with Garcon in the Arch fixture. Confirm that xfsettingsd stays alive through restoration and that a new GTK application sees the original theme.

### First stable tag

Use the full private checkout with all signed candidate tags. For 1.0.0, tools/tag.py checks the G81–G83 boxes and associated evidence files against the newest numbered candidate. Record the exact reviewed version in each file. After reviewing all findings, include a separate line in G83.md in the form `Accepted candidate · v1.0.0-rc.N`, substituting the accepted candidate number. This is a record of the review. The release owner must still approve publication separately.

The tag check requires an unbroken series of candidate tags and a migration snapshot for each candidate and 0.9.0. Package revision tags do not count as portable versions. The existing qualification step requires an upgrade and removal result for every registered snapshot. A version mention alone cannot prove hardware coverage or accessibility. Review the underlying logs and physical results before checking off the corresponding goals.

## Public quick start

Before publishing, check the separate downloads-only checkout against the signed portable and native directories. Run `python3 tests/release/public.py "$PUBLIC_CHECKOUT" "$DOWNLOADS" "$PACKAGES"` from the development checkout. The check verifies the package links, local images, heading links, key and release notes. Publish only the reviewed public checkout and release files. Repeat the check with the downloaded files after publication.
