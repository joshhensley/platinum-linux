# Mac Classic work checklist

[0.9.0 qualification](docs/evidence/G76.md) · [Build guide](docs/build.md) · [Credits](CREDITS.md)

Proposed baseline · Mac OS 9.1 Platinum on Xfce 4.20 with X11. Use 8.5–8.6 for comparison. The [installed profile](docs/evidence/G15.md) measured 17.911 MiB below clean Xfce in the isolated fixture, meeting the historical target of ≤25 MiB additional idle PSS. [0.8.0 verification](docs/evidence/v080.md) · [0.7.0 verification](docs/evidence/v070.md) · [0.6.0 verification](docs/evidence/v060.md) · [0.5.0 verification](docs/evidence/v050.md) · [0.4.0 verification](docs/evidence/v040.md) · [0.3.0 verification](docs/evidence/v030.md) · [0.2.0 verification](docs/evidence/v020.md) · [Release procedure](docs/releases.md) · [RC2 release and verification](docs/evidence/RC2.md) · [Original core release](docs/evidence/G16.md).

## Running a goal

Open this repository in Codex and use the following prompt, substituting the desired ID.

> Complete G01 from CHECKLIST.md. Read its linked goal file, follow the shared rules, verify the acceptance checks and update the checklist. Stop after that goal.

G01, G02 and G03 can start independently. The first visual checkpoint is G09. G16 finishes the core release candidate. G17–G20 are optional. A dependency means its evidence must be available before work starts.

## Shared rules

- Work in the repository and disposable test sessions. Leave the host desktop and system settings untouched.
- Update [Credits](CREDITS.md) for new resources and research. Run `python tests/reference/credits.py` before closing a goal.
- Prefer native Xfce components and static assets. Justify and measure any new persistent process.
- Use original or cleared assets. Track new distributed files in the manifest once G02 exists.
- Save results in docs/evidence/GNN.md with commands, environment, outputs or capture paths, limitations and changed files. Mark the box only after verification. If blocked, record the missing check and leave the box open.
- Keep implementation separate from optional extensions. Recheck the installer, manifest and performance impact when adding a distributable extension.

## Reference and measurement

- [x] [G01 · Reference specification](goals/G01.md)
- [x] [G02 · Asset and source audit](goals/G02.md)
- [x] [G03 · Clean Xfce baseline](goals/G03.md)

## First working desktop

- [x] [G04 · Palette and typography](goals/G04.md) — needs G01, G02
- [x] [G05 · Window frames and shading](goals/G05.md) — needs G03, G04
- [x] [G06 · GTK 3 controls](goals/G06.md) — needs G03, G04
- [x] [G07 · Menus and client-side title bars](goals/G07.md) — needs G05, G06
- [x] [G08 · Core icon theme](goals/G08.md) — needs G02, G04
- [x] [G09 · Finder-style desktop](goals/G09.md) — needs G05, G06, G08

## Desktop behavior

- [x] [G10 · Top panel and window menu](goals/G10.md) — needs G07, G09
- [x] [G11 · Control Strip](goals/G11.md) — needs G10
- [x] [G12 · Global menu feasibility](goals/G12.md) — needs G10

## Release checks

- [x] [G13 · Reversible installer](goals/G13.md) — needs G11, G12
- [x] [G14 · Visual and functional regression suite](goals/G14.md) — needs G13
- [x] [G15 · Memory and CPU verification](goals/G15.md) — needs G14
- [x] [G16 · Release candidate](goals/G16.md) — needs G15

## Optional extensions

- [x] [G17 · Classic cursor pack](goals/G17.md) — needs G02, G04, G13
- [x] [G18 · GTK 4 compatibility](goals/G18.md) — needs G07, G13
- [ ] [G19 · Wayland feasibility](goals/G19.md) — needs G14
- [x] [G20 · Optional sounds and startup artwork](goals/G20.md) — needs G02, G13

## Visual fidelity

- [x] [G21 · Mac OS 9 visual fidelity audit](goals/G21.md) — needs G01, G14

- [x] [G22 · Charcoal-style typography](goals/G22.md) — needs G21
- [x] [G23 · Expanded Linux application icons](goals/G23.md) — needs G08
- [x] [G24 · Finder-style folder refinements](goals/G24.md) — needs G09, G22
- [x] [G25 · Clickable Control Strip](goals/G25.md) — needs G11, G21
- [x] [G26 · Desktop pattern collection](goals/G26.md) — needs G09, G13
- [x] [G27 · Platinum Appearance preferences](goals/G27.md) — needs G13, G26, G29
- [x] [G28 · Classic menus and alert dialogs](goals/G28.md) — needs G07, G21, G22
- [x] [G29 · Highlight color variants](goals/G29.md) — needs G06, G13, G21

