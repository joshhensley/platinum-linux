# RC8 G82–G86 · Frames, controls and type

## G82 · Reference

The [native measurements](G01-pixels.txt) and [scene instructions](../reference.md) supply our English Finder reference. RGB values come from the Mac OS 9.0 guest at 640 × 480. Mac OS 8.5 matches the sampled title, controls and bar. We use the 9.0 scrollbar arrangement. Mac OS 9.1 remains the design target and its book illustrations guide behavior. A native 9.1 pixel capture remains outstanding.

The live GTK 3 fixture sets the outside window width to 387 logical pixels to align the Developer title and controls. It places the default button and the scrollbar in the same window so one capture covers parts of several native scenes. The test aligns those parts individually. Ink positions refer to the window, menu or button being tested.

| Display | Active | Inactive | Open menu | Comparison |
| --- | --- | --- | --- | --- |
| 1× | [Developer](rc8-visual/1x/specimen.png) | [Infinite HD](rc8-visual/1x/inactive.png) | [File](rc8-visual/1x/menu.png) | [RGB strips](rc8-visual/comparison-1x.png) |
| 2× | [Developer](rc8-visual/2x/specimen.png) | [Infinite HD](rc8-visual/2x/inactive.png) | [File](rc8-visual/2x/menu.png) | [RGB strips](rc8-visual/comparison-2x.png) |

## G83 · Pixel comparison

[Results](rc8-visual/checks.txt) cover 13 probes. All 260 sampled positions at 1× and all 1,040 physical samples at 2× matched. The 2× reference replicates each 9.0 pixel into a 2 × 2 block. The comparison strips follow the report order. Each group shows the reference, Xfce result, equal blend and difference, with changed pixels marked red. The tool rejected a test copy with just one changed pixel at (115, 1) in the 2× active window. Unsampled regions, rounded shapes and glyph outlines can still differ.

## G84 · Window frames

The active title keeps its 22-pixel height, six ridge pairs and three 12-pixel controls at 1×. The title, controls and inactive band scans double exactly. The 2× Xfwm theme now raises active and inactive text by one physical pixel, putting the top of the Developer ink at y12 instead of y13. Xfwm centers text between controls and omits the Finder proxy icon.

## G85 · GTK 3

The default button measures 59 × 20 with a 65 × 26 outside ring. The bevel now has a recessed highlight and the correct lower shadow. Scrollbars gain the second trough edge, four grip lines and the two-row thumb shadow. The File highlight gains the dark bottom edge and the first row has a lit left edge. The five custom accents derive the edge from the selected color. Explicit error dialogs use the measured red for six pairs of stripes in GTK content. Xfwm retains its normal title on those dialogs.

## G86 · Text

The File label starts seven pixels from the left edge. The Open and Print ink starts 22 pixels into the popup. All six specimens match the target ink heights and vertical positions at each density. At 1× File measures one pixel wider and Infinite HD one pixel narrower. At 2× the separately hinted Charcoal outlines differ by up to five physical pixels in width. [Font checks](rc8-visual/fonts.txt) confirmed the 12px Classic override, Smooth restoration and unchanged 24px Charcoal and 10px/20px Geneva. The density check allows one pixel of width error at 1× and the larger of two pixels or 4% rounded at 2×.

## Repeat

Use the prepared Arch x86-64 Xfce 4.20 fixture and ImageMagick. The previews run in disposable Xvfb sessions at 96 dpi, compositing off. The GTK widget, window control and keyboard menu suites passed separately at 1×.

~~~sh
set -e
out=$(mktemp -d)
python tests/reference/verify.py
python tests/appearance/rendering.py
python tests/appearance/palette.py
for scale in 1 2; do
  tests/xfce/preview "$XFCE_ROOT" "$out/${scale}x" tests/reference/live.py 1280x800 "$scale"
done
python tests/reference/density.py "$out" --output "$out"
for suite in frames chrome widgets; do
  tests/xfce/preview "$XFCE_ROOT" "$out/$suite" "tests/$suite/test.py"
done
~~~

Running `python tests/reference/density.py` alone reads the archived captures. Use fresh captures to verify changes to the theme. Sources are `tools/frames.py`, `tools/accents.py`, the generated Xfwm configuration and accent styles, `widgets.css`, `chrome.css`, `tests/reference/live.py`, `tests/reference/density.py` and the stop-alert color check in `tests/regression/test.py`.
