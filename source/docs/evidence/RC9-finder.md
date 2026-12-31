# RC9 G103–G104 · Classic Thunar layout

The optional layout uses Thunar’s own per-user preferences. New windows open with the folder name in the title, compact icons and a status bar. Thunar 4.18 keeps its application name suffix. The sidebar, image preview and location toolbar are hidden by default. Ctrl+L opens the address entry when needed. Bookmarks, clipboard actions, preferences and file operations remain in Thunar. Its menu bar is available during panel or accessibility-service downtime.

The implementation records typed Xfconf values, including absent properties, before applying the profile. Disabling the layout restores a property only while it still matches the profile. If applying fails partway, the same comparison rolls back successful changes. A receipt interrupted during activation can be recovered on the next operation. Existing open windows can reflect settings differently from newly opened windows. Close folder windows before switching the profile to avoid persisting an earlier window’s view state. Thunar can still apply folder-specific preferences.

## Verification

Arch’s isolated Xfce 4.20 fixture used Thunar 4.20.10. The 1280×800 1× and 2560×1600 2× tests confirmed the compact layout, a local File menu, actual Ctrl+L navigation to a different directory and restoration of originals while retaining a manual change. A partial write and an interrupted receipt both rolled back. The 1× checks also passed with Thunar 4.18.8 on Ubuntu 24.04, 4.20.2 on Debian 13 and 4.20.9 on Fedora 44.

[Before](v1.0.0-rc.9/finder/before.png) · [Classic](v1.0.0-rc.9/finder/classic.png) · [Classic at 2×](v1.0.0-rc.9/finder/classic-2x.png) · [Local File menu](v1.0.0-rc.9/finder/local-menu.png) · [Ctrl+L](v1.0.0-rc.9/finder/location.png) · [Restored](v1.0.0-rc.9/finder/restored.png) · [Results](v1.0.0-rc.9/finder/checks.txt)

~~~sh
tests/xfce/preview "$XFCE_ROOT" "$OUT/1x" tests/finder/profile.py 1280x800 1
tests/xfce/preview "$XFCE_ROOT" "$OUT/2x" tests/finder/profile.py 2560x1600 2
~~~

This profile covers supported window preferences. Spatial folder navigation, custom storage labels and file properties continue to use the installed file manager’s behavior.

[Thunar 4.18 settings](https://github.com/xfce-mirror/thunar/blob/thunar-4.18.8/thunar/thunar-preferences.c) · [Thunar preference definitions](https://github.com/xfce-mirror/thunar/blob/master/thunar/thunar-preferences.c) · [Window behavior and temporary location toolbar](https://github.com/xfce-mirror/thunar/blob/master/thunar/thunar-window.c)
