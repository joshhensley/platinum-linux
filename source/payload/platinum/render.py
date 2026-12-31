"""Render an offline Xfce panel profile without replacing existing settings."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET


def compose(directory, strip):
    directory = directory.resolve()
    root = ET.parse(directory / 'top.xml').getroot()
    panels = root.find("property[@name='panels']")
    plugins = root.find("property[@name='plugins']")
    if strip:
        xml = (directory / 'strip.xml').read_text()
        fragment = ET.fromstring('<strip>' + xml + '</strip>')
        panels.insert(1, ET.Element('value', type='int', value='2'))
        for prop in fragment:
            target = panels if prop.get('name') == 'panel-2' else plugins
            target.append(prop)

    for node in root.iter():
        value = node.get('value')
        if value is not None:
            value = value.replace('file://@DATA@', directory.parent.as_uri())
            node.set('value', value.replace('@DATA@', str(directory.parent)))

    expected = ['panel-1', 'panel-2'] if strip else ['panel-1']
    actual = [p.get('name') for p in panels.findall("property[@type='empty']")]
    listed = ['panel-' + p.get('value') for p in panels.findall('value')]
    if expected != actual or listed != actual:
        raise ValueError('Inconsistent panel list')
    refs = [e.get('value') for e in panels.findall("property/property[@name='plugin-ids']/value")]
    ids = [e.get('name').removeprefix('plugin-') for e in plugins]
    if sorted(ids) != sorted(refs) or len(refs) != len(set(refs)):
        raise ValueError('Inconsistent panel plugin IDs')
    ET.indent(root)
    return ET.tostring(root, encoding='unicode')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('output', type=Path)
    args.add_argument('--strip', action='store_true')
    opt = args.parse_args()
    result = compose(Path(__file__).resolve().parent, opt.strip)
    opt.output.parent.mkdir(parents=True, exist_ok=True)
    with opt.output.open('x') as fp:
        print(result, file=fp)
