"""Compare isolated Pango rasterizations with the shipped rule at 96 dpi."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as path:
    home = Path(path)
    config = home/'config'
    directory = config/'fontconfig/conf.d'
    directory.mkdir(parents=True)
    fontconfig = home/'fonts.conf'
    fontconfig.write_text('<fontconfig><include>/etc/fonts/fonts.conf</include>'
                          f'<dir>{escape(str(root))}/payload/fonts/Platinum</dir></fontconfig>')
    env = dict(PATH=os.environ['PATH'], HOME=path, FONTCONFIG_FILE=str(fontconfig),
               XDG_CONFIG_HOME=str(config), LC_ALL='C.UTF-8')
    for face, size in [('Charcoal',12), ('Charcoal',24), ('Geneva 10px',10), ('Geneva 10px',20)]:
        rule = directory/'99-platinum-rendering.conf'
        sample = home/'sample.png'
        def render():
            match = subprocess.check_output(['fc-match','-f','%{file}',f'{face}:pixelsize={size}'],env=env,text=True)
            assert match.startswith(str(root/'payload/fonts/Platinum')+'/'), match
            subprocess.run(['pango-view','-q','--dpi=96',f'--font={face} {size*.75:g}',
                            '--text=File   Edit   View   Save changes?   Applications   0123456789',
                            '-o', sample],env=env,check=True)
            return sample.read_bytes()
        before = render()
        shutil.copyfile(root/'payload/platinum/classic.conf',rule)
        classic = render()
        assert (classic != before) == (size == 12), (face,size)
        if face.startswith('Geneva'):
            rule.write_text(rule.read_text().replace('Charcoal/Charcoal.ttf','Geneva10px/geneva-10px.ttf')
                            .replace('11.9',str(size-.1)).replace('12.1',str(size+.1)))
            print('Geneva full hinting comparison',size,'unchanged' if render()==before else 'different')
        rule.unlink()
        assert render() == before
        print('PASS',face,size,'Classic', 'changed' if classic != before else 'unchanged', 'and Smooth restored')
