"""Test-only settings for the single Xvfb monitor. Undo changes in reverse order."""
from contextlib import contextmanager
from pathlib import Path
import subprocess as sp

wall = '/backdrop/screen0/monitorscreen/workspace0/'
settings = {
    'xfce4-desktop': {
        wall+'last-image': ('string',str(Path.home()/'.local/share/backgrounds/Platinum/Weave.png')),
        wall+'image-style': ('int','2'),
        '/desktop-icons/icon-size': ('uint','32'),
        '/desktop-icons/gravity': ('int','2'),
        '/desktop-icons/confirm-sorting': ('bool','false'),
        '/desktop-icons/use-custom-font-size': ('bool','true'),
        '/desktop-icons/font-size': ('double','8.5'),
        '/desktop-icons/file-icons/show-home': ('bool','false'),
        '/desktop-icons/file-icons/show-filesystem': ('bool','true'),
    },
    'thunar': {
        '/last-view': ('string','ThunarIconView'),
        '/last-window-height': ('int','288'),
        '/misc-window-title-style': ('string','THUNAR_WINDOW_TITLE_STYLE_FOLDER_NAME_WITHOUT_THUNAR_SUFFIX'),
        '/last-side-pane': ('string','void'),
        '/last-icon-view-zoom-level': ('string','THUNAR_ZOOM_LEVEL_50_PERCENT'),
        '/last-menubar-visible': ('bool','true'),
        '/last-statusbar-visible': ('bool','true'),
        '/misc-small-toolbar-icons': ('bool','true'),
        '/misc-always-show-tabs': ('bool','false'),
        '/last-image-preview-visible': ('bool','false'),
        '/misc-open-new-windows-in-split-view': ('bool','false'),
        '/misc-single-click': ('bool','false'),
        '/misc-open-new-window-as-tab': ('bool','false'),
        '/misc-confirm-move-to-trash': ('bool','false'),
    }
}

def read(args):
    proc=sp.run(args,capture_output=True,text=True)
    return proc.stdout.rstrip('\n') if proc.returncode==0 else None

@contextmanager
def finder():
    undo=[]
    try:
        for channel,props in settings.items():
            for prop,(kind,value) in props.items():
                args=['xfconf-query','-c',channel,'-p',prop]
                old=read(args)
                sp.run(args+['-n','-t',kind,'-s',value],check=True)
                undo.append((args,old))
        yield
    finally:
        for args,old in reversed(undo):
            sp.run(args+(['-r'] if old is None else ['-s',old]),check=True)
            assert read(args)==old,args
        print('Restored',len(undo),'properties')
