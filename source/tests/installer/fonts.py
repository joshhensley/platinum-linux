"""Check 0.8.0 upgrades and Pango selection with only the supplied fonts visible."""
import os
from pathlib import Path
import subprocess
import sys
from release_fixture import historical_release
import tempfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    home = work / 'home'
    home.mkdir()
    env = dict(HOME=str(home), PATH=os.environ['PATH'])
    with historical_release('0.8.0') as tar:
        tar.extractall(work, filter='data')

    def run(*args, cwd=root):
        return subprocess.check_output([sys.executable, 'install.py', *args],
                                       cwd=cwd, env=env, text=True)

    run('install', '--components', 'theme', cwd=work/'Platinum-0.8.0')
    fonts = home/'.local/share/fonts/Platinum'
    preview = run('upgrade', '--preview')
    assert 'Barlow-Medium.ttf' in preview and not fonts.exists()
    run('upgrade')
    assert 'Already current' in run('upgrade')
    assert len(list(fonts.rglob('OFL.txt'))) == 2
    config = work/'fonts.conf'
    config.write_text(f'<fontconfig><dir>{fonts}</dir><cachedir>{work}/cache</cachedir></fontconfig>')
    env['FONTCONFIG_FILE'] = str(config)
    run('activate')
    os.environ['FONTCONFIG_FILE'] = str(config)
    import gi
    gi.require_version('Pango', '1.0')
    gi.require_version('PangoCairo', '1.0')
    from gi.repository import Pango, PangoCairo
    context = PangoCairo.FontMap.get_default().create_context()
    channels = home/'.config/xfce4/xfconf/xfce-perchannel-xml'
    for channel, key, family, weight in [('xsettings', 'FontName', 'Geneva 10px', Pango.Weight.NORMAL),
                                         ('xfwm4', 'title_font', 'Charcoal', Pango.Weight.NORMAL)]:
        value = ET.parse(channels/(channel+'.xml')).find(f".//property[@name='{key}']").get('value')
        layout = Pango.Layout.new(context)
        layout.set_font_description(Pango.FontDescription.from_string(value))
        layout.set_text('File   Montréal   Developer', -1)
        actual = layout.get_iter().get_run().item.analysis.font.describe()
        assert actual.get_family() == family and actual.get_weight() == weight, actual.to_string()
        assert not layout.get_unknown_glyphs_count()
        accents = []
        it = layout.get_iter()
        while True:
            run_info = it.get_run()
            if run_info:
                accents.append(run_info.item.analysis.font.describe().get_family())
            if not it.next_run():
                break
        if family == 'Geneva 10px':
            assert 'Barlow' in accents, accents
        print('PASS', value, '->', actual.to_string())
    for family in ('Chicago', 'Monaco', 'Fira Sans', 'Barlow'):
        resolved = subprocess.check_output(['fc-match','-f','%{family[0]}',family],env=env,text=True)
        assert resolved == family, (family,resolved)
    run('restore')
    run('uninstall')
    assert not fonts.exists()
    print('PASS released 0.8 font upgrade, activation, restore and removal')
