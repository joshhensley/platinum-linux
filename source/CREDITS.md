# Credits · Project index

A guide to the attribution records kept alongside each part of Platinum. Follow the links for contributor names, upstream projects, individual files and the decisions each informed.

| Category | Records |
|---|---|
| Publisher | **not joshing.** · notjoshing.com · [Night Shift banner](docs/art/platinum.svg) · [About This Computer](payload/platinum/system.py) |
| Distributed resources | [Release notices](NOTICES.md) · [File origins](assets.json) · [Session effects and illustration](session.json) |
| Public releases and documentation | [Development README](README.md) · [README references](docs/reference.md#readme-references) · [RC3 publication and verification](docs/evidence/RC3.md) |
| Native packaging and installation | [RC4 sources and tests](docs/evidence/RC4.md) · [RC5 panel integration](docs/evidence/RC5.md) |
| Icon artwork | grassmunk and Platinum9 contributors · [NineIcons sources, changes and checks](docs/evidence/RC6.md) · [Name mappings](design/NineIcons/map.json) · [Original hashes](design/NineIcons/SHA256SUMS) · [High-density adaptations](docs/evidence/RC14.md) |
| Creative direction | [Mac OS 9 comparison and icon remaster audit](docs/evidence/icon-remaster-direction.md) |
| RC10 icon artwork | [Documents](docs/evidence/RC10-documents.md) · [File actions](docs/evidence/RC10-actions.md) |
| 48px artwork | drgordbord · [Nine Icons 48X and HiDPI selection](docs/evidence/RC8-density.md) |
| Font comparisons | [WayBackMac and the RC8 raster audit](docs/evidence/RC8-sharpness.md) |
| Desktop photography and illustration | [Desktop picture archive and owner-supplied image](docs/evidence/G54.md) · [Session design](docs/evidence/G20.md) |
| Design history and source books | [Reference library](docs/reference.md) · [Guest captures](docs/evidence/G01.md) |
| Other Linux desktops and authors | [Original themes, forks, icons and articles](CHECKLIST.md#research-starting-points) · [Image integration review](docs/evidence/G53.md) |
| Menu symbols | [Apple and Simple Icons attribution](NOTICES.md#optional-menu-symbols) · [Vector sources and display checks](docs/evidence/menu-hidpi.md) · [RC13 screenshots and tests](docs/evidence/RC13.md) |
| Text rendering | [RC7 Charcoal and Geneva comparison](docs/evidence/RC7.md) |
| Finder layout | [RC9 Thunar preferences and test results](docs/evidence/RC9-finder.md) |
| Application menus | [RC9 Thunar bridge and reference implementations](docs/evidence/RC9-thunar.md) |
| Type designers and preservation | [Collection provenance](fonts/README.md) · [Upstream acknowledgments](fonts/macfonts/README.md#essential-people) · [File ledger](fonts/SHA256SUMS) |
| Font comparisons | [Repositories, revisions and hashes](fonts/comparisons.tsv) · [Results and alternatives](docs/evidence/T01.md) |
| Bundled bitmap recreation | jnothinglol · Geneva 10px · [Source and attribution](NOTICES.md#bundled-typefaces) · [Detection test](tests/installer/fonts.py) · [Format comparison](docs/evidence/T03.md) |
| Offline collection | [Six installed faces and archive-only variants](docs/evidence/T04.md) · [Google Fonts, FontStruct and GitHub sources](fonts/README.md#installed-by-the-theme) |
| Bundled fallback fonts | [Fira Sans Bold and Barlow Medium, authors and trials](docs/evidence/T02.md) · [Fira Sans license](payload/fonts/Platinum/FiraSans/OFL.txt) · [Barlow license](payload/fonts/Platinum/Barlow/OFL.txt) |
| Toolkit and application research | [GTK, cursors and store references](docs/reference.md#application-integration-references--26-december-2026) · [Qt](docs/evidence/G46.md) · [Menu experiments](docs/evidence/G12.md) |
| Desktop engineering | [Panel](docs/evidence/G10.md) · [Control strip](docs/evidence/G11.md) · [Window frames](docs/evidence/G05.md) · [Icon coverage](docs/evidence/G49.md) · [Pointer coverage](docs/evidence/G50.md) |
| Validation and release practice | [Baseline environment](docs/evidence/G03.md) · [Distribution tests](docs/evidence/v080.md) · [Versioning](docs/releases.md) |
| Physical Xfce testing | [RC14 test sheet](docs/hardware-rc14.md) · [RC10 checklist](docs/hardware-rc10.md) |
| Startup artwork | [RC11 references and VM results](docs/evidence/RC11.md) |
| Installation and desktop usability | [RC12 checks and screenshots](docs/evidence/RC12.md) |
| Build and qualification | [Build guide](docs/build.md) · [Toolchain](docs/evidence/G70.md) · [Local checks](docs/evidence/G72.md) |
| 0.9 qualification | [Desktop distributions](docs/evidence/G74.md) · [Performance](docs/evidence/G75.md) · [Release verification](docs/evidence/G76.md) |

## Editing the index

With each goal, credit new contributors in its evidence and connect the record to this index. Include creator, work, public permalink, version or retrieval date, use and any changes. Distinguish bundled material from development specimens, research leads and system dependencies. Keep private share tokens out of links. Add hashes for acquired files and retain upstream notices. Record unknown authors as unresolved. Before tagging, run `python tests/reference/credits.py` to check these links, review new sources and reconcile distributed files with the manifests and [external clearance process](docs/evidence/G02.md).
