"""Open historical installers only after checking against the source tree's pin."""
import hashlib
import io
import os
from pathlib import Path
import tarfile


def historical_release(version):
    dist = Path(__file__).resolve().parents[2] / 'dist'
    name = f'Platinum-{version}.tar.gz'
    source = Path(os.environ.get('PLATINUM_FIXTURES') or dist) / name
    if not source.is_file():
        raise FileNotFoundError(f'{name} required in dist or PLATINUM_FIXTURES')
    data = source.read_bytes()
    expected = (dist / (name + '.sha256')).read_text().split()
    if expected != [hashlib.sha256(data).hexdigest(), name]:
        raise ValueError(f'Historical fixture checksum mismatch: {name}')
    return tarfile.open(fileobj=io.BytesIO(data), mode='r:gz')
