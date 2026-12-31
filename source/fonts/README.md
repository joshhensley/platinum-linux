# Macintosh font collection

Imported from [JohnDDuncanIII/macfonts at 2091a81](https://github.com/JohnDDuncanIII/macfonts/tree/2091a81a224136df1529256a701c27638aebf84e) on 2026-12-26. The [upstream notes](macfonts/README.md) and accompanying terms are retained. The full library ships in the core archive and stays outside the installed font path. Redistribution terms are managed externally.

The snapshot preserves nonempty tracked files except screenshots under Screenshots/ and the upstream .gitignore. The Personal/powerline-fonts gitlink has no upstream .gitmodules entry or bundled files. Empty files, including Macintosh OS 9/Charcoal and Macintosh OS 9/Chicago, contain no usable font data. Verify from this directory with `sha256sum -c SHA256SUMS`.

Fontconfig scanned 145 TrueType, 9 OpenType and 104 dfont files successfully. Six additional .ttf names in .finf are metadata sidecars. There are also 56 FontForge source files. Counts refer to files, not distinct families.

## Earlier development specimens

![Isolated Pango samples with pixel sizes](specimen.png)

The specimen uses Pango with only these four files visible to Fontconfig. Sizes are pixels, not points. Test at native resolution.

| Role | Relative path under macfonts | Notes |
| --- | --- | --- |
| Menus and titles | Charcoal_10.11/System Charcoal SFNSText-Regular.ttf | System Charcoal conversion. Select one file explicitly because several variants resolve to the same family and style. |
| Classic alternative | Macintosh OS 9/ChicagoFLF.ttf | ChicagoFLF recreation |
| Small labels | Macintosh OS 1-6/OS X/Geneva_12.dfont | Geneva_12 bitmap. Other strikes have separate names. |
| Fixed-width sample | Macintosh OS 1-6/OS X/Monaco_11.dfont | Monaco_11 bitmap. Also available at 15 pixels. |

Avoid installing the whole tree. The bitmap samples below predate the current profile.

## Installed by the theme

The [active files](../payload/fonts/Platinum) are verified by [assets.json](../assets.json). Charcoal and Monaco are from grassmunk/Platinum9, Chicago from nikdog/chicago-font. See [source revisions](comparisons.tsv). Geneva 10px by [jnothinglol](https://fontstruct.com/fontstructions/show/2842994/geneva-10px) provides desktop labels. Barlow Medium and Fira Sans Bold provide fallback coverage. Chicago and Monaco are available for manual selection.

## Archive only

The alternates directory includes the Geneva OTF with its companion notices, todylu’s modified Monaco and comparison faces from [Google Fonts](https://github.com/google/fonts/tree/main/ofl) including Asul, Barlow, Carlito, Fira Sans, Hind and Lato. Each Google family includes its OFL text. The original macfonts snapshot is unchanged. Do not add this whole directory to Fontconfig. Several variants share internal names.
