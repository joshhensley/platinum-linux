# RC8 · G88–G89 · Icon density and coverage

[2× gallery](v1.0.0-rc.8/icons.png) · [GTK audit](v1.0.0-rc.8/icons.txt) · [NineIcons provenance](RC6.md)

## G88 · Preserve artwork at integer scales

[The generator](../../tools/icons.py) keeps dedicated 32px upstream artwork for 16px icons at 2× and selected 48px artwork for 24px at 2×. When no matching physical master exists it now doubles the logical raster. Previously, scaling a source independently at each density could change the staircase of a diagonal or give bevels uneven widths. The three fallback drawings use the same doubling rule.

Of 3,600 high-density files, 858 match a native source byte for byte. For the remaining 2,742, each logical pixel occupies an identical 2×2 block. The comparison checks all four pixel positions, including transparency, for each drawing and validates aliases by file equality.

### Native 48px selection

The [Nine Icons 48X](https://www.pling.com/p/1749686/) collection by drgordbord builds on grassmunk's NineIcons. The downloaded archive had SHA-256 `ff40560cc92d633d25ba4bf824da0ed2261b1f6c00be3bf8f27e63cb3f941897`. From the 110 regular 48×48 PNGs in its two 48px directories we selected [12 places](../../design/NineIcons/places/48) and [16 documents](../../design/NineIcons/mimes/48). The paths match the archive under `NineIcons48x/`. Each source is byte-identical and individually [pinned](../../design/NineIcons/SHA256SUMS). The total is now 414 PNG sources. No archive links, scripts or nested collections were imported.

These 28 masters serve 156 names at 48×1, 24×2 and 48×2. The first two sizes use the original PNGs. At 48×2, the generator doubles the 48px grid to 96px. The final gallery row shows samples at 24×2. Matching smaller artwork stays in use for smaller sizes.

We visually compared the 48px artwork with the existing source set, skipping unrelated designs, mislabeled 32px files and softened foreground contours. The test checks nonbinary alpha against the lower-right cast shadow bounds. For example, all 170 partially transparent pixels of the base folder occur at x ≥ 36 and y ≥ 29. That preserves the artist's shadow while keeping the folder outline opaque. The check does not claim original Mac OS provenance for third-party artwork.

## G89 · Repair missing and mismatched aliases

The [map](../../design/NineIcons/map.json) now covers 900 names, up from 855. New aliases include Xfce's screenshooter, notes and power settings, browser launchers and GTK stock actions. Chrome and Brave use the Chromium drawing. Seven mappings that used only one available source size now use the paired masters. This remains a set of shared drawings with aliases.

The 22px forward arrow had three pixels of extra transparent padding around a 16px drawing. Removing the padding during rendering aligns its visible bounds with Back at every size. Both arrow glyphs occupy 40×38 physical pixels in the gallery's 24px toolbar at 2×.

## Verification

On Arch Linux x86-64 with GTK 3.24.52, run from the source root.

```sh
python -B tools/icons.py
python -B tests/icons/test.py --decode
python -B tests/icons/contact.py
```

A clean temporary generation matched all 7,201 files including the index. The [test](../../tests/icons/test.py) resolved and decoded all 7,200 combinations of name, size (16, 24, 32 and 48) and density (1× and 2×) at the requested physical dimensions. It also checked system fallback, unknown names, corruption and link rejection. The optional decoder test requires a working GdkPixbuf loader sandbox. The [gallery script](../../tests/icons/contact.py) now targets the current version's evidence directory.

This tests the icon theme at its advertised sizes. Arbitrary zoom levels, application-supplied icons, fractional scales, mixed displays, 3× and physical monitor validation are outside these results.
