# RC10 file action artwork

[Artwork comparison](v1.0.0-rc.10/actions/comparison.png) · [GTK lookup results](v1.0.0-rc.10/actions/lookup.txt) · [Source drawings](../../tools/action_icons.py)

RC9 puts some pale toolbar icons next to stronger lavender folder and navigation assets. At 16 pixels the outline of a few actions is faint against the toolbar. The creative direction review recommended consistent outlines, weight and lighting for the actions people use when opening, moving and finding files.

RC10 introduces 13 original action drawings for 34 icon names. The open and new folder actions use lavender surfaces. Copy, Paste and New Document use the same paper and graphite treatment. Cut retains scissors, Find keeps a magnifying glass, and Save uses a disk silhouette with a pencil for Save As. Gold accents mark the new item, and restrained brick accents distinguish Delete and Cut at small sizes. Undo and Redo reflect one raster exactly. Back, Forward and Up keep their existing artwork and aliases. The original NineIcons files and checksums remain part of the build.

The contact sheet compares actual 16-pixel icons and enlargements with the pinned RC9 drawings. Each new master uses a square canvas, binary alpha and a small flat palette. The theme renders masters at 16, 24, 32 and 48 logical pixels. Higher integer densities preserve the logical grid. GTK continues to apply sensitivity and state styling to its buttons.

The scratch build passed the icon test suite, including exact 2×–4× enlargement where applicable, paired navigation bounds, recognized names and system fallback. The action-specific test checks all four logical sizes for binary alpha, a restricted palette, distinct drawings and exact Undo/Redo reflection. Hardware or system tray icon states fall outside this pass.
