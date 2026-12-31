#!/bin/bash
# Opt-in rehearsal with the designated SSH agent. Never writes a project tag.
set -euo pipefail
cd "$(dirname "$0")/../.."
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
version=$(cat VERSION)
mkdir -p "$work"/{tools,dist,home}
cp tools/{authenticate.py,release-key.pub} "$work/tools/"
cp RELEASE_NOTES.md VERSION "$work/"
cp dist/Platinum-{,Session-}"$version".tar.gz{,.sha256} dist/Platinum-"$version".json "$work/dist/"
cd "$work"
export HOME="$work/home" GIT_CONFIG_NOSYSTEM=1 XDG_CONFIG_HOME="$work/home/.config"
git init -q
git config user.name 'Platinum signing rehearsal'
git config user.email rehearsal@localhost
git add VERSION RELEASE_NOTES.md dist
git commit -qm 'Disposable authentication fixture'
git -c gpg.format=ssh tag -s -u "$work/tools/release-key.pub" "v$version" -m 'REHEARSAL ONLY. Disposable repository.'
check() { python3 tools/authenticate.py "$version" out "$@"; }
reject() {
    if "$@" >refusal.log 2>&1; then echo 'Expected verification failure' >&2; exit 1; fi
}
check --stage
unset SSH_AUTH_SOCK
check --tag
reject check --stage
check
archive="out/Platinum-$version.tar.gz"
printf x >> "$archive"
reject check
grep -q 'Checksum mismatch' refusal.log
cp "dist/Platinum-$version.tar.gz" "$archive"
cp out/SHA256SUMS.sig saved
printf 'broken\n' >out/SHA256SUMS.sig
reject check
cp saved out/SHA256SUMS.sig
ssh-keygen -q -t ed25519 -N '' -f other
cp tools/release-key.pub trusted
cp other.pub tools/release-key.pub
reject check
cp trusted tools/release-key.pub
check --tag
echo 'PASS overwrite, tampered archive, damaged signature and substituted key refused'
