# Platinum desktop reference

Target the English Mac OS 9.1 Finder with the standard Platinum appearance. Use the dimensions below as a **9.0 proxy**, pending a native 9.1 capture. The first comparison should be a pair of overlapping windows. It exposes differences in title contrast, frame depth, stripe pitch and typography in a single scene.

## Evidence and setup

- **9** — [Infinite Mac, Mac OS 9.0](https://infinitemac.org/1999/Mac%20OS%209.0). Apple menu → About This Computer displayed Mac OS 9.0. The public timeline did not offer 9.1. The bundled disks, Stickies, background and module selection are properties of this guest image. Do not reproduce the welcome notes or assume its preferences are factory defaults.
- **8** — [Infinite Mac, Mac OS 8.5](https://infinitemac.org/1998/Mac%20OS%208.5), identified by the launch preset. Same procedure for comparison.
- **Book** — [Mac OS 9.1 Black Book, 2001](https://vintageapple.org/macbooks/pdf/Mac_OS_9.1_Black_Book_2001.pdf). Use figure 1.14 for the Finder Window menu, figure 1.27 for shading and scrolling, and the Appearance control panel’s Fonts tab for type roles. These are qualitative 9.1 checks. No dimensions were taken from scaled book figures.

Use a fresh default Run session in each case. The measured canvas was 640 × 480, displayed at native size, browser zoom 100%, device scale 1, English menus. Color depth inside the guest and font smoothing settings were not verified. Sampled colors are screenshot RGB. Coordinates start at the guest’s upper left, with inclusive ranges. Every named scene below corresponds to a section in the [probe output](evidence/G01-pixels.txt). Action coordinates are approximate targets, not hit-box measurements.

## Four repeatable scenes

### 1. Overlap and WindowShade

Wait for the startup notes to settle. Activate the **Infinite HD** window by its title and leave it in place (9, main). Double-click the Developer folder in the first row. Leave the child in front without selecting an item (9, overlap and 8, old2). The inactive parent starts at (24,52), the child at (40,68). The child retains a small icon beside its centered title. Compare the following features before adjusting the file manager’s content density.

| Role | Native pixels and colors | Source |
|---|---|---|
| Active title | y 68–89 inclusive, 22 high including outer black edge and content divider. White at 69, base #CCCCCC, lower edge #999999. | 9 overlap, 8 old2, vertical scan x 97 |
| Ridges | Six pairs of white and #777777 rows at y 72–83. Break for title and controls. | Same scan |
| Controls | Close at x 44–55, zoom 393–404, shade 409–420. Each top edge spans 12 px at y 72. Keep the 4 px gap on the right. | 9 overlap, 8 old2, close and right scans |
| Inactive window | Parent outline #555555, flat #DDDDDD title, #777777 text. Ridges and control artwork disappear in the visible portion. | 9 overlap, 8 old2, frame and Infinite HD probes |
| Information band | y 90–110, white highlight, 18 rows #DDDDDD, #AAAAAA and black lower rules. White file area begins at 111. | 9 overlap, frame |
| Vertical scrollbar | x 405–420 including both black boundaries. Recessed #AAAAAA track, #9999FF thumb with #CCCCFF highlights and #333399 grip. | 9 overlap, track and scroll |

Click the far-right horizontal-line control near (415,78). The entire file area rolls away, leaving the title and its shadow over the parent (9, shade, last black row y 90). Click again to restore the same window (9, unshade). Keep zoom separate. Double-click shading is a proposed Xfwm shortcut, untested here. A Thunar preference for tabbed navigation may need adjustment to produce separate windows.

### 2. File menu

Return to the unselected Developer view. Press File near (52,10), hold and move into the first row near (85,28). Capture before release (9, open). Move outside the menu before releasing. Ignore the pointer and clock during comparisons.

- **9 overlap, bar** — top bar is 20 px at x 330. White first row, #DDDDDD through y 17, #999999 at 18 and black at 19. The guest desktop immediately below is #9999CC. This is a background sample, not a selection color.
- **9 open, highlight** — selected heading and item use #333399 with light text. Item starts with #6666CC at y 20 and continues through 35. Regular rows advance by 16 px as seen in the Open and Print ink positions. The divider at y 102–103 is #888888 then white.
- **9 open, right and bottom** — in this scene the menu starts at x 37 and ends at x 211, with a dark #222222 shadow at 212 and y 311. Fit translated text and shortcuts dynamically. Disabled Print is #777777. Keep space for checkmarks and submenu arrows.
- **9.1 correction, Book figure 1.14** — include a Window menu listing the desktop and open windows, with the current entry checked. The 9.0 menu bar lacks this entry. The right-side application switcher serves a different purpose. On Linux retain local commands if an application cannot export them.

### 3. Printer alert and default button

In the same 9 guest without a selected printer, choose File → Page Setup. Wait for the missing-printer alert (9, setup). Dismiss with OK. For Linux testing, use a fixture with a three-line message and a default button. Leave printer settings untouched.

| Role | Measurement | Source |
|---|---|---|
| Alert | At x 149 the first border is y 66. Red ridges alternate white and #FF6666 on #FFCCCC. The inner panel is #DDDDDD at y 90–187. Bottom shadow ends at 191. | 9 setup, alert |
| Message | Black ink starts at y 100, 116 and 132. Each line has 11 px of solid black ink vertically. | 9 setup, message |
| Default action | Outer ring x 432–496 by y 155–180 (65 × 26). Button x 435–493 by y 158–177 (59 × 20). Highlight white, lower bevel #AAAAAA and #777777. | 9 setup, left, right and button |

Reserve the red treatment for a stop alert. A normal preferences dialog, pressed state and keyboard focus ring still need direct comparison.

### 4. Control Strip

Observe the lower left before opening a menu (9, main). Click the ridged end tab near (172,468) once (collapsed), then the remaining tab near (10,468) once (restored). Both states stay attached to the same bottom edge. Check that the desktop remains usable while collapsed.

The strip covers y 456–479, 24 px including the shadow. On row 468 the final dark pixel moves from x 180 to 17 and back to 180, giving widths of 181 and 18 px in this module configuration (9 main, collapsed, restored, strip and tip scans). The exposed tab uses #CCCCCC. Let module count determine expanded width. Treat an Xfce panel’s auto-hide as an approximation until the persistent tab behavior is tested.

## Type specimens

The Book’s Fonts panel shows Charcoal for large system text, Geneva for small text and Geneva 10 for views. These are reference roles, not a verified guest font inventory or a redistribution grant. Measure fallback fonts by visible ink first. The following boxes include only pixels of the indicated foreground color, excluding softer edges. They are not advance widths or line heights.

| Specimen | Ink width × height | Top-left | Scene and sample |
|---|---|---|---|
| File | 20 × 9 | 44,5 | 9 overlap and 8 old2, black |
| Developer | 64 × 11 | 211,74 | 9 overlap and 8 old2, black |
| Infinite HD | 63 × 9 | 196,58 | 9 overlap and 8 old2, #777777 |
| ADB Parser | 56 × 8 | 72,149 | 9 overlap and 8 old2, black |
| Open | 30 × 11 | 59,39 | 9 open, black |
| OK | 15 × 9 | 457,163 | 9 setup, black |

## Comparison limits

In 8 old2 the upper arrow precedes the thumb, which begins at y 126. In 9 overlap the thumb starts at 111 and the arrows are paired below it. Scrolling options are configurable (Book, Appearance → Options). Use the paired arrangement as the project preference. Do not attribute the difference solely to OS version.

All 9.1 pixel values remain provisional. Native 9.1 theme preferences, inactive control hit areas, menu timing, actual font baselines, pointer acceleration and strip dragging were not measured. For the first HiDPI test, double the 1× geometry at 2× and check crisp edges. This scaling rule is a Linux design decision.

## Application integration references · 26 December 2026

These are research leads for 0.7.0. The Pling pages did not expose their package contents during review. No third-party files were installed or bundled.

| Reference | Evidence and proposed experiment |
|---|---|
| [Kvantum theme](https://www.pling.com/p/1766812/) | A [Plasma desktop report](https://www.reddit.com/r/KDEPorn/comments/1vj7fue/) identifies this ID as Mac9KvantumClassic. Verify the package first. Compare stock Qt, a palette alone and Kvantum in disposable X11 sessions. Test Qt 5 and 6 independently and keep any engine optional. |
| [GTK 3/4](https://www.pling.com/p/1749681/) | [KDE Store](https://store.kde.org/p/1749681/) identifies Colors Platinum. [Blue9](https://github.com/winblues/blue9) lists it for both GTK versions. Verify coverage in actual applications before claiming parity. Compare menus, disabled labels, focus and default buttons with Platinum and Platinum4. |
| [48x icons](https://www.pling.com/p/1749686/) | [KDE Store](https://store.kde.org/p/1749686/) identifies Nine Icons 48X. Request 48 logical pixels in Thunar at both scales and inspect which files GTK resolves. Our 16 and 32 logical sizes have 2× variants. Compare a small native 48 and 96 physical pixel set before expanding all 159 names. |
| [Retrosmart X11](https://github.com/mdomlop/retrosmart-x11-cursors) | Upstream describes black and white variants with optional alpha shading. Compare the black pointer against Platinum at 24 and 48 pixels on dark and light backgrounds. Check hotspots, resize arrows and busy states across GTK and Qt. |
| [512 Pixels wallpaper archive](https://512pixels.net/projects/mac-os-9-5k-wallpapers/) | The gallery lists 20 backgrounds. Try a user-selected picture with a centered crop and compare caption readability at 4:3 and 16:10. Keep picture scaling separate from tiled patterns and check memory and restoration before offering it. |

Start with the same open-file dialog in GTK and Qt. Check text clipping, focus, selection contrast, keyboard acceptance and cancellation at 1× and 2×. Record toolkit versions and screenshots. Test a missing Qt style plugin and confirm stock applications still launch after removal. Keep the Xfce baseline independent of Qt.

## README references

- [Awesome README](https://github.com/matiassingers/awesome-readme) led to [Sniffnet](https://github.com/GyulyVGC/sniffnet#download) for the package download table and [Doom Emacs](https://github.com/doomemacs/core) for the short navigation row.
- [thoughtbot](https://thoughtbot.com/blog/how-to-write-a-great-readme) informed the early installation and recovery guidance. [GitHub’s README guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) informed the links from the development README to the longer guides.
