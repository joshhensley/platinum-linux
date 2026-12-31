"""Reject absent or substituted upgrade inputs, even with a matching external sidecar."""
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from release_fixture import historical_release

with TemporaryDirectory() as tmp, patch.dict(os.environ, PLATINUM_FIXTURES=tmp):
    archive = Path(tmp) / 'Platinum-0.8.0.tar.gz'
    try:
        historical_release('0.8.0')
    except FileNotFoundError as error:
        assert 'PLATINUM_FIXTURES' in str(error)
    else:
        raise AssertionError('Missing external fixture silently accepted')
    archive.write_bytes(b'wrong archive')
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    Path(str(archive)+'.sha256').write_text(f'{digest}  {archive.name}\n')
    try:
        historical_release('0.8.0')
    except ValueError as error:
        assert 'checksum mismatch' in str(error)
    else:
        raise AssertionError('Untrusted external checksum accepted')
print('PASS missing and substituted historical fixtures refused')