## Classic System Experience · 0.4.0

[Optional session media](goals/G20.md) is tracked under Optional extensions.

- [x] [G30 · Classic login and logout](goals/G30.md) — needs G13, G20
- [x] [G31 · About This Computer](goals/G31.md) — needs G10, G27
- [x] [G32 · Classic application switcher](goals/G32.md) — needs G10, G25
- [x] [G33 · Expanded Control Strip modules](goals/G33.md) — needs G25, G27, G31, G32

## Setup and saved profiles · 0.5.0

- [x] [G34 · Graphical component installer](goals/G34.md) — needs G13
- [x] [G35 · Compatibility checks](goals/G35.md) — needs G34
- [x] [G36 · Graphical recovery](goals/G36.md) — needs G34
- [x] [G37 · Saved appearance profiles](goals/G37.md) — needs G27
- [x] [G38 · Cross-distribution Xfce tests](goals/G38.md) — needs G35, G36

## Classic desktop refinement · 0.6.0

Run G44 first and repeat the comparison after the visual changes.

- [x] [G39 · Finder-style desktop](goals/G39.md) — needs G24, G44
- [x] [G40 · Classic menu bar](goals/G40.md) — needs G32, G44
- [x] [G41 · Window fidelity](goals/G41.md) — needs G22, G44
- [x] [G42 · Control Panels](goals/G42.md) — needs G27, G40
- [x] [G43 · Expanded icons](goals/G43.md) — needs G23
- [x] [G44 · Visual fidelity audit](goals/G44.md) — needs G01
- [x] [G45 · Accessibility and keyboard navigation](goals/G45.md) — needs G42

## Application integration · 0.7.0

- [x] [G46 · Qt Widgets and Kvantum](goals/G46.md) — needs G53
- [x] [G47 · GTK 4 controls](goals/G47.md) — needs G18
- [x] [G48 · Cross-toolkit dialogs](goals/G48.md) — needs G46, G47
- [x] [G49 · Large desktop icons](goals/G49.md) — needs G43
- [x] [G50 · Cursor coverage](goals/G50.md) — needs G17
- [x] [G51 · Desktop pictures](goals/G51.md) — needs G37
- [x] [G52 · Application and performance regression](goals/G52.md) — needs G48, G49, G50, G51
- [x] [G53 · Blue9 integration review](goals/G53.md) — needs G44

## Packaging and upgrades · 0.8.0

- [x] [G54 · Classic desktop pictures](goals/G54.md) — needs G51
- [x] [G55 · Installation status](goals/G55.md) — needs G13
- [x] [G56 · In-place upgrades](goals/G56.md) — needs G13
- [x] [G57 · Graphical upgrades](goals/G57.md) — needs G55, G56
- [x] [G58 · Portable release packaging](goals/G58.md) — needs G34
- [x] [G59 · Release verification](goals/G59.md) — needs G54–G58

## Typography preparation · before 0.9

- [x] [T01 · Typography and source credits](goals/T01.md) — [Credits](CREDITS.md) · [Evidence](docs/evidence/T01.md)
- [x] [T02 · Bundle and validate Charcoal and Geneva substitutes](docs/evidence/T02.md)
- [x] [T03 · Verify local Geneva 10px in Xfce](docs/evidence/T03.md)
- [x] [T04 · Bundle the font library and verify the offline build](docs/evidence/T04.md)


## Reliability · alpha.2

- [x] [G60 · Freedesktop and XDG compliance](goals/G60.md)
- [x] [G61 · Versioned migration inventory](goals/G61.md)
- [x] [G62 · Interruption recovery and repair](goals/G62.md)
- [x] [G63 · Multi-monitor first login](goals/G63.md)

## Desktop experience · alpha.3

- [x] [G64 · Appearance typography](goals/G64.md)
- [x] [G65 · Portable profiles](goals/G65.md)
- [x] [G66 · Accessible sizing](goals/G66.md)
- [x] [G67 · Desktop fidelity](goals/G67.md)
- [x] [G68 · Icon compatibility](goals/G68.md)

## Build and release engineering · beta.1

- [x] [G69 · Build interface](goals/G69.md)
- [x] [G70 · Reproducible generation](goals/G70.md)
- [x] [G71 · Distribution staging](goals/G71.md)
- [x] [G72 · Release gates](goals/G72.md)
- [x] [G73 · Documentation and credits](goals/G73.md)

