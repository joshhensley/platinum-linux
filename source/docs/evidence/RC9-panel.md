# RC9 G100, G105 and G107 · Native panel

The packaged classic layout uses two modules for the Xfce panel 2.0 ABI. The platinum-menubar module expands to occupy the separator's slot. It publishes the slot's X11 window ID over the session bus. The application menu helper checks that the bus owner matches the actual panel PID, uses the slot's bounds and parents its menu window to the panel. It reconnects after the panel restarts. The RC8 separator layout still uses the accessibility approach for placement.

The platinum-switcher module shows the active application name on the right and lists open windows. It marks the active window and selects a window's workspace when necessary. The switcher runs within the existing panel process and works independently of the optional menu helper. The [1×](v1.0.0-rc.9/native-panel/switcher-1x.png) and [2×](v1.0.0-rc.9/native-panel/switcher-2x.png) captures show its window list.

[1× logs](v1.0.0-rc.9/native-panel/1x.txt) · [2× logs](v1.0.0-rc.9/native-panel/2x.txt) · [Desktop at 2×](v1.0.0-rc.9/native-panel/desktop-2x.png)

Both isolated X11 sessions exercised actual desktop commands, keyboard window switching and recovery after a panel restart. A raw GTK plug passed a simple command test. The production menu uses the existing popup on the panel window because live lazy menus did not open reliably in Gtk.Plug. GDK printed a window destruction warning when the panel exited and the helper restored menus after relaunch.

Use the libxfce4panel 2.0, GTK 3 and libwnck 3 development dependencies. For local testing, build into a copy of the disposable Xfce root before launching a preview.

~~~sh
make -C native/panel install BUILD="$build" DESTDIR="$fixture" LIBDIR=/usr/lib
tests/xfce/preview "$fixture" "$out/1x" tests/panel/native.py
tests/xfce/preview "$fixture" "$out/2x" tests/panel/native.py 2560x1600 2
tests/xfce/preview "$fixture" "$out/memory" tests/panel/measure_native.py
~~~

The two runtime libraries are installed under the target Xfce panel library directory. The tests use Arch x86-64, Xfce 4.20 and Xvfb. Mixed-density monitors and physical hardware remain separate from this check.

## Idle cost

The [paired test](v1.0.0-rc.9/native-panel/memory.txt) was run within one native panel session at 1× with accessibility services already running. Each state settled for three seconds and collected eleven samples over ten seconds. The totals include the isolated desktop and its services, excluding Xvfb and the test driver.

| State | Median PSS | CPU over sampling window |
| --- | ---: | ---: |
| Optional menus disabled | 121.230 MiB | 0.000% of one core |
| Optional menus enabled | 147.576 MiB | 0.000% of one core |
| Increase | 26.346 MiB | 0.000% of one core |

The [disabled](v1.0.0-rc.9/native-panel/off.json) and [enabled](v1.0.0-rc.9/native-panel/on.json) samples include the SVG and accessibility services already active for the comparison. The Python helper alone had 28,022 KiB median PSS. Panel-process snapshots for the native modules and the stock plugins were within 215 KiB. These results measure the cost of the optional menus in one environment. The proposed 10 MiB target remains open. The helper remains opt-in.
