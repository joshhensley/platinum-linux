# Building and staging Platinum

Use a clean source checkout. The portable archive already contains the assets and its own setup utility. No compiler or build tools are needed at login.

## Source checks

Use GNU Make, Python 3.11 or later and Pycairo. To reproduce the original PNG bytes, begin with the tested [generator toolchain](evidence/G70.md). Run from the repository root.

| Command | Purpose |
|---|---|
| `make doctor` | Print interpreter, Pycairo and Cairo versions. Reject disabled assertions and unsupported Python. |
| `make assets` | Rebuild generated resources twice in disposable directories and compare with the reviewed tree. |
| `make build` or `make` | Check the toolchain, regeneration and both distribution manifests. |
| `make check` | Add manifest rejection tests, attribution coverage, palette checks and static staging tests. |
| `make test` | Include installer, upgrades, fonts, icons, panel and session media checks. |
| `make test-upgrade` | Exercise upgrades from archived builds in temporary homes. |
| `make dist` | Build local release archives after the checks. Follow the [release procedure](releases.md) first. |
| `make verify` | Rebuild in temporary storage and run the release integrity tests against the existing archives. |
| `make clean` | Report the cleanup policy. Build workspaces are automatically discarded. Archives and evidence are preserved. |

The extended tests use Fontconfig, PyGObject with GTK 3 and PangoCairo introspection, desktop-file-utils and the archived upgrade fixtures. The default checks run offline. To choose another Python executable, set `PYTHON` on the make command line.

For graphical verification, prepare the [isolated Xfce root](evidence/G03.md#rerun). Provide the path to its root directory and choose a separate new output directory for each command. The performance target measures one extended login. Use the release qualification procedure for repeated samples.

```sh
make test-ui XFCE_ROOT="$work/root" OUT="$work/ui"
make test-performance XFCE_ROOT="$work/root" OUT="$work/login"
```

## Package maintainers

Use an empty packaging root. The default prefix is /usr/local.

```sh
pkgdir=$(mktemp -d)
make install PREFIX=/usr DESTDIR="$pkgdir"
find "$pkgdir/usr/share" -maxdepth 1 -type d
```

This places static GTK and Xfwm themes, icons, cursors, desktop backgrounds, active fonts, their notices and the project notices in the package tree. It excludes desktop launchers, settings, helper scripts, the historical font library and optional session media. The output is suitable for a static theme package. File ownership and removal after packaging belong to the distribution package manager.

Use the [portable setup](../PORTABLE.md#portable-installation) for the complete managed desktop experience. Keep user activation, restoration and migration out of package post-install hooks.

## Source snapshots without historical packages

Keep the reviewed SHA-256 sidecars in dist. A source export with the old tarballs omitted can run `make dist` and `make verify` offline. Preserve the screenshots and qualification evidence referenced by the checkout. A release tag protects its existing archives from replacement, so rebuild in a fresh export without Git metadata.

The command-line installer tests run older installers in temporary homes. Provide the original core archives from a trusted local release collection. The default directory is dist. To keep these binaries outside Git, point PLATINUM_FIXTURES at a directory containing Platinum-0.7.0.tar.gz and Platinum-0.8.0.tar.gz for make test, plus every core version in migrations.json for the full history run.

~~~sh
export PLATINUM_FIXTURES=/absolute/path/to/release-collection
make qualify
python3 tests/installer/history.py
~~~

The tests verify archive bytes against the **checkout's** sidecars before extraction. Missing or changed inputs fail the run. The separate graphical distribution harness still expects the 0.7.0 core archive inside dist in its isolated environment. No fixture downloads run automatically.
