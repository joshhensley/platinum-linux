# RC8 G90–G93 · Menu bar

## Design and safety

The opt-in [menu helper](../../payload/platinum/menubar.py) reads Xfwm focus and geometry through libwnck and menu commands through AT-SPI. It uses the accessible bounds of the Platinum panel’s second plugin, the expanding spacer. A GTK 3 child window stays within the panel on X11 and disappears with its parent during a panel outage. The right-hand Xfce tray, clock and window menu remain in place. If the mirrored menu is too wide, only the window list appears. If neither fits, the panel stays clear.

The [G12](G12.md) registrar experiment could deprive a Qt window of local commands during panel failure. RC8 leaves application menus in place. It neither registers a global menu service nor changes toolkit settings. The helper matches the foreground process and active frame title before reading menus. It checks focus, process ID, action label, visibility and sensitivity again on invocation. It does not synthesize shortcuts. Nested menus are populated on demand. Applications with header bars, custom controls or lazy menu entries may offer only a subset or a window list. Thunar in this test exported empty top-level menus until opened in the window. Its commands stay local. See [application coverage](RC8-apps.md).

Desktop focus presents File, Edit, View, Special, Window and Help. File offers New Folder, Open Desktop and Find Applications. Edit opens desktop or panel preferences. View navigates Home, Computer and Trash. Special opens Xfce settings or the log-out chooser. Window lists normal windows and dialogs, marks the active one and can activate its workspace. Help opens About This Computer. These are desktop commands, independent of selections in file manager windows.

## Reproduction

Use a disposable Arch x86-64 Xfce 4.20 root prepared for [G03](G03.md), GTK 3, AT-SPI 2, Wnck 3, Xvfb, D-Bus and XTest. The [driver](../../tests/appmenu/mirror.py) re-enables the accessibility bridge for the disposable panel and test applications. Run from the repository with the root path in XFCE_ROOT.

~~~sh
tests/xfce/preview "$XFCE_ROOT" /tmp/menu-1 tests/appmenu/mirror.py 1280x800 1
tests/xfce/preview "$XFCE_ROOT" /tmp/menu-2 tests/appmenu/mirror.py 1920x1200 2
~~~

The helper runs only when enabled. Its PSS readings are individual snapshots from smaps_rollup at desktop focus with the accessibility bus already active. They exclude startup costs for the AT-SPI bus and registry, changes inside other applications and any shift in shared-page accounting. They should not be added directly to full-session medians.

## Results

[1× and 2× results](v1.0.0-rc.8/mirror/results.txt) · [Desktop File menu at 1×](v1.0.0-rc.8/mirror/file.png) · [2×](v1.0.0-rc.8/mirror/file-2x.png)

Both runs created a folder in the disposable desktop account. The menu surface matches all 20 logical reference rows. The text area starts at logical x=37 and the first dark File glyph pixel landed at physical x=38 and x=76. The optional helper consumed 25,877 KiB and 25,928 KiB PSS, about 25.3 MiB each in the final fixture.

[Mirrored action](v1.0.0-rc.8/mirror/action.png) · [Result](v1.0.0-rc.8/mirror/after.png) · [Thunar switcher](v1.0.0-rc.8/mirror/switcher.png) · [Local menu during outage](v1.0.0-rc.8/mirror/local.png) · [Automatic recovery](v1.0.0-rc.8/mirror/recovered.png)

Clicking the GTK probe in the window list switched focus from Thunar. During panel exit the probe retained its keyboard-accessible local command. The panel recovered the menu on relaunch. Both runs verified explicit shutdown, appearance preference changes, managed autostart and automatic shutdown on losing the Platinum panel. Tests used short controlled panel exits and single-display Xvfb. They do not establish mixed-DPI support or long-running reliability.

The GTK fixture printed a gtk_accessible_get_widget critical diagnostic while invoking a hidden submenu action through AT-SPI. Its status label still confirmed execution. GDK also warned that the X11 child was destroyed when the panel exited. The helper survived and the menu was usable again after restart. Systems without AT-SPI exposure for the Xfce panel cannot supply the required spacer geometry.
