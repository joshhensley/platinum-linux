"""Offline checks for profile integrity, path handling and accidental overwrites."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

source = Path(__file__).resolve().parents[2] / 'payload/platinum'
with tempfile.TemporaryDirectory() as tmp:
    data = Path(tmp) / 'home & work #1'
    folder = shutil.copytree(source, data / 'platinum')
    output = Path(tmp) / 'panel.xml'
    cmd = [sys.executable, str(folder / 'render.py'), str(output)]
    subprocess.run(cmd, check=True)
    saved = output.read_bytes()
    assert b'panel-2' not in saved
    assert ET.parse(output).find(".//property[@name='button-icon']").get('value') == str(folder/'mark.svg')
    assert subprocess.run(cmd, capture_output=True).returncode != 0
    assert output.read_bytes() == saved
    cmd[-1] = str(Path(tmp)/'both.xml')
    subprocess.run(cmd + ['--strip'], check=True)
    tree = ET.parse(cmd[-1])
    assert tree.find(".//property[@name='panel-2']") is not None
    assert not tree.findall(".//property[@value='appmenu']")
    urls = [e.get('value') for e in tree.iter() if e.get('value','').startswith('file:')]
    assert all(u.startswith(data.as_uri()) for u in urls)
    template = folder / 'top.xml'
    template.write_text(template.read_text().replace('<value type="int" value="3"/>',
                                                       '<value type="int" value="1"/>'))
    cmd[-1] = str(Path(tmp)/'invalid.xml')
    bad = subprocess.run(cmd, capture_output=True)
    assert b'Inconsistent panel plugin IDs' in bad.stderr and not Path(cmd[-1]).exists()
    print('PASS offline top, combined, XML and URI paths, overwrite and duplicate refusal')
