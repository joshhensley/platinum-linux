"""Exercise offline first-login recovery and multi-output activation in a private home."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(root/'payload/platinum'))
import wallpaper as helper

with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    env = dict(HOME=directory, PATH=os.environ['PATH'])

    def run(*args):
        subprocess.run([sys.executable, root/'install.py', *args], env=env,
                       check=True, stdout=subprocess.DEVNULL)

    run('install', '--components', 'desktop')
    run('activate', '--monitor', 'DP-1', '--monitor', 'eDP-1', '--monitor', 'DP-1')
    channel = home/'.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml'
    xml = ET.parse(channel)
    outputs = xml.findall(".//property[@name='screen0']/property")
    assert sorted(i.get('name') for i in outputs) == ['monitorDP-1','monitoreDP-1']
    for output in outputs:
        assert output.find(".//property[@name='last-image']").get('value').endswith('Mac OS Background.jpg')
    run('restore')
    assert not channel.exists()
    print('PASS repeated --monitor, deduplication, two output paths and restoration')

    run('activate')
    entry = home/'.config/autostart/platinum-wallpaper.desktop'
    profile = home/'.local/state/platinum-theme/profile.json'
    picture = home/'.local/share/backgrounds/Platinum/Mac OS Background.jpg'
    assert helper.managed(entry, profile)
    with patch.object(helper.time, 'sleep'), patch.object(helper, 'primary', return_value='DP-1'):
        with patch.object(helper, 'apply', return_value=False) as apply:
            try:
                helper.first_login(entry, profile, picture)
            except SystemExit:
                pass
            assert entry.exists() and apply.call_count == 4
        with patch.object(helper, 'apply', side_effect=[subprocess.TimeoutExpired('query', 2), False, True]) as apply:
            helper.first_login(entry, profile, picture)
            assert apply.call_count == 3 and not entry.exists()
        entry.write_text('changed')
        with patch.object(helper, 'apply') as apply:
            helper.first_login(entry, profile, picture)
            assert not apply.called and entry.read_text() == 'changed'
        with patch.object(helper.subprocess, 'check_output', side_effect=['','','',str(picture),'0']) as query:
            assert not helper.apply('DP-1', picture)
            commands = [call.args[0] for call in query.call_args_list]
            assert [cmd[-1] for cmd in commands if '-s' in cmd] == [str(picture), '4', '5']
            print('PASS first-login refresh never disables the desktop picture')
    run('restore')
    run('uninstall')
    print('PASS retry on timeout and stale readback, bounded failure, edited entry preserved')
