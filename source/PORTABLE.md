![Platinum for Xfce by not joshing.](docs/art/platinum.svg)

# Platinum for Xfce · Portable edition

Install Platinum for your own account, then activate it while logged out of Xfce. Keep this folder for updates and recovery.

[Release notes · 1.0.0-rc.14](RELEASE_NOTES.md) · [Verify a download](VERIFY.md) · [Credits and notices](NOTICES.md)

## Before using the portable edition

- Use **Xfce on X11** with Python 3.11 or later. Setup uses GTK 3, PyGObject and the librsvg image loader. Appearance also uses Python Cairo.
- Extract `Platinum-1.0.0-rc.14.tar.gz`. For verification, download `Platinum-1.0.0-rc.14.tar.gz.sha256` alongside it.
- Use one edition per account. If you installed a distribution package, open **Platinum** in Xfce Settings Manager to manage it. If you already have a portable installation, see **Upgrade** below.
- The default selection replaces your panels while active. To keep your panels, clear **Top menu bar and window list**. This also clears the Control Strip.

## Portable installation

1. Open **Platinum Setup** in the extracted folder. If your file manager opens a text editor, open a terminal in that folder and run `python3 setup.py`.
2. Choose components on **Install**. Open **Checks** to see any missing requirements. Return to **Install** and choose **Preview** to check for conflicts.
3. Choose **Install** and confirm. Setup copies the files and takes you to **Desktop** for activation.
4. Choose a highlight, wallpaper and scale. Leave **Display** empty for the primary monitor. For tiled patterns, enter the display name shown in the field.
5. If Xfce is running, click **Show command** and save the complete command somewhere you can read after signing out. Follow the activation steps below. In a separate graphical session with Xfce stopped, click **Activate**.

![Portable Setup showing the available components](docs/evidence/v1.0.0-rc.14/setup-install.png)

## Activate after logging out of Xfce

Save your work and log out of Xfce. Press **Ctrl+Alt+F3** to open a text console and sign in as the same user. Run the command from Setup. If the settings service is still closing, wait a moment and retry.

For the default desktop, you can also run this from the extracted folder.

```sh
python3 install.py activate
```

Sign back in to Xfce. With the default components, you’ll see **Mac OS Background**, striped title bars, a top menu bar and the Control Strip. If the previous picture persists, reapply the wallpaper in Platinum Appearance.

## Restore and remove

Open **Platinum Setup → Recovery → Restore** to bring back your saved desktop and panels. While Xfce is running, Setup shows the command to use after logout. **Uninstall** removes the installed files. Skip Restore if you never activated Platinum.

![Recovery controls with an active desktop](docs/evidence/v1.0.0-rc.14/setup-recovery.png)

From the extracted folder in a text console, use these commands while logged out of Xfce.

```sh
python3 install.py restore
python3 install.py uninstall
```

Restore saves later changes separately under `edits-*` in the state directory. Uninstall keeps edited files and saved appearance profiles. Switch back any styles you selected manually before removing them. If you enabled startup artwork, follow its [separate rollback instructions](extras/startup/README.md) before deleting this folder.

## Upgrade

Extract the new archive in a separate folder. **Recovery → Status** checks your existing installation. Restore the active desktop first, then choose **Upgrade** to review changes. Your component selection and saved profiles carry over.

To upgrade from the console, sign out of Xfce and run these commands from the **new** folder. Skip the second line if the profile is inactive.

```sh
python3 install.py status
python3 install.py restore
python3 install.py upgrade --preview
```

Review the preview. Run `python3 install.py upgrade`, then activate again with your preferred settings. Include the matching session pack if you use one. For an unsupported older installation, use its original installer to restore and uninstall first. Resolve file conflicts before retrying.

## Classic desktop tour

- **Top left** opens the computer menu with Control Panels, About This Computer, Application Switcher and End Session.
- **Top right** lets you select an open or minimized window. Double-click a striped title bar to roll up a window.
- **Bottom left** holds the Control Strip. Click its far-left arrow to fold or reopen it. Volume and network shortcuts use installed tools such as pavucontrol and nm-connection-editor.
- **Thunar** opens folders in place. Press **Ctrl+L** to edit the path and **Alt+Left** to go back.

## Platinum Appearance

After activation, open **Platinum Appearance** from the computer menu or Xfce Application Finder. Preview your choices and click **Apply**. **Close** discards pending changes.

- Choose a highlight and a pattern, or use **Wallpapers** for a desktop picture. **Choose Picture** accepts a local PNG or JPEG. Keep that file in place.
- Under **Fonts**, choose a preset or keep your current fonts. **Classic** sharpens Charcoal at 12 pixels. **Smooth** follows system rendering. Sign out and back in to refresh all apps.
- Under **Menu**, choose a menu symbol or enable **Show application menus in the top bar** for compatible apps. This uses the classic layout, GTK accessibility bridge, AT-SPI 2 and libwnck 3 introspection. Thunar’s top-bar extension ships in the native packages.
- Use **Save As…** to keep a profile and **Import** or **Export** to exchange profiles as JSON. **Defaults** previews the original appearance.

