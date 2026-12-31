"""Check the downloads-only GitHub checkout against this release and its files."""
import argparse
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
version = (root / 'VERSION').read_text().strip()
repo = 'https://github.com/joshhensley/platinum-linux'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('public', type=Path)
parser.add_argument('portable', type=Path)
parser.add_argument('packages', type=Path)
args = parser.parse_args()
site = args.public.resolve()
assets = {f.name for folder in (args.portable, args.packages) for f in folder.iterdir() if f.is_file()}
installers = {name for name in assets if name.endswith(('.deb', '.rpm', '.pkg.tar.zst'))}
assert len(installers) == 3
assert (site/'RELEASE_NOTES.md').read_bytes() == (root/'RELEASE_NOTES.md').read_bytes()
assert (site/'release-key.pub').read_bytes() == (root/'tools/release-key.pub').read_bytes()

pages = {p: p.read_text() for p in site.glob('*.md')}
start = site/'README.md'
headings = {}
for page, body in pages.items():
    headings[page] = {re.sub(r'[^\w -]', '', title).strip().lower().replace(' ', '-')
                      for title in re.findall(r'^#+ (.+)$', body, re.M)}
assert {'install-platinum', 'activate-platinum', 'restore-your-desktop'} <= headings[start]

linked = set()
for page, body in pages.items():
    for link in re.findall(r'\]\(([^)]+)\)', body):
        if link.startswith(repo+'/releases/download/'):
            prefix = f'{repo}/releases/download/v{version}/'
            assert link.startswith(prefix) and link[len(prefix):] in assets, (page, link)
            if page == start:
                linked.add(link[len(prefix):])
        elif link.startswith(repo+'/releases/tag/'):
            assert link == f'{repo}/releases/tag/v{version}', (page, link)
        elif not link.startswith('https://'):
            path, _, anchor = link.partition('#')
            target = (site/path).resolve() if path else page
            assert target.is_relative_to(site) and target.is_file(), (page, link)
            assert not anchor or anchor in headings.get(target, set()), (page, link)
assert installers <= linked, installers-linked
print('PASS public guide links, installer names, navigation, release notes and key')
