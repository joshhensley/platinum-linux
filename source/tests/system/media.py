"""Offline event, integrity, rollback and removal checks in a private home."""
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from unittest.mock import patch

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'payload/platinum'))
sys.dont_write_bytecode=True
import system

with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)/'Test & home'
    home.mkdir()
    env=dict(HOME=str(home), PATH=os.environ['PATH'])
    def run(*args, error=None):
        result=subprocess.run([sys.executable,'install.py',*args],cwd=root,env=env,capture_output=True,text=True)
        if error:
            assert result.returncode and error in result.stderr, result
        else:
            assert result.returncode==0,result

    folder=home/'media'
    shutil.copytree(root/'session',folder)
    state=home/'.local/state/platinum-theme'
    system.MEDIA=state/'session'
    auto=home/'.config/autostart/platinum-welcome.desktop'
    run('install')
    run('activate')
    assert not auto.exists() and not system.MEDIA.exists()
    run('restore')
    run('activate','--sounds',error='requires --session')
    args=('activate','--session',str(folder))
    original=(folder/'welcome.svg').read_bytes()
    (folder/'welcome.svg').write_bytes(b'bad')
    run(*args,error='hash mismatch')
    (folder/'welcome.svg').write_bytes(original)
    auto.parent.mkdir(parents=True,exist_ok=True)
    auto.write_text('user entry')
    run(*args,error='Existing session file')
    assert auto.read_text()=='user entry'
    auto.unlink()
    run(*args)
    subprocess.run(['desktop-file-validate',auto],check=True)
    assert auto.exists() and list(system.MEDIA.iterdir())==[system.MEDIA/'welcome.svg']
    with patch.object(system.subprocess,'Popen') as play:
        system.sound('welcome')
        system.sound('leave')
        play.assert_not_called()
    run('restore')
    assert not auto.exists()
    print('PASS silent default, tamper and conflict rejection, artwork only and opt-out')
    run(*args,'--sounds')
    for event in ('welcome','leave'):
        path=system.MEDIA/(event+'.wav')
        with wave.open(str(path)) as f:
            assert f.getparams()[:3]==(1,2,24000)
            n=f.getnframes()
            samples=struct.unpack(f'<{n}h',f.readframes(n))
        peak=20*math.log10(max(map(abs,samples))/32768)
        rms=20*math.log10(math.sqrt(sum(x*x for x in samples)/n)/32768)
        assert -22<peak<-10 and -44<rms<-20 and samples[0]==samples[-1]==0
        with patch.object(system.shutil,'which',return_value=True), patch.object(system.subprocess,'Popen') as play:
            system.sound(event)
            assert play.call_args.args[0]==['pw-play',str(path)]
        print(f'PASS {event} {n/24:.0f} ms peak {peak:.2f} dBFS RMS {rms:.2f} dBFS')
    run('restore')
    run('uninstall')
    assert not auto.exists() and not list(system.MEDIA.iterdir())
    print('PASS separate sound opt-in, event dispatch and rollback')
