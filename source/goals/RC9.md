# RC9 · Thunar and application menus

[Release evidence](../docs/evidence/RC9.md)

- [x] G97 Compare existing GTK and D-Bus menu implementations.
- [x] G98 Extract and populate real Thunar menus.
- [x] G99 Run real File, Edit, View and Go commands on the active Thunar window.
- [x] G100 Test a native Xfce panel plugin at 1× and 2×.
- [x] G101 Select the supported menu source for each focused window.
- [x] G102 Verify local access during a panel outage and top-bar recovery.
- [x] G103 Add an opt-in Finder profile with reversible Thunar preferences.
- [x] G104 Verify the profile in live Thunar windows.
- [x] G105 Show the active app name and switch to the selected window.
- [x] G106 Check conventional GTK, Qt, browser and office apps.
- [x] G107 Measure default and optional memory and idle CPU. Aim for less than 10 MiB additional PSS.
- [x] G108 Verify native builds for the architectures covered by the fixtures.
- [x] G109 Verify upgrade, uninstall and recovery, including RC8 layouts.
- [x] G110 Sign, publish and verify the downloads-only prerelease.

## Release gate

Launch stock Thunar in a disposable Xfce login. Open File, Edit, View and Go from the top panel and execute a real action from each. Verify commands and availability follow selection, navigation and focus between two folder windows. Verify local commands while the panel is stopped and top-bar commands after it restarts. Record the exact build, Thunar version, distribution and scales tested. Complete these checks on the native candidate before publishing.
