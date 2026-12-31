# RC10 · Continuous native menu bar

The RC9 gap reproduced while Thunar’s Go menu was open at both 1× and 2×. The 2× capture shows the desktop wallpaper from physical x=728 to x=2345 between the menus and clock. At x=900 the wallpaper covers the first 38 rows of the 40px panel. The black lower edge remains intact.

[Before at 2×](v1.0.0-rc.10/panel/go-before-2x.png) · [After at 2×](v1.0.0-rc.10/panel/go-after-2x.png)

The RC9 native slot created an X window through GtkSocket. The helper placed application menus in a separate popup parented to the panel. The unused socket window masked the panel background across the rest of the slot. RC10 uses a windowless expanding GtkBox and reports the logical bounds relative to the panel. The helper checks the bus owner’s PID and the returned panel window ID before using those bounds. The popup and Thunar command routing are unchanged. Bounds changes and panel restarts refresh placement.

The native suite inspected the panel with no menu helper, after panel restart, while the helper was running and while Thunar’s Go menu was open. It checked a full central band for the one-pixel white highlight, gray surface, dark bevel and black lower edge at both scales. Thunar’s File, Edit, View and Go commands, local commands during panel exit and global commands after restart passed. Keyboard switching between two windows also passed.

[1× results](v1.0.0-rc.10/panel/1x.txt) · [2× results](v1.0.0-rc.10/panel/2x.txt)

Reproduce with an isolated Arch x86-64 Xfce 4.20 fixture that contains the RC10 native panel modules and Thunar extension. Use tests/xfce/preview with tests/panel/native.py and tests/appmenu/thunar-panel.py. For the latter, create a use-native-panel marker in the output directory. Run at 1280×800 and 2560×1600 with integer scale 1 and 2 respectively.

After an upgrade, restart the Xfce session to load the new panel module. An RC9 panel process still running uses the old slot interface. The new helper waits without affecting Thunar’s local commands. Fixtures use X11 without compositing and a single display.
