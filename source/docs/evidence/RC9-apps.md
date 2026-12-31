# RC9 G106 · Application menu compatibility

The [RC8 application probe](../../tests/appmenu/compat.py) ran against the RC9 mirror on Arch Linux x86-64 with Xfce 4.20 and GTK 3.24.52. This isolated Xvfb login used a single 1280×800 display at 1× and the portable panel layout. It exercised the RC9 menu backend with the standard Xfce separator. The native panel and Thunar checks are recorded separately. Each app ran with a disposable profile and networking disabled.

| Application | RC9 observation | RC8 comparison |
|---|---|---|
| Xournal++ 1.3.8 | [Mirrored menus](v1.0.0-rc.9/compat/xournal-panel.png) included File, Edit and View. File → Open launched the real [file chooser](v1.0.0-rc.9/compat/xournal-open.png). Alt+F opened File locally. | Working in both runs. |
| Xfce Terminal 1.2.0 | [Tabs and Window](v1.0.0-rc.9/compat/terminal-panel.png) appeared on the panel. Its active document had one tab. The [local File menu](v1.0.0-rc.9/compat/terminal-local.png) was accessible with Alt+F. | Partial mirror in both runs. |
| GTK header bar fixture | The panel offered the app switcher. Activating Options → Test action locally updated the [fixture label](v1.0.0-rc.9/compat/header-action.png). | Local command worked in both runs. |
| Qt Widgets 6.12.1 | [App switcher](v1.0.0-rc.9/compat/qt-panel.png) with default settings and accessibility requested. With Xfce Panel stopped, Alt+P opened [Project](v1.0.0-rc.9/compat/qt-local.png) and the keyboard [invoked its action](v1.0.0-rc.9/compat/qt-action.png). | Same fallback and local access across panel failure. |
| Chromium 159.0.8154.112 | App switcher and the [local menu](v1.0.0-rc.9/compat/chromium-local.png) through Alt+F. | Same fallback. |
| Firefox 162.0.2 | App switcher during [first run](v1.0.0-rc.9/compat/firefox.png). The terms screen stayed open. | Compatibility after onboarding remains unverified in both runs. |
| LibreOffice Writer 26.8.3 | App switcher and [local File menu](v1.0.0-rc.9/compat/writer-local.png) via Alt+F. | Mirrored headings were intermittent in RC8. Treat Writer mirroring as unverified. |

The [capture log](v1.0.0-rc.9/compat/compat.txt) confirms Xournal++ action execution, follow-focus after panel restart and clean shutdown. The header bar and Qt fixture actions were verified from captured status labels. As in RC8, GTK reported an accessibility assertion during the Xournal++ action and GDK recorded destruction of the panel’s X11 child during panel exit. The real command completed and the same helper recovered after panel restart.

## Reproduce

~~~sh
out=$(mktemp -d)
c++ -std=c++20 -fPIC tests/appmenu/qt.cpp -o "$out/qt-probe" $(pkg-config --cflags --libs Qt6Widgets)
tests/xfce/preview "$XFCE_ROOT" "$out" tests/appmenu/compat.py
cat "$out/compat.txt"
~~~
