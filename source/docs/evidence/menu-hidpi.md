# Menu symbols on high-density displays

[1× chooser](menu-hidpi/chooser-1x.png) · [2× chooser](menu-hidpi/chooser-2x.png) · [Artwork checks](menu-hidpi/artwork.txt)

The picker renders each symbol directly at its display resolution. A 32-pixel button preview uses 32, 64, 96 or 128 physical pixels. The Platinum computer appears beside its label at the panel’s normal size. The buttons have extra space above and below the artwork.

## Artwork and sources

The eight Linux designs use [Simple Icons 13.21.0](https://github.com/simple-icons/simple-icons/tree/13.21.0/icons) outlines. The [generator](../../tools/menu_symbols.py) keeps the original paths, adds room around the edges and uses the [existing palette](../../design/menu/distro.json). A small stroke protects the thin inner curl of the Debian spiral. The original 16-pixel distro grids are retained for historical reference.

[SUSE](../../design/menu/simple-icons/suse.svg) · [Ubuntu](../../design/menu/simple-icons/ubuntu.svg) · [Red Hat](../../design/menu/simple-icons/redhat.svg) · [Debian](../../design/menu/simple-icons/debian.svg) · [Arch](../../design/menu/simple-icons/archlinux.svg) · [Fedora](../../design/menu/simple-icons/fedora.svg) · [Linux Mint](../../design/menu/simple-icons/linuxmint.svg) · [Gentoo](../../design/menu/simple-icons/gentoo.svg)

Xfce scales a standalone file from its intrinsic dimensions. Filtering the detailed Apple artwork at 1× changed the colors of the original bitmap. The 1× panel keeps all 123 foreground pixels of the [Platinum9 source](../../design/menu/apple.png) and its black silhouette. The picker and high-density panels use [Platinum’s vector adaptation](../../design/menu/apple.svg). [Notices](../../NOTICES.md#optional-menu-symbols) list the sources and owners.

If an Apple selection predates a display scale change, select the same symbol again and click **Apply** to refresh its panel artwork. No background process watches for scale changes. The chooser updates its previews whenever its display density changes.

## Xfce checks

The strips below collect the applications menu button after applying each choice in a virtual Xfce session. They follow the picker’s order and end with the original computer.

![All 19 symbols on the standard-density panel](menu-hidpi/panel-1x.png)

![All 19 symbols on the double-density panel](menu-hidpi/panel-2x.png)

The [1×](menu-hidpi/xfce-1x.txt) and [2×](menu-hidpi/xfce-2x.txt) tests cover activation, reopening, switching between saved Apple densities and restoring the computer. The [3× and 4× checks](menu-hidpi/preview.txt) exercised only the GTK picker with simulated settings. Physical and mixed-density displays have not been tested.

Run the live checks with a prepared Xfce root and a fresh output directory.

```sh
tests/xfce/preview "$XFCE_ROOT" "$OUT/1x" tests/regression/typography.py 800x600 1
tests/xfce/preview "$XFCE_ROOT" "$OUT/2x" tests/regression/typography.py 1600x1200 2
python3 tests/icons/menu.py "$OUT/1x" "$OUT/2x"
```
