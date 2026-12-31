"""Launch a single Qt Widgets application without changing desktop settings."""
import argparse
import os
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--kvantum', action='store_true', help='Use the installed Kvantum engine instead of Fusion')
parser.add_argument('program')
parser.add_argument('args', nargs=argparse.REMAINDER)
args = parser.parse_args()
sheet = Path(__file__).resolve().with_name('Platinum.qss')
if not sheet.is_file():
    parser.error('Platinum.qss is missing')
os.environ['QT_STYLE_OVERRIDE'] = 'kvantum' if args.kvantum else 'Fusion'
try:
    os.execvp(args.program, [args.program, '-stylesheet', str(sheet), *args.args])
except OSError as error:
    parser.error(str(error))
