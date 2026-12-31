#!/usr/bin/env python3
"""Platinum graphical setup and display-independent compatibility report."""
import argparse
import importlib.util
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import install as core

BASE = core.BASE
VERSION = (BASE/'VERSION').read_text().strip()
LABELS = {
    'theme': 'Platinum windows, controls and desktop tools',
    'icons': 'Classic application and file icons',
    'desktop': 'Thunar and desktop preferences',
    'panel': 'Top menu bar and window list',
    'strip': 'Folding Control Strip',
    'cursors': 'Classic pointers and animated watch',
    'gtk4': 'Experimental GTK 4 style for individual apps',
    'qt': 'Qt 5 and 6 Widgets style for individual apps',
}


def checks(parts):
    """Return status, subject and actionable details without opening a display."""
    yield ('OK' if sys.version_info >= (3,11) else 'Missing', 'Python 3.11+', sys.version.split()[0])
    groups = {'Xfce': ['xfce4-session','xfconf-query','xfsettingsd']}
    if 'theme' in parts:
        groups['Window manager']=['xfwm4']
    if 'desktop' in parts:
        groups['Desktop']=['xfdesktop','thunar']
    if 'panel' in parts:
        groups['Panel']=['xfce4-panel','xfce4-appfinder','xfce4-settings-manager']
    for label, programs in groups.items():
        missing=[name for name in programs if not shutil.which(name)]
        yield ('Missing' if missing else 'OK',label,', '.join(missing or programs))
    try:
        import gi
        gi.require_version('Gtk','3.0')
        from gi.repository import Gtk as gtk
        yield 'OK','GTK 3 and PyGObject',f'{gtk.get_major_version()}.{gtk.get_minor_version()}.{gtk.get_micro_version()}'
        from gi.repository import GdkPixbuf
        svg=any(f.get_name()=='svg' for f in GdkPixbuf.Pixbuf.get_formats())
        yield ('OK' if svg else 'Missing','SVG loading','Available' if svg else 'Install the librsvg GdkPixbuf loader')
    except (ImportError,ValueError):
        yield 'Missing','Setup window','Install PyGObject and GTK 3 introspection'
    if 'theme' in parts:
        for namespace,version,feature in [('Wnck','3.0','Application Switcher')]:
            try:
                import gi
                gi.require_version(namespace,version)
                yield 'OK',feature,namespace+' '+version
            except (ImportError,ValueError):
                yield 'Optional',feature,'Install libwnck 3 introspection'
        cairo=importlib.util.find_spec('cairo')
        yield ('OK' if cairo else 'Optional','Appearance','PyCairo' if cairo else 'Install Python Cairo bindings')
        for family,filename in [('Geneva 10px','Geneva10px/geneva-10px.ttf'),
                                ('Charcoal','Charcoal/Charcoal.ttf'),
                                ('Chicago','Chicago/Chicago v0.5.5.ttf'),
                                ('Monaco','Monaco/MONACO.TTF'),
                                ('Barlow','Barlow/Barlow-Medium.ttf'),
                                ('Fira Sans','FiraSans/FiraSans-Bold.ttf')]:
            present=(core.PAYLOAD/'fonts/Platinum'/filename).is_file()
            yield ('OK' if present else 'Missing',family,'Bundled font')
    if 'gtk4' in parts:
        try:
            from gi.repository import GIRepository
            available='4.0' in GIRepository.Repository.get_default().enumerate_versions('Gtk')
        except (ImportError,ValueError,AttributeError):
            available=False
        yield ('OK' if available else 'Optional','GTK 4','Introspection available' if available else 'GTK 4 availability unconfirmed')
    session=os.getenv('XDG_SESSION_TYPE','unknown')
    yield ('OK' if session=='x11' and os.getenv('DISPLAY') else 'Notice','Session',session+' • target Xfce on X11')
    try:
        core.offline()
        yield 'OK','Profile changes','No active Xfce session detected'
    except ValueError as error:
        yield 'Notice','Profile changes',str(error)
    for path in (core.DATA,core.CONFIG,core.STATE):
        parent=next((p for p in (path,*path.parents) if p.exists()),None)
        ok=parent and parent.is_dir() and os.access(parent,os.W_OK|os.X_OK)
        yield ('OK' if ok else 'Missing','Writable location',str(path))


