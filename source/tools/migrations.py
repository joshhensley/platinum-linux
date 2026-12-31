"""Record a released payload's managed digests, including component-specific CSS."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('version')
args = parser.parse_args()
name = 'Platinum-' + args.version
archive = root/'dist'/(name+'.tar.gz')
if hashlib.sha256(archive.read_bytes()).hexdigest() != Path(str(archive)+'.sha256').read_text().split()[0]:
    raise ValueError('Release checksum mismatch')
with tarfile.open(archive) as tar:
    def read(path):
        return tar.extractfile(name+'/'+path).read()
    if read('VERSION').decode().strip() != args.version:
        raise ValueError('Wrong version')
    files = {item['path']:item['sha256'] for item in json.loads(read('assets.json'))['files']}
    for path, sha in files.items():
        if hashlib.sha256(read('payload/'+path)).hexdigest()!=sha:
            raise ValueError(path)
    css = read('payload/themes/Platinum/gtk-3.0/gtk.css')
    variants = {}
    for part, path in [('panel','top'),('strip','strip')]:
        css += b'\n'+read('payload/platinum/'+path+'.css')
        variants[part] = hashlib.sha256(css).hexdigest()
doc = root/'migrations.json'
data = json.loads(doc.read_text()) if doc.exists() else {}
snapshot = dict(files=files, css=variants)
if args.version in data and data[args.version]!=snapshot:
    raise ValueError('Previous migration already recorded with different inputs')
data[args.version] = snapshot
doc.write_text(json.dumps(data,sort_keys=True,indent=1)+'\n')
