Name: platinum
Version: @VERSION@
Release: @REV@
Summary: Mac OS 9 desktop theme for Xfce on X11
License: LicenseRef-Platinum
URL: https://github.com/joshhensley/platinum-linux
AutoReqProv: no
Requires: python3 >= 3.11, python3-gobject, python3-cairo, gtk3, librsvg2, libwnck3, libxfce4util, thunar, at-spi2-core, /bin/sh, coreutils, xfconf, xfce4-panel, libXext
%global __os_install_post %{nil}
%description
Open Platinum in Settings Manager and choose Apply Platinum.
Keep your panels or add the classic menu bar and folding Control Strip.
Reopen Platinum to customize the theme or restore your previous settings.

%install
mkdir -p "%{buildroot}"
cp -a "%{_topdir}/tree/usr" "%{buildroot}/"
%files
/usr/bin/platinum
/usr/share/platinum
/usr/share/themes/Platinum*
/usr/share/icons/Platinum*
/usr/share/icons/hicolor/scalable/apps/platinum.svg
/usr/share/backgrounds/Platinum
/usr/share/backgrounds/xfce/Platinum*
/usr/share/fonts/Platinum
/usr/share/doc/platinum
/usr/share/licenses/platinum
/usr/share/applications/com.notjoshing.Platinum.desktop
/usr/share/metainfo/com.notjoshing.Platinum.metainfo.xml
%{_libdir}/thunarx-3/libplatinum-thunar.so
%{_libdir}/xfce4/panel/plugins/libplatinum-*.so
/usr/share/xfce4/panel/plugins/platinum-*.desktop
