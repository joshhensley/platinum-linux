# RC8 · Sharpness and source selection

## Artwork

[Drgordbord's Nine Icons 48X](https://www.pling.com/p/1749686/) combines Platinum9 and Chicago95 with new work. The downloaded archive NineIcons48x.tar.gz had SHA-256 ff40560cc92d633d25ba4bf824da0ed2261b1f6c00be3bf8f27e63cb3f941897. We used 28 regular PNG files for places and document types. See the [icon audit](RC8-density.md) for pixel comparisons. Existing bitmap masters and integer enlargement preserve the silhouettes, bevels and limited color palettes. No generative enhancement was used.

## Charcoal comparison

The [WayBackMac Charcoal specimen](https://waybackmac.com/fonts/charcoal) links to an OS 8 webfont. The file at /assets/fonts/os8/Charcoal.woff2 had SHA-256 9356e77153586aa0978bf656f565c5916075458469934823cfcba957cc252c18. The downloaded face contains TrueType outlines. It has 377 Unicode mappings versus 409 in the bundled face. The [FontStruct Charcoal 12 recreation](https://fontstruct.com/fontstructions/show/2813611/charcoal-12) describes a limited character set, so it was excluded.

We decompressed the WOFF2 with FontTools and passed separate directories to Fontconfig. At 96 dpi Pango rendered “File   Edit   View   Save changes?   Applications   0123456789” identically at 9pt and 18pt for both originals. No webfont is redistributed. [Comparison](v1.0.0-rc.8/charcoal.png) shows the bundled face above the alternate at each size. Forcing monochrome edges at 24px lost smooth diagonal detail. Classic targets only the native small Charcoal size. Smooth follows the desktop settings.

See [live GTK measurements](RC8-visual.md) for measured bearings and width differences, and [raster results](v1.0.0-rc.8/type-samples.txt) for the shipped families. The glyph tests cover common Latin interface text. Third-party application drawing, fallback languages and mixed-scale monitors can differ.
