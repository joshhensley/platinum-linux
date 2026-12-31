"""Check attribution index coverage without network access."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
credits = root / 'CREDITS.md'
links = set(re.findall(r'\]\(([^)#]+)', credits.read_text()))
missing = sorted(link for link in links if not (root / link).is_file())
if missing:
    raise SystemExit(f'Missing credit records: {missing}')
records = [*root.glob('*.md'), *root.joinpath('docs').rglob('*.md')]
unlisted = sorted(str(path.relative_to(root)) for path in records
                  if path != credits and re.search('https?://', path.read_text())
                  and str(path.relative_to(root)) not in links)
if unlisted:
    raise SystemExit(f'Add source records to CREDITS.md: {unlisted}')
print(f'PASS {len(links)} credit records and source coverage in project Markdown')
