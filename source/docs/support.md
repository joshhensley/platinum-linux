# Platinum 1.0 compatibility freeze

The following is the proposed 1.x contract. See the [0.9.0 baseline](evidence/G76.md) and [RC13 qualification](evidence/RC13.md) and [RC14 qualification](evidence/RC14.md). Physical hardware and candidate acceptance are still open.

| Status | Configuration | Coverage |
|---|---|---|
| Tested in Xvfb | Arch Linux, Xfce 4.20, Xfwm, GTK 3, X11 | Single display, 800 × 600 and 1280 × 800 at 1×, 1920 × 1200 at 2× |
| Tested in Xvfb | Debian 13 and Fedora 44 with Xfce 4.20, Ubuntu 24.04 with Xfce 4.18 | [Setup, upgrade, login and restore](evidence/G74.md) on one virtual output |
| Pending | Physical X11 desktops and docking | Require [hardware review](../goals/G81.md) before advertising support |
| Optional | GTK 4, Qt 5/6, cursors and session media | Application-specific appearance, no guarantee for custom widgets |
| Unsupported | Wayland, mixed or fractional scaling, other desktop environments, forced libadwaita styling | Outside the 1.0 test and restoration contract |

Use Python 3.11 or later with the [documented dependencies](../PORTABLE.md#before-using-the-portable-edition). Activation is per user and works offline. A package manager may need network access to install dependencies. Release qualification records idle memory, CPU and process counts. Review changes against the same fixture and check for resident helpers in the default profile. Only fixes, qualification and release work enter the candidate series.

## Native package operations

Install the **platinum** package once per machine. Each Xfce user can open **Platinum** to apply the appearance and optionally select **Include classic menu and Control Strip**. Existing users can choose **Classic Desktop…**. Close Panel Preferences first. The classic layout requires a running Xfce panel with a saved layout. Linked panel folders are unsupported.

**Restore My Panels** restores the panel layout and launchers while retaining the appearance. **Restore Previous Settings** restores both. Do this for every active account before removing the system package. If the package has already been removed, reinstall it and open Platinum from Application Finder. After an interrupted switch, use the recovery dialog. Preserve the account’s native.json and native-panels.json in its platinum-theme state directory and the hidden .platinum-panel-* backups beside its Xfce panel folder.

Use one edition per account. If the RC3 package was installed without running the old setup tool, the new package can be installed directly. If a portable profile was applied, restore it and uninstall the portable files first. The [three-session test](evidence/v1.0.0-rc.5/relogin.txt) covers panel persistence and restoration on virtual X11 desktops.

## Portable installer operations

- Keep the v0.9.0 installer commands, option names and defaults usable through 1.x. Human-readable messages may change. Use `preview`, `status` and `upgrade --preview` for inspection. `install --components` selects theme, icons, desktop, panel and strip by default. Optional names are cursors, gtk4 and qt. Existing component dependencies apply.
- Run `activate` separately outside Xfce. The default is 1×, Classic and Mac OS Background. Preserve scale, accent, mutually exclusive wallpaper/pattern/keep-wallpaper options, repeatable monitor names, session directory and opt-in sounds. Restore offline before changing the active installation.
- Keep the same account and XDG roots. Data is relative to XDG_DATA_HOME (~/.local/share), Xfce settings to XDG_CONFIG_HOME/xfce4 (~/.config/xfce4), and private state to XDG_STATE_HOME/platinum-theme (~/.local/state/platinum-theme). The release inventory lists asset paths.
- Preserve installed.json receipts with version, data, config, parts, dirs and files (relative paths mapped to SHA-256). Support verified prior 1.x receipts through migration. Test 0.9.0 explicitly before 1.0. The [historical matrix](evidence/v0.9.0/upgrade.txt) covers upgrades into 0.9.0 only. Unsupported receipts require restoration and removal with the matching older installer.
- `upgrade` preserves component choices and saved profiles, stops on conflicts and leaves activation to the user. `repair` restores missing managed files, preserving edits. Use `recover` for interrupted transactions recorded in transaction.json. Use `restore` for settings captured in profile.json, then `uninstall` for managed files. Keep backups of personal changes and undo manual style selections yourself. No automatic downgrade or reconstruction of deleted backups.
- Transfer saved appearance choices through UTF-8 JSON up to 4096 bytes with exactly format (`Platinum-1`), name (1–30 printable characters subject to reserved-name and path checks) and choice (accent, bundled background or null, optional font preset). Preserve two-item imports and Platinum, Chicago, Smooth and Large Text presets. Machine-specific backups and receipts stay local.

## Known issues and disposition

| Reproduce | Impact | Decision |
|---|---|---|
| Display accented labels in Geneva 10px | Fallback glyphs can change spacing | Accept fallback, offer Smooth. Clipped controls block acceptance |
| Activate with an explicit output, then dock under a different output name | Wallpaper may target the old connector | Reconfigure or use automatic selection. Qualify docking in G81 |
| Start Debian with automatic wallpaper on first login | Earlier build showed a black desktop | Bounded reapplication passed [virtual retests](evidence/G74.md). Block on recurrence on supported hardware |
| Omit GDK 3 bindings during automatic setup | Display discovery unavailable | Required dependency for automatic selection. Check prerequisite reporting in candidate tests |
