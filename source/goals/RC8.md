# RC8 · Visual fidelity and the menu bar

RC8 IDs are local to this milestone. The stable G82–G85 release gates remain separate.

- [x] G82 Establish reference scenes, versions and provenance.
- [x] G83 Generate repeatable pixel comparisons and fail on discrepancies.
- [x] G84 Compare active and inactive Xfwm geometry at both scales.
- [x] G85 Refine GTK controls against sampled colors and dimensions.
- [x] G86 Verify font placement and Classic / Smooth behavior.
- [x] G87 Match the menu bar and check panel edges and menu positions.
- [x] G88 Validate high-density rendering at integer scales.
- [x] G89 Audit icon resolution and fill gaps with matching artwork.
- [x] G90 Provide optional focused-window commands while preserving local access.
- [x] G91 Exercise restart, unsupported windows, undo and restore.
- [x] G92 Expose desktop commands when the desktop has focus.
- [x] G93 Provide a window switcher with current-window feedback.
- [x] G94 Document app coverage and test packages across distributions.
- [x] G95 Measure session overhead and rendering at both scales.
- [x] G96 Qualify, sign, publish and download the public artifacts.

Record results in [RC8 evidence](../docs/evidence/RC8.md). Keep the optional feature off on upgrades. Preserve user settings and leave physical desktop qualification open pending hardware feedback.

## Sharpness acceptance · G86–G89

Check every shipped icon name through GTK at 16, 24, 32 and 48 logical pixels, at both densities. Prefer verified native artwork that improves detail and preserves the original forms. Check the alpha edges, compare alternative masters, and use exact integer enlargement for pixel art where a matching master is absent. Consider AI upscaling for unresolved graphics only when a visual comparison supports it. Preserve artist attribution and record rejected sources.

Render all shipped interface faces at their intended sizes with Pango and check title, menu and label ink against native references. Record fallback behavior, physical pixel placement and differences between Classic and Smooth. Test live panel symbols and window controls on both display scales. Requalify the complete release if the assets change.
