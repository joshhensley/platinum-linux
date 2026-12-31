# RC8 · G94 · Application menus

[Focused windows and visible panel headings](v1.0.0-rc.8/compat/compat.txt) · [Test](../../tests/appmenu/compat.py) · [Earlier registrar experiment](G12.md)

On Arch Linux x86-64, Xfce 4.20 and Xvfb at 1280×800, the optional mirror left the original menus in place. App-named headings in this test open the Platinum window switcher. They do not imply the application exported its commands.

| Application | Observed in this session |
|---|---|
| Xournal++ 1.3.8 | The [panel](v1.0.0-rc.8/compat/xournal-panel.png) displayed File, Edit, View, Navigation, Journal, Tools, Plugin and Help. Using Down twice and Return in File opened the actual [file chooser](v1.0.0-rc.8/compat/xournal-open.png). After Escape, Alt+F opened the [local menu](v1.0.0-rc.8/compat/xournal-local.png). |
| Xfce Terminal 1.2.0 | Only [Tabs](v1.0.0-rc.8/compat/terminal-panel.png) appeared alongside Window. Its panel dropdown showed no useful commands in the single-tab test. Alt+F retained [File](v1.0.0-rc.8/compat/terminal-local.png). |
| GTK 3.24.52 header bar | Local Options → Test action [executed](v1.0.0-rc.8/compat/header-action.png). |
| Qt Widgets 6.12.1 | [Switcher only](v1.0.0-rc.8/compat/qt-panel.png), including when requesting Qt accessibility. After the panel exited, Alt+P still opened [Project](v1.0.0-rc.8/compat/qt-local.png). Down and Return [invoked the action](v1.0.0-rc.8/compat/qt-action.png) before panel restart. |
| Chromium 159.0.8154.112 | Switcher only. Alt+F opened the [local browser menu](v1.0.0-rc.8/compat/chromium-local.png). |
| Firefox 162.0.2 | Switcher only at [first run](v1.0.0-rc.8/compat/firefox.png). Terms were left untouched. Commands after onboarding remain unverified. |
| LibreOffice Writer 26.8.3 | Eleven [mirrored headings](v1.0.0-rc.8/compat/writer.png) plus Switch in this run. Earlier development runs showed only the switcher. Mirrored commands remain unverified. Alt+F opened [File](v1.0.0-rc.8/compat/writer-local.png). |

The probe ran without network access using disposable profiles. It checks window focus, accessible mirror headings, the Xournal++ dialog title and clean mirror shutdown. Other action results were checked visually. GTK logged an accessible-widget assertion in Xournal++ during the dialog test and GDK reported a destroyed child window when the panel quit. Commands stayed accessible and the same mirror recovered after restarting the panel.

## Reproduce

Use the Xfce preview root, the test applications listed above, a C++20 compiler and Qt 6 Widgets development files. The output directory holds the test executable and screenshots. Keep these tests separate from idle measurements.

~~~sh
out=$(mktemp -d)
c++ -std=c++20 -fPIC tests/appmenu/qt.cpp -o "$out/qt-probe" $(pkg-config --cflags --libs Qt6Widgets)
tests/xfce/preview "$XFCE_ROOT" "$out" tests/appmenu/compat.py
cat "$out/compat.txt"
~~~

These single-display tests do not establish support for all commands, profiles, sandboxed applications, GTK 4 or other versions.
