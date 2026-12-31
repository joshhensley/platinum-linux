from input_x11 import *
gi.require_version("GdkX11","3.0")
from gi.repository import GdkX11
from profile import finder
import subprocess as sp

folder = Path.home()/'Projects'
folder.mkdir()
for name in ('Archive','Drawings','Notes','Reference','Utilities'):
    (folder/name).mkdir()
(folder/'Draft.txt').write_text('Disposable test document')
with finder():
    wait(.8)
    sp.run(["xfdesktop","--arrange"],check=True)
    wait(.5)
    shot('desktop')
    sp.Popen(['thunar',str(folder)])
    wait(1.3)
    shot('folder')
    def active_title():
        return sp.check_output(['xprop','-id',str(Gdk.Screen.get_default().get_active_window().get_xid()),'_NET_WM_NAME'],text=True)
    click(446,118)
    shot('selected')
    click(1225,58)
    shot('inactive')
    # Detect invisible labels even when the file operations still succeed.
    from gi.repository import GdkPixbuf
    for state,ink in [("selected",255),("inactive",255)]:
        pix=GdkPixbuf.Pixbuf.new_from_file(f"/out/{state}.png")
        data=pix.get_pixels()
        def rgb(x,y):
            i=y*pix.get_rowstride()+x*pix.get_n_channels()
            return data[i:i+3]
        assert sum(rgb(x,y)==bytes([ink])*3 for x in range(420,475) for y in range(138,154))>8,state
        assert sum(rgb(x,y)[0]<112 for y in range(139,152) for x in range(428,465))>180,state
    click(275,39)
    click(446,118)
    key('F2')
    wait(.4)
    for letter in 'memo':
        key(letter)
    key('Return')
    wait(.6)
    shot('renamed')
    print('Renamed',list(folder.glob('*.txt')),flush=True)
    assert (folder/'memo.txt').is_file()
    drag((446,118),(46,118))
    wait(.7)
    shot('moved')
    target=folder/'Archive/memo.txt'
    assert target.is_file() and not (folder/'memo.txt').exists()
    click(46,118,2)
    wait(.8)
    shot('archive')
    print(active_title(),flush=True)
    assert 'Archive' in active_title()
    click(46,118)
    key('Delete')
    wait(.8)
    shot('trashed')
    trash=Path.home()/'.local/share/Trash/files/memo.txt'
    assert not target.exists() and trash.read_bytes()==b'Disposable test document'
    key('Alt_L','Left')
    wait(.4)
    shot('back')
    assert 'Projects' in active_title()
    print('PASS rename, drag, open Archive, trash, back')
    # Arrange two separate windows in the same guest for a final visual check.
    drag((258,38),(357,127))
    for name in ('Personal','Shared','Desktop','Library','Samples'):
        (folder/'Reference'/name).mkdir()
    for filename in ('Index.txt','Notes.txt','Sources.zip'):
        (folder/'Reference'/filename).touch()
    sp.Popen(['thunar',str(folder/'Reference')])
    wait(1)
    front=Gdk.Screen.get_default().get_active_window()
    _,x0,y0=front.get_origin()
    assert 'Reference' in active_title()
    drag((x0+240,y0-11),(695,315))
    wait(.4)
    _,x0,y0=front.get_origin()
    click(x0+119,y0+69)
    move(1120,655)
    shot('overview')
