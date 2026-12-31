# Platinum 1.0 · First public release

The starting point is [v0.9.0](evidence/G76.md), the feature-complete local Xfce/X11 release. The [checklist](../CHECKLIST.md#initial-stable-public-release--100) tracks nine goals. See the [compatibility freeze](support.md) for scope. The release is complete when an unauthenticated user can obtain the published packages, verify them and successfully install and remove Platinum.

**Features are frozen for 1.0. [RC14](evidence/RC14.md) is the final planned release candidate.** Use the signed RC14 downloads for [physical Xfce checks](hardware-rc14.md), accessibility review and candidate acceptance. Defer enhancements to the [post-1.0 list](#after-10). If a release blocker requires a product change, issue a new candidate and repeat the affected checks before acceptance.

## Sequence

| Milestone | Goals | Exit condition |
|---|---|---|
| Freeze | G77–G79 | Compatibility promises, distribution scope and signing rehearsal documented |
| Release candidate | G80–G82 | Candidate built and tested on physical desktops, with accessibility and endurance evidence |
| Acceptance | G83 | Blockers resolved and the exact candidate approved. Repeat on a new candidate after product changes |
| 1.0.0 | G84–G85 | Stable build verified, approved, published and checked through its public download links |

G78 and G79 can proceed together after G77. G81 and G82 can run concurrently on separate machines. Reserve isolated sessions for memory measurements. Measure idle cost alongside changes. Maintain offline installation, user-level restoration and zero resident Platinum helpers in the default profile.

The [public release](evidence/RC14.md) uses the owner’s downloads-only GitHub repository and designated SSH release key. The private development history stays separate. G81 requires physical X11 results. The owner deferred the G82 endurance run. G83 acceptance, stable build review and explicit stable publication approval remain outstanding. Follow the [release procedure](releases.md) and keep licensing administration external.

## After 1.0

These are proposed priorities, outside the release criteria. Choose compatible fixes for patch releases and features for minor releases. Schedule experimental work only after measuring its overhead.

| Priority | Proposal | First useful outcome |
|---|---|---|
| 1.0.x | Field reliability | Reproduce reported problems and add a regression fixture for each fix |
| 1.1 | Package distribution | Evaluate repository-based updates for the [existing DEB, RPM and Arch packages](releases.md#future-package-repositories) |
| 1.1 | Display profiles | Remember wallpaper, scaling preferences and panel placement by display arrangement without a resident service |
| 1.1 | Setup diagnostics | Export a redacted troubleshooting report after preview and show a settings diff before restore |
| 1.1 | Accessibility and language | Add a high-contrast preset, translatable labels and tests for long strings and missing glyphs |
| 1.2 | Finder and icon polish | Refine Thunar lists, removable media, document types, Trash states and common third-party application icons |
| 1.2 | Classic variants | Offer a cohesive Mac OS 8.6 appearance with period palettes and controls, building on the existing Chicago preset |
| 1.2 | Toolkit parity | Expand GTK 4 and Qt 6 application fixtures, then fix the highest-impact mismatches |
| Research | Wayland | Revisit [G19](../goals/G19.md) in an isolated session and inventory gaps in decorations, display control and restoration |
| Experimental | Application menus | Expand [RC8 coverage](evidence/RC8-apps.md) for dynamically populated menus. Keep window commands accessible during a panel outage. |
