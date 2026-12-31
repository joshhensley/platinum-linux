"""Check the startup config editor and rollback without touching system paths."""
import importlib.util
import json
from pathlib import Path
import tempfile
from unittest.mock import patch

source = Path(__file__).resolve().parents[2]/'extras/startup/setup.py'
spec=importlib.util.spec_from_file_location('startup_setup',source)
startup=importlib.util.module_from_spec(spec)
spec.loader.exec_module(startup)

prior=b'# defaults\n[greeter]\n# background=example\nbackground=mine\nkeyboard=onboard\n[extra]\nbackground=keep\n'
applied=startup.settings(prior,'greeter',{'background':'platinum','theme-name':'Platinum'})
assert b'keyboard=onboard\n' in applied
assert b'[extra]\nbackground=keep\n' in applied
assert b'background=mine\n' not in applied
assert b'# background=example\n' in applied
assert startup.settings(b'[Daemon]', 'Daemon', {'Theme':'platinum'}) == b'[Daemon]\nTheme=platinum\n'
try:
    startup.settings(b'[Daemon]\n[Daemon]\n', 'Daemon', {'Theme':'platinum'})
except ValueError:
    pass
else:
    raise AssertionError('Ambiguous duplicate section accepted')

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    conf=root/'config'
    image=root/'share/login.png'
    receipt=root/'record'
    startup.write(conf, applied, 0o640)
    startup.write(image,b'image')
    saved=[(str(conf),startup.encode(prior),startup.encode(applied),0o640),
           (str(image),None,startup.encode(b'image'),0o644)]
    startup.write(receipt,json.dumps(saved).encode(),0o600)
    with patch.object(startup,'LOGIN_CONFIG',conf),patch.object(startup,'LOGIN_IMAGE',image):
        conf.write_bytes(b'local edit')
        try:
            startup.revert(receipt,'login')
        except ValueError:
            pass
        else:
            raise AssertionError('Edited configuration was overwritten')
        assert conf.read_bytes()==b'local edit' and image.exists() and receipt.exists()
        conf.write_bytes(applied)
        startup.revert(receipt,'login')
        assert conf.read_bytes()==prior and conf.stat().st_mode & 0o777 == 0o640
        assert not image.exists() and not receipt.exists()
print('PASS startup INI edits, ambiguity refusal, conflict protection and exact rollback')
