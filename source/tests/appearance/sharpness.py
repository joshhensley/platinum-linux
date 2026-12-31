"""Use the actual bundled faces and inspect ink samples from Pango at 96 and 192 dpi."""
import os
from pathlib import Path
import subprocess
import tempfile
from xml.sax.saxutils import escape

import cairo

root = Path(__file__).resolve().parents[2]
fonts = root/'payload/fonts/Platinum'
samples = [
    ('Charcoal', 'Charcoal', 9), ('Chicago', 'Chicago', 9),
    ('Geneva 10px', 'Geneva10px', 7.5), ('Barlow Medium', 'Barlow', 9),
    ('Barlow Medium', 'Barlow', 12), ('Fira Sans Bold', 'FiraSans', 9.75),
    ('Fira Sans Bold', 'FiraSans', 12), ('Monaco', 'Monaco', 9),
]
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    config = home/'fonts.conf'
    config.write_text(f'<fontconfig><dir>{escape(str(fonts))}</dir>'
                      f'<cachedir>{escape(tmp)}/cache</cachedir>'
                      f'<include>{escape(str(root))}/payload/platinum/classic.conf</include></fontconfig>')
    env = dict(PATH=os.environ['PATH'], HOME=tmp, LANG='C.UTF-8', FONTCONFIG_FILE=str(config))
    for face, folder, pt in samples:
        for scale in (1,2):
            dpi = 96*scale
            px = pt*dpi/72
            match = subprocess.check_output(['fc-match','-f','%{file}',face.replace(' Bold', ':style=Bold')+f':pixelsize={px}'],
                                            env=env,text=True)
            assert Path(match).parent == fonts/folder, match
            shot = home/'type.png'
            subprocess.run(['pango-view','-q',f'--dpi={dpi}',f'--font={face} {pt:g}',
                            '--text=File  Edit  View  Open…  Save  0123456789','-o',shot],
                           env=env,check=True)
            image = cairo.ImageSurface.create_from_png(str(shot))
            assert image.get_format() in (cairo.FORMAT_RGB24,cairo.FORMAT_ARGB32)
            values = bytes(image.get_data())[::4]
            assert min(values) < 45 and max(values)==255
            if face=='Charcoal' and scale==1:
                assert set(values)=={0,255}
            print('PASS',face,f'{px:g}px',Path(match).name,'tone levels',len(set(values)))