def confirm(parent, action, title, detail):
    dialog=Gtk.MessageDialog(transient_for=parent,modal=True,message_type=Gtk.MessageType.QUESTION,text=title)
    dialog.format_secondary_text(detail)
    dialog.add_button('Cancel',Gtk.ResponseType.CANCEL)
    dialog.add_button(action,Gtk.ResponseType.OK)
    dialog.set_default_response(Gtk.ResponseType.CANCEL)
    dialog.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
    response=dialog.run()
    dialog.destroy()
    return response==Gtk.ResponseType.OK


def launch():
    global Gtk
    import gi
    gi.require_version('Gtk','3.0')
    from gi.repository import Gtk, Gdk
    if not Gtk.init_check()[0]:
        raise ValueError('Open Setup on a graphical display or use install.py.')
    css=Gtk.CssProvider()
    css.load_from_path(str(core.PAYLOAD/'themes/Platinum/gtk-3.0/gtk.css'))
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    return Setup()


def setup_icon():
    """Let GTK render the mark at the display scale, keeping its 48px layout."""
    from gi.repository import GdkPixbuf, Gio
    svg=any(fmt.get_name()=='svg' for fmt in GdkPixbuf.Pixbuf.get_formats())

    def load(image, *_):
        asset=core.PAYLOAD/'platinum/mark.svg'
        if not svg:
            scale=min(image.get_scale_factor(),4)
            folder='48x48'+(f'@{scale}' if scale>1 else '')
            asset=core.PAYLOAD/'icons/Platinum'/folder/'computer.png'
        icon=Gio.FileIcon.new(Gio.File.new_for_path(str(asset)))
        image.set_from_gicon(icon,Gtk.IconSize.DIALOG)

    image=Gtk.Image()
    image.set_pixel_size(48)
    if not svg:
        image.connect('notify::scale-factor',load)
    load(image)
    return image


