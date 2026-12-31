# RC9 G97–G99 · Thunar menu commands

Thunar builds File, Edit, View, Go, Bookmarks and Help inside GTK when users open those menus. The GtkMenu signal runs the corresponding Thunar menu builder, which uses the window's current folder, tab and selection. RC8 queried accessible children before this callback ran. [Thunar window implementation](https://github.com/xfce-mirror/thunar/blob/master/thunar/thunar-window.c)

The AppMenu GTK module offers general GTK menu export and involves loading a module from the session's GTK settings. RC9 uses the existing Thunarx extension mechanism for Thunar. This scopes the feature to the file manager and preserves its native menu visibility, shortcuts and ownership. AT-SPI still supplies menus for other compatible apps. [AppMenu module documentation](https://github.com/rilian-la-te/vala-panel-appmenu/tree/master/subprojects/appmenu-gtk-module) · [Thunarx module loading](https://github.com/xfce-mirror/thunar/blob/master/thunarx/thunarx-provider-factory.c)

The extension publishes an interface only while Platinum's optional menu helper owns its session bus name. The helper checks that the provider belongs to the focused window's process. Thunar checks the sender and window manager's active XID. A panel click runs the native GTK menu builder and returns the current labels, submenus, enabled and checked states. Activation calls the corresponding live GTK action. Changes in the focused window or expired widget references reject old commands.

The tested extension directory is /usr/lib/thunarx-3 on Arch, the GNU multiarch directory on Debian and Ubuntu, and /usr/lib64/thunarx-3 on Fedora x86-64. The module loads when normal Thunar starts, including when started by Xfce. An active process from before package installation needs a normal restart or fresh login to load the new provider.

## Checks

Tests run inside the project's disposable Xfce X11 fixture. The module builds against GTK 3, GIO and GModule. Install it into the disposable root before starting the preview. The installed desktop test also supports PLATINUM_NATIVE_TEST=1 in the package fixture.

~~~sh
cc -O2 -fPIC -shared -Wall -Wextra -Werror -Wl,-z,defs \
  native/thunar/menu.c -o "$scratch/libplatinum-thunar.so" \
  $(pkg-config --cflags --libs gtk+-3.0 gio-2.0 gmodule-2.0)
install -m 755 "$scratch/libplatinum-thunar.so" "$fixture/usr/lib/thunarx-3/"
tests/xfce/preview "$fixture" "$scratch/provider" tests/appmenu/thunar.py
tests/xfce/preview "$fixture" "$scratch/panel" tests/appmenu/thunar-panel.py
tests/xfce/preview "$fixture" "$scratch/double" tests/appmenu/thunar-panel.py 2560x1600 2
~~~

The provider test checks opt-in bus ownership and rejects unrelated callers, wrong windows and expired commands. The panel test reads the focused window after Go → Open Parent, verifies View → Show Hidden Files in Xfconf, checks the native clipboard after Edit → Select all Files and Copy, opens another Thunar window with File → New Window and returns to the first window with Window. It stops the panel, opens Go locally with Alt+G and executes the mirrored Open Parent after restart.

The direct [provider test](v1.0.0-rc.9/thunar/policy.txt) and live [1×](v1.0.0-rc.9/thunar/panel.txt) and [2×](v1.0.0-rc.9/thunar/double.txt) panel sequences passed on the Arch x86-64 Xfce fixture with the existing Platinum separator layout. [File at 1×](v1.0.0-rc.9/thunar/file-1x.png) · [Go at 2×](v1.0.0-rc.9/thunar/go-2x.png)

The isolated session logged missing thumbnail services. GDK emitted its existing child-window destruction diagnostic during a deliberate panel shutdown. Local commands remained usable during the outage and the panel resumed dispatch after restart.

The [native panel 1×](v1.0.0-rc.9/thunar/native.txt) and [2×](v1.0.0-rc.9/thunar/native2.txt) fixtures also passed the six command, focus and restart checks. In these sessions the panel uses its compiled plugin to reserve the menu area. [Native panel Go menu at 2×](v1.0.0-rc.9/thunar/go-native-2x.png)