## Qualification · 0.9.0

- [x] [G74 · Distribution checks](goals/G74.md)
- [x] [G75 · Performance qualification](goals/G75.md)
- [x] [G76 · Local release](goals/G76.md)

## Initial stable public release · 1.0.0

[Release plan](docs/roadmap.md) · [Release procedure](docs/releases.md) · [Post-1.0 proposals](docs/roadmap.md#after-10)

### Release foundation

- [x] [G77 · Release scope and compatibility](goals/G77.md) — [verification](docs/evidence/G77.md)
- [x] [G78 · Public distribution inventory](goals/G78.md) — [downloads-only inventory](docs/evidence/G78.md)
- [x] [G79 · Release authentication and build rehearsal](goals/G79.md) — [verification](docs/evidence/G79.md)

### Candidate qualification

**Feature freeze** · RC14 is the final planned candidate for 1.0. Only a release blocker warrants another RC. Track enhancements [after 1.0](docs/roadmap.md#after-10).

- [x] [RC14 · Reliable Thunar menus and high-density artwork](goals/RC14.md) · [Release checks](docs/evidence/RC14.md)
- [x] [RC13 · Remastered menu symbols](goals/RC13.md) · [Release checks](docs/evidence/RC13.md)
- [x] [RC12 · From download to daily use](goals/RC12.md) · [Release checks](docs/evidence/RC12.md)

- [x] [RC11 · Login and startup artwork](goals/RC11.md) · [VM evidence](docs/evidence/RC11.md)

- [x] [RC10 · High-density artwork and menu bar](goals/RC10.md) · [Release checks](docs/evidence/RC10.md)

- [x] [RC9 · Thunar and application menus](goals/RC9.md) · [Release checks](docs/evidence/RC9.md)

- [x] [RC8 · Visual fidelity and the menu bar](goals/RC8.md) · [Release checks](docs/evidence/RC8.md)

- [x] [RC7 · Text rendering and wallpaper integration](goals/RC7.md) · [Release checks](docs/evidence/RC7.md)

- [x] [RC6 · NineIcons and Xfce coverage](goals/RC6.md) · [Release checks](docs/evidence/RC6.md)

- [x] [RC5 · One graphical installation for the classic desktop](goals/RC5.md) · [Public RC5 and verification](docs/evidence/RC5.md)

- [x] [RC4 · Native installation and release experience](goals/RC4.md) · [Public RC4 and verification](docs/evidence/RC4.md)

- [x] [G80 · First release candidate](goals/G80.md) — [signed local candidate](docs/evidence/G80.md) · [Public RC3](docs/evidence/RC3.md)
- [ ] [G81 · Physical desktop qualification](goals/G81.md) — [RC14 hardware checklist](docs/hardware-rc14.md) · [physical results pending](docs/evidence/G81.md)
- [ ] [G82 · Accessibility and endurance](goals/G82.md) — [Accessibility and idle checks, endurance deferred by owner](docs/evidence/G82.md)

### Stable release and publication

Include the [signed native packages](docs/releases.md#native-packages-for-rc3-and-every-subsequent-release) in every release review and download check. [RC3 results](docs/evidence/packages-rc3.md)

- [ ] [G83 · Candidate acceptance](goals/G83.md) — needs G81–G82
- [ ] [G84 · Stable artifacts and release review](goals/G84.md) — needs G83
- [ ] [G85 · Public launch and verification](goals/G85.md) — needs G84 and explicit owner approval

## Research starting points

- [Platinum9](https://github.com/grassmunk/Platinum9) and [Platinum9.1](https://github.com/timnetworks/Platinum9) for frames and desktop setup. [Corymalon](https://github.com/corymalon/Platinum9) adds GTK 3 and installer work.
- [B00merang](https://github.com/B00merang-Project/Mac-OS-9), [nestoris](https://github.com/nestoris/Mac-OS-9) and [moltensoftware](https://github.com/moltensoftware/Mac-OS-9-Classic-XFCEfixes) for widgets, inactive windows and header bars.
- [SevenIcons](https://github.com/moltensoftware/SevenIcons) and [compatibility fork](https://github.com/h4rm0n1c/SevenIcons) for coverage and alias handling.
- [Infinite Mac](https://infinitemac.org/), [Tao of Mac](https://taoofmac.com/space/blog/2022/04/12/2330) and [Lunduke](https://lunduke.substack.com/p/make-linux-look-like-macos-9) for reference scenes and fidelity issues.
