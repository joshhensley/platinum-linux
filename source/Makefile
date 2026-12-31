# All targets run from the checkout. Only install writes to a package root.
PYTHON ?= python3
PREFIX ?= /usr/local
export DESTDIR PREFIX XFCE_ROOT OUT
export PYTHONDONTWRITEBYTECODE := 1
export PYTHONOPTIMIZE := 0

.PHONY: build doctor assets check test test-upgrade test-ui test-performance dist verify install clean

build: doctor assets
	$(PYTHON) tools/check-assets.py payload
	$(PYTHON) tools/check-assets.py session --manifest session.json

doctor:
	@$(PYTHON) -c 'import sys; sys.version_info >= (3,11) or sys.exit("Python 3.11+ required"); __debug__ or sys.exit("Disable Python optimization"); import cairo; print("Python", sys.version.split()[0], "Pycairo", cairo.version, "Cairo", cairo.cairo_version_string())'

assets:
	$(PYTHON) tools/rebuild-assets.py

check: build
	$(PYTHON) tools/test-assets.py
	$(PYTHON) tests/reference/credits.py
	$(PYTHON) tests/reference/density.py
	$(PYTHON) tests/reference/artwork.py
	$(PYTHON) tests/appearance/palette.py
	$(PYTHON) tests/appearance/rendering.py
	$(PYTHON) tests/appearance/sharpness.py
	$(PYTHON) tests/build/stage.py
	$(PYTHON) tests/build/gates.py
	$(PYTHON) tests/installer/fixture_checks.py

test: check test-upgrade
	$(PYTHON) tests/installer/checks.py
	$(PYTHON) tests/installer/recovery.py
	$(PYTHON) tests/installer/rendering.py
	$(PYTHON) tests/installer/menubar.py
	$(PYTHON) tests/installer/wallpaper.py
	$(PYTHON) tests/installer/test.py
	$(PYTHON) tests/icons/test.py
	$(PYTHON) tests/icons/documents.py
	$(PYTHON) tests/icons/menu.py
	$(PYTHON) tests/panel/validate.py
	$(PYTHON) tests/system/media.py
	$(PYTHON) tests/startup/transactions.py

test-upgrade:
	$(PYTHON) tests/installer/upgrade.py
	$(PYTHON) tests/installer/fonts.py

test-ui:
	tests/regression/run "$${XFCE_ROOT:?provide XFCE_ROOT}" "$${OUT:?provide OUT}"

test-performance:
	$(PYTHON) tests/performance/repeat.py --extensions --welcome "$${XFCE_ROOT:?provide XFCE_ROOT}" "$${OUT:?provide OUT}"

dist: check
	$(PYTHON) tools/release.py

verify:
	$(PYTHON) tools/release.py --verify
	$(PYTHON) tests/release/check.py

install:
	$(PYTHON) tools/stage.py --destdir "$${DESTDIR:?provide a fresh DESTDIR}" --prefix "$$PREFIX"

clean:
	@echo "Build workspaces are temporary. Archives and test evidence are retained."

.PHONY: qualify
qualify: test verify
	$(PYTHON) tools/qualify.py

.PHONY: packages check-packages sign-packages
export DOWNLOADS PACKAGES
export PKGREV ?= 1
packages:
	$(PYTHON) tools/packages.py "$${DOWNLOADS:?signed portable directory}" "$${PACKAGES:?new package directory}" --revision "$$PKGREV"

check-packages:
	$(PYTHON) tests/packages/contents.py "$${DOWNLOADS:?signed portable directory}" "$${PACKAGES:?package directory}" --revision "$$PKGREV"
	PLATINUM_VERIFY_THUNAR=1 bash tests/packages/run "$$PACKAGES"
	PLATINUM_VERIFY_THUNAR=1 bash tests/packages/arch "$$PACKAGES" "$${XFCE_ROOT:?prepared Xfce root}"

sign-packages: check-packages
	$(PYTHON) tools/package_signatures.py "$$PACKAGES" --revision "$$PKGREV" --sign
