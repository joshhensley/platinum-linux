"""Guard the aligned control and menu scans on the narrow Arch fixture."""
from pathlib import Path
import re
import subprocess
import sys

report = subprocess.check_output(
    [sys.executable, str(Path(__file__).with_name('audit.py')), '--compact',
     '--narrow', sys.argv[1]], text=True)
scores = {name: (int(matches), int(length)) for name, matches, length in
          re.findall(r'^(.+?) +([0-9]+)/ *([0-9]+) +[.X]+$', report, re.M)}
for name, minimum, length in [
        ('Active title', 22, 22), ('Inactive top', 16, 16), ('Close', 20, 20),
        ('Zoom and shade', 37, 37), ('Shaded lower edge', 7, 7),
        ('Top panel', 20, 20), ('Local menu bar', 20, 20),
        ('File and first row', 38, 38), ('Separator', 2, 2)]:
    actual, count = scores[name]
    if count != length or actual < minimum:
        sys.exit(f'{name} matched {actual}/{count}, expected at least {minimum}/{length}')
    print(f'PASS {name} {actual}/{count}')
