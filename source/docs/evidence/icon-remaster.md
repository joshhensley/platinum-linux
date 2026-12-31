# Platinum icon remaster

[Creative direction and Mac OS 9 comparison](icon-remaster-direction.md) · [4× gallery](icon-remaster/gallery.png)

The theme covers 901 names at 16, 24, 32 and 48 logical pixels from 1× through 4×. The largest icon is 192 physical pixels. Rounded and diagonal pixel-art edges retain their source colors and lack interpolation between pixels. The 3× variants prefer an exact original at the requested physical size and otherwise enlarge the 1× artwork. The 4× variants double the 2× artwork to keep details from the existing 32px and 48px originals. Existing 1× and 2× PNGs remain byte-identical. This pass preserves original icon shapes.

GIO asks for application-x-zerosize on empty files. It now resolves to the existing Platinum document artwork at every density. Other unrecognized types retain their normal fallbacks. The menu and launch symbols can render from their SVG pixel grid through 64 physical pixels. The Xcursor family also provides 72px and 96px images, including animated pointers and proportional hotspots.

## Verification

- [GTK lookups and decodes](icon-remaster/icons.txt) exercise each size, density and name, including the actual empty-file icon request.
- [Menu mark checks](icon-remaster/menu.txt) compare rasterized SVGs with the source grid through 4×. The retained RC8 captures provide the live 1× and 2× Apple reference checks.
- [Cursor checks](icon-remaster/scale-3.txt) and the [96px run](icon-remaster/scale-4.txt) verify X11 pixel output, hotspots, animation and settings restoration.
- [Regeneration](icon-remaster/regeneration.txt) matches generated files in two clean builds.

The shell’s full layout settings still offer 1× and 2×. This work supplies icon assets to consumers at 3× and 4×. Physical and fractional display behavior remains unverified.

## Memory policy

Release qualification and benchmark comparison continue to record PSS, CPU use and process counts. The former 25 MiB release ceiling and the RC9 10 MiB design target are historical. Current changes are evaluated on legibility, usability and measured cost. Default-process checks remain in place.

The uncompressed icon and cursor payload grows from 11.5 MiB in RC9 to 29.6 MiB. This is a storage measurement. The desktop loads artwork at the requested size.

An isolated upgrade from the pinned RC9 archive added the 4× files to an icons-and-cursors install. Uninstall removed them. RC9's original archives and qualification record still verify.

The full make test suite passed against the remastered checkout.