## Optional settings and troubleshooting

<details>
<summary>Install from the command line or choose fewer components</summary>

Run from the extracted folder as your regular user. These commands check the default requirements, preview destinations and install the default components.

```sh
python3 setup.py --check
python3 install.py preview
python3 install.py install
```

For a smaller installation, use the same component list for both commands.

```sh
python3 install.py preview --components theme icons
python3 install.py install --components theme icons
```

| Component | What it adds |
| --- | --- |
| `theme` | GTK 3 controls, Xfwm borders, desktop tools and six [bundled fonts](fonts/README.md) |
| `icons` | Application and file icons in four densities |
| `desktop` | Thunar preferences, three wallpapers and six patterns |
| `panel` | Top menu and window list. Requires `theme`. |
| `strip` | Folding Control Strip. Requires `panel`. |
| `cursors` | Optional classic pointers |
| `gtk4` | Optional GTK 4 style for individual apps |
| `qt` | Optional Qt 5 and 6 Widgets launcher |

The first five components are selected by default. To change an installed set, restore and uninstall first. The full selection uses Xfwm, Xfdesktop, Thunar, Xfce Panel, Application Finder and Settings Manager. Run Checks for the selected components.

</details>

<details>
<summary>Choose a display, scale, highlight or wallpaper</summary>

Check `xrandr --query` while logged in for your output names. For automatic setup, leave out `--monitor`. A one-time helper sets the picture on the primary display’s first workspace at login.

Use one activation command while logged out. Substitute your own display names.

```sh
python3 install.py activate --scale 2 --monitor eDP-1 --monitor HDMI-1
python3 install.py activate --accent Lagoon --monitor eDP-1 --pattern Graph
python3 install.py activate --wallpaper "Quantum Foam"
```

- `--scale 2` selects double-size frames and GTK scaling with the theme. It also doubles selected cursors.
- `--accent` accepts Classic, Lagoon, Fern, Ochre, Berry and Plum.
- Choose one of `--keep-wallpaper`, `--wallpaper` or `--pattern`. Pictures include Mac OS Background, Quantum Foam and Cheetah Puma. Patterns include Weave, Graph, Tartan, Dunes, Confetti and Slate. Patterns require `--monitor`.

</details>

<details>
<summary>Welcome screen, sounds and startup artwork</summary>

For a welcome after login, download the session archive and checksum alongside the main archive. Run from the folder containing both downloads.

```sh
sha256sum -c Platinum-Session-1.0.0-rc.14.tar.gz.sha256
tar -xzf Platinum-Session-1.0.0-rc.14.tar.gz
```

On **Desktop**, select **Welcome after login** and choose the extracted session folder. For console activation with the theme installed, use this command from the extracted Platinum folder.

```sh
python3 install.py activate --session ../Platinum-Session-1.0.0-rc.14
```

Add `--sounds` for two short effects at welcome and when opening the session chooser. Playback requires `pw-play`, `paplay` or `aplay`. Press Escape to dismiss the welcome early. To turn these off, restore and activate again without the session options.

The optional [LightDM and Plymouth artwork](extras/startup/README.md) requires separate system settings.

</details>

<details>
<summary>GTK 4 and Qt Widgets</summary>

These styles work per application. If you selected only these components, skip desktop activation. Launch a fresh process using one of the following examples and substitute your application’s command.

```sh
GTK_THEME=Platinum4 gtk4-demo
launcher="${XDG_DATA_HOME:-$HOME/.local/share}/platinum/qt/launch.py"
python3 "$launcher" assistant
python3 "$launcher" --kvantum assistant
```

Qt uses Fusion by default. The last command requests an installed Kvantum engine. Custom widgets, Qt Quick, sandboxed apps and portal dialogs may look different. Quit the application fully and reopen it normally to return to its usual style.

</details>

<details>
<summary>Missing files, interrupted changes or an unexpected desktop</summary>

Open **Recovery** in Setup. **Status** checks installed files. While signed out of Xfce, use **Recover** (`python3 install.py recover`) to undo an interrupted operation. Use **Repair** (`python3 install.py repair`) from the matching release to replace missing files. Both preserve later edits.

Use the same user and XDG paths throughout. The defaults are `~/.local/share` for files, `~/.config/xfce4` for settings and `~/.local/state/platinum-theme` for the receipt, private backup and saved edits. Keep that backup until you finish restoring your settings.

</details>