class Setup:
    def __init__(self):
        self.win=Gtk.Window(title='Platinum Setup')
        self.win.set_position(Gtk.WindowPosition.CENTER)
        self.win.set_border_width(12)
        self.win.set_default_size(548,442)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=9)
        self.win.add(box)
        head=Gtk.Box(spacing=12)
        box.add(head)
        head.add(setup_icon())
        title=Gtk.Label(xalign=0)
        title.set_markup('<span size="xx-large" weight="bold">Platinum</span>  '+VERSION+'\nPortable setup for Xfce')
        head.add(title)
        self.state=Gtk.Label()
        head.pack_end(self.state,False,False,0)
        self.pages=Gtk.Notebook()
        box.pack_start(self.pages,True,True,0)
        self.buttons={}
        self.options={}
        page=self.page('Install')
        for name,text in LABELS.items():
            button=Gtk.CheckButton.new_with_label(text)
            button.set_active(name in core.DEFAULTS)
            button.connect('toggled',self.select,name)
            self.options[name]=button
            page.add(button)
        self.actions(page,'Preview','Install')
        page=self.page('Desktop')
        grid=Gtk.Grid(column_spacing=12,row_spacing=6)
        page.add(grid)
        self.accent=self.choice(grid,0,'Highlight',core.ACCENTS)
        self.pattern=self.choice(grid,1,'Wallpaper',(*core.PICTURES,'Keep current',*core.TILES))
        self.monitor=Gtk.Entry(placeholder_text='Primary at login, or eDP-1')
        screen=self.win.get_screen()
        output=screen.get_monitor_plug_name(max(0,screen.get_primary_monitor()))
        if output and os.environ.get("XDG_SESSION_TYPE")=="x11":
            self.monitor.set_placeholder_text('Automatic · '+output)
        grid.attach(Gtk.Label(label='Display',xalign=0),0,2,1,1)
        self.monitor.get_accessible().set_name('Display')
        grid.attach(self.monitor,1,2,1,1)
        self.scale=self.choice(grid,3,'Scale',('1×','2×'))
        self.media=Gtk.FileChooserButton.new('Optional extracted session folder',Gtk.FileChooserAction.SELECT_FOLDER)
        grid.attach(Gtk.Label(label='Session pack',xalign=0),0,5,1,1)
        self.media.get_accessible().set_name('Session pack')
        grid.attach(self.media,1,5,1,1)
        self.welcome=Gtk.CheckButton.new_with_label('Welcome after login')
        self.sounds=Gtk.CheckButton.new_with_label('Sound effects')
        grid.attach(self.welcome,0,4,1,1)
        grid.attach(self.sounds,1,4,1,1)
        self.welcome.connect('toggled',self.desktop_changed)
        self.sounds.connect('toggled',self.desktop_changed)
        self.media.connect('file-set',self.desktop_changed)
        for control in (self.accent,self.pattern,self.monitor,self.scale):
            control.connect('changed',self.desktop_changed)
        self.actions(page,'Show command','Activate')
        page=self.page('Recovery')
        page.add(self.message('Restore brings back your saved desktop and panels. After that, Uninstall removes Platinum and keeps your edits and saved profiles.'))
        page.add(self.message('Use Status to check the installation. Repair replaces missing files. Recover undoes an interrupted change.'))
        self.actions(page,'Status','Upgrade','Repair','Recover')
        self.actions(page,'Restore','Uninstall')
        page=self.page('Checks')
        self.report=self.output(page,140,'Dependency checks')
        self.actions(page,'Check again')
        self.status=self.output(box,70,'Setup status')
        self.win.show_all()
        self.refresh()
        self.pages.connect('switch-page',self.switched)

    def message(self,text):
        label=Gtk.Label(label=text,xalign=0)
        label.set_line_wrap(True)
        label.set_max_width_chars(60)
        return label

    def page(self,title):
        page=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,margin=10,spacing=5)
        self.pages.append_page(page,Gtk.Label(label=title))
        return page

    def output(self,parent,height,name):
        view=Gtk.TextView(editable=False,cursor_visible=False,wrap_mode=Gtk.WrapMode.WORD_CHAR,
                          left_margin=7,right_margin=7,top_margin=5,bottom_margin=5)
        view.get_accessible().set_name(name)
        scroll=Gtk.ScrolledWindow()
        scroll.set_shadow_type(Gtk.ShadowType.IN)
        scroll.set_min_content_height(height)
        scroll.add(view)
        parent.pack_start(scroll,True,True,0)
        return view.get_buffer()

    def choice(self,grid,row,title,items):
        widget=Gtk.ComboBoxText()
        widget.get_accessible().set_name(title)
        for item in items:
            widget.append_text(item)
        widget.set_active(0)
        widget.set_hexpand(True)
        grid.attach(Gtk.Label(label=title,xalign=0),0,row,1,1)
        grid.attach(widget,1,row,1,1)
        return widget

    def actions(self,page,*names):
        row=Gtk.Box(spacing=10)
        page.pack_end(row,False,False,0)
        for name in reversed(names):
            button=Gtk.Button.new_with_label(name)
            button.connect('clicked',lambda _,action=name:self.run(action))
            self.buttons[name]=button
            row.pack_end(button,False,False,0)

    def select(self,button,name):
        if name in ('strip','panel') and button.get_active():
            self.options['theme'].set_active(True)
            if name=='strip':
                self.options['panel'].set_active(True)
        if not button.get_active() and name in ('theme','panel'):
            self.options['strip'].set_active(False)
            if name=='theme':
                self.options['panel'].set_active(False)
        if not self.installed:
            self.update_options()
            self.show(self.install_hint)

    def selected(self):
        return [k for k,v in self.options.items() if v.get_active()]

    def update_options(self):
        parts = self.selected()
        for action in ('Install', 'Preview'):
            self.buttons[action].set_sensitive(bool(parts) and not self.installed and not self.blocked)
        self.accent.set_sensitive('theme' in parts)
        self.scale.set_sensitive('theme' in parts or 'cursors' in parts)
        self.pattern.set_sensitive('desktop' in parts)
        self.monitor.set_sensitive('desktop' in parts and self.pattern.get_active_text() != 'Keep current')
        self.welcome.set_sensitive('theme' in parts)
        media = 'theme' in parts and self.welcome.get_active()
        self.media.set_sensitive(media)
        self.sounds.set_sensitive(media)

    def desktop_changed(self,widget):
        self.update_options()
        if self.pages.get_current_page() == 1:
            self.show(self.desktop_hint)

    def refresh(self):
        raw=core.read(core.TRACK)
        info=json.loads(raw) if raw else None
        active=core.read(core.BACKUP) is not None
        interrupted=core.JOURNAL.exists()
        native=(core.STATE/'native.json').exists()
        self.installed=bool(info)
        self.blocked=interrupted or native
        if info:
            core.check_roots(info)
            for name,button in self.options.items():
                button.set_active(name in info['parts'])
        for button in self.options.values():
            button.set_sensitive(not info and not self.blocked)
        legacy=bool(info and core.needs_upgrade(info))
        desktop = bool(set(self.selected()) - {'gtk4','qt'})
        ready = self.installed and not self.blocked
        self.buttons['Recover'].set_sensitive(interrupted and not native)
        self.buttons['Status'].set_sensitive(not self.blocked)
        self.buttons['Repair'].set_sensitive(ready and not legacy)
        self.buttons['Upgrade'].set_sensitive(ready and legacy and not active)
        for action in ('Show command','Activate'):
            self.buttons[action].set_sensitive(ready and desktop and not active and not legacy)
        self.buttons['Restore'].set_sensitive(ready and active)
        self.buttons['Uninstall'].set_sensitive(ready and not active)
        self.update_options()

        page = 2
        if native:
            state = 'Package active'
            hint = 'Open Settings Manager → Platinum to manage the installed package.'
        elif interrupted:
            state = 'Recovery needed'
            hint = 'A change was interrupted. Choose Recover before continuing.'
        elif active:
            state = 'Active'
            hint = 'Choose Restore before upgrading or removing the portable theme.'
        elif legacy:
            state = 'Update available'
            hint = 'Choose Upgrade to review the changes. Your component selection carries over.'
        elif info and desktop:
            state = 'Ready to activate'
            hint = 'Choose your desktop settings and click Activate. If Xfce is running, use Show command for the steps to finish after logout.'
            page = 1
        elif info:
            state = 'Installed'
            hint = 'Your selected styles work per application. See the portable guide for launch commands.'
        else:
            state = 'Ready to install'
            hint = 'Preview checks for file conflicts. Install copies the selected components to your account. You can activate them afterward.'
            page = 0

        self.state.set_text(state)
        self.install_hint = hint
        self.desktop_hint = hint
        if not self.blocked:
            if info:
                self.install_hint = 'To change components, restore and uninstall this copy first.'
            else:
                self.desktop_hint = 'Install the selected components before activating the desktop.'
        self.recovery_hint = hint if page == 2 else 'Status checks your files and installed version.'
        self.pages.set_current_page(page)
        self.show(hint)

    def show(self,text):
        self.status.set_text(text)

    def invoke(self,message,*args):
        # Installing the full icon set can take several seconds. Let GTK redraw
        # while the CLI owns the transaction, with all other actions locked.
        from gi.repository import GLib, Gio
        loop = GLib.MainLoop()
        response = None
        def finished(process,result):
            nonlocal response
            response = result
            loop.quit()

        self.show(message)
        self.pages.set_sensitive(False)
        self.win.set_deletable(False)
        try:
            process = Gio.Subprocess.new(
                [sys.executable, str(BASE/'install.py'), *args],
                Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_PIPE)
            process.communicate_utf8_async(None, None, finished)
            loop.run()
            _, output, error = process.communicate_utf8_finish(response)
            if not process.get_successful():
                raise ValueError(error.strip() or 'Operation failed.')
            return output.strip()
        except GLib.Error as error:
            raise ValueError(error.message) from error
        finally:
            self.win.set_deletable(True)
            self.pages.set_sensitive(True)

    def console_steps(self,args):
        command = shlex.join(['python3',str(BASE/'install.py'),*args])
        self.show('Save the command below. Log out of Xfce, press Ctrl+Alt+F3, '
                  'sign in as the same user and run it.\n' + command)

    def switched(self,_,page,index):
        if index==3:
            self.run('Check again')
        else:
            self.show((self.install_hint, self.desktop_hint, self.recovery_hint)[index])

    def activation(self):
        args=['activate']
        if 'theme' in self.selected():
            args+=['--accent',self.accent.get_active_text()]
        if self.scale.get_sensitive() and self.scale.get_active():
            args+=['--scale','2']
        if 'desktop' in self.selected():
            name=self.pattern.get_active_text()
            output=self.monitor.get_text().strip()
            if name=='Keep current':
                args.append('--keep-wallpaper')
            else:
                if output:
                    args+=['--monitor',output]
                if name in core.TILES and not output:
                    raise ValueError('Enter a display name for tiled patterns.')
                args+=['--pattern' if name in core.TILES else '--wallpaper',name]
        if self.welcome.get_sensitive() and self.welcome.get_active():
            path=self.media.get_filename()
            if not path:
                raise ValueError('Choose the extracted session pack folder or turn off Welcome after login.')
            args+=['--session',path]
            if self.sounds.get_active():
                args.append('--sounds')
        return args

    def run(self,name):
        try:
            parts=self.selected()
            if name=='Check again':
                rows=list(checks(parts))
                self.report.set_text('\n'.join(f'{s}   {k}   •   {v}' for s,k,v in rows))
                missing = [label for status,label,_ in rows if status == 'Missing']
                if missing:
                    self.show('Missing requirements · ' + ', '.join(missing) + '. Install them and choose Check again.')
                else:
                    self.show('All required checks passed. Optional items affect individual features.')
                return
            if name=='Status':
                self.show(self.invoke('Checking installed files…','status'))
                return
            if name=='Upgrade':
                # The CLI appends every absolute path to its summary. Thousands
                # of rows exceed GTK's window limit even on a large display.
                preview=self.invoke('Checking for changes…','upgrade','--preview')
                warning='\n'.join(line for line in preview.splitlines() if not line.startswith('/'))
                self.show(warning)
                args=['upgrade']
            elif name in ('Install','Preview'):
                if not parts:
                    raise ValueError('Select at least one component.')
                args=['--components',*parts]
                text=self.invoke('Checking selected files…','preview',*args)
                self.show(text)
                if name=='Preview':
                    return
                warning=f'Platinum will copy the selected components to {core.DATA}.'
                if 'panel' in parts:
                    warning += ' Activating this selection later will replace your panels.'
                args=['install',*args]
            else:
                args=self.activation() if name in ('Show command','Activate') else [name.lower()]
                if name=='Show command':
                    self.console_steps(args)
                    return
                warning={'Recover':'Roll back the interrupted operation while logged out of Xfce?',
                         'Repair':'Restore missing files and keep local edits?',
                         'Activate':'Platinum will save your current settings before changing the desktop.',
                         'Restore':'Restore the previous settings and archive later edits?',
                         'Uninstall':'Remove unchanged files managed by Platinum?'}[name]
                if name=='Activate' and 'panel' in parts:
                    warning += ' This replaces your panels until you restore them.'
            if name in ('Activate','Restore','Upgrade','Repair','Recover'):
                try:
                    core.offline()
                except ValueError:
                    self.console_steps(args)
                    return
            if not confirm(self.win,name,name+' Platinum?',warning):
                return
            result=self.invoke('Updating Platinum files…',*args)
            self.refresh()
            if name not in ('Install','Upgrade'):
                self.show(result)
        except (OSError,ValueError,KeyError) as exc:
            if core.JOURNAL.exists():
                self.refresh()
            self.show(str(exc))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Check the default desktop without opening a window')
    if parser.parse_args().check:
        rows=list(checks(core.DEFAULTS))
        for status,subject,detail in rows:
            print(f'{status:9} {subject} — {detail}')
        sys.exit(int(any(row[0]=='Missing' for row in rows)))
    try:
        setup=launch()
        setup.win.connect('destroy',Gtk.main_quit)
        Gtk.main()
    except (OSError,ImportError,ValueError,KeyError) as exc:
        sys.exit(f'Platinum Setup: {exc}. Use python3 setup.py --check for details.')
