"""Run installer actions against temporary XDG trees. No real session changes."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
PROGRAM=ROOT/'install.py'
FAILURE="""
from unittest.mock import patch
import os, runpy, sys
replace=os.replace
suffix=sys.argv.pop()
sys.argv[0]='install.py'
def fail_once(src,dst):
    if str(dst).endswith(suffix):
        raise OSError('simulated failed write')
    replace(src,dst)
unlink=os.unlink
def fail_delete(path,*args,**kwargs):
    if str(path).endswith(suffix):
        raise OSError('simulated failed write')
    unlink(path,*args,**kwargs)
with patch('os.replace',fail_once), patch('os.unlink',fail_delete):
    runpy.run_path('install.py',run_name='__main__')
"""

def run(*args, error=None, fail=None):
    cmd=[sys.executable,str(PROGRAM),*args]
    if fail:
        cmd=[sys.executable,'-c',FAILURE,*args,fail]
        error='simulated failed write'
    result=subprocess.run(cmd,env=env,cwd=ROOT,capture_output=True,text=True)
    if error:
        assert result.returncode and error in result.stderr,(cmd,result)
    else:
        assert not result.returncode,(cmd,result)
    return result.stdout

def files():
    return {p.relative_to(home):(p.read_bytes(),p.stat().st_mode) for p in home.rglob('*')
            if p.is_file()}

with tempfile.TemporaryDirectory() as temp:
    home=Path(temp)/'Personal & Tests'
    home.mkdir()
    data,config,state=(home/p for p in ['Data','Config','State'])
    env=dict(HOME=str(home),XDG_CONFIG_HOME=str(config),XDG_DATA_HOME=str(data),
             XDG_STATE_HOME=str(state),PATH=os.environ['PATH'])
    xml=config/'xfce4/xfconf/xfce-perchannel-xml'
    xml.mkdir(parents=True)
    original=xml/'xsettings.xml'
    original.write_text('<channel name="xsettings" version="1.0"><property name="Keep" type="bool" value="true"/></channel>')
    original.chmod(0o640)
    old_panel=xml/'xfce4-panel.xml'
    old_panel.write_text('<channel name="xfce4-panel" version="1.0"/>')
    launcher=config/'xfce4/panel/launcher-21/volume.desktop'
    launcher.parent.mkdir(parents=True)
    launcher.write_text('My existing launcher')
    data.mkdir()
    unrelated=data/'untouched.txt'
    unrelated.write_text('unrelated user data')
    first=files()
    run('preview')
    assert first==files() and not state.exists()
    run('install','--components','strip',error='requires panel')
    run('install',fail='platinum/top.xml')
    assert first==files()
    print('PASS preview, invalid dependency and partial copy rollback')
    run('install')
    installed=files()
    cursors=data/'icons/Platinum-Cursors'
    gtk4=data/'themes/Platinum4'
    assert not cursors.exists() and not gtk4.exists()
    assert '0 to copy' in run('install')
    assert installed==files()
    assert old_panel.read_text().endswith('/>')
    run('activate','--monitor','screen',fail='xfce4-panel.xml')
    assert installed==files()
    print('PASS idempotent copy and activation failure after multiple config writes')
    run('activate','--monitor','screen')
    assert ET.parse(original).find("property[@name='Keep']").get('value')=='true'
    assert 'Platinum' in original.read_text()
    assert str(data).replace('&','&amp;') in old_panel.read_text()
    assert 'panel-2' in old_panel.read_text()
    assert (state/'platinum-theme/profile.json').exists()
    active=files()
    run('activate',error='already active')
    run('uninstall',error='Restore')
    assert active==files()
    run('restore',fail='xfce4-panel.xml')
    assert active==files()
    run('restore')
    assert installed==files()
    run('activate','--pattern','Graph',error='requires desktop and --monitor')
    run('activate','--accent','../bad',error='invalid choice')
    assert installed==files()
    run('activate','--monitor','DP-1','--scale','2','--pattern','graph','--accent','fern')
    assert 'Graph.png' in (xml/'xfce4-desktop.xml').read_text()
    assert 'Platinum-Fern' in original.read_text()
    print('PASS named pattern and accent, invalid values and absent monitor')
    assert 'Platinum-2x' in (xml/'xfwm4.xml').read_text()
    assert 'WindowScalingFactor' in original.read_text()
    assert 'monitorDP-1' in (xml/'xfce4-desktop.xml').read_text()
    run('restore')
    assert installed==files()
    run('uninstall',fail='platinum/top.xml')
    assert installed==files()
    print('PASS 2x, named monitor, partial restore and partial uninstall rollback')
    run('uninstall')
    assert files()==first
    print('PASS active guards, restore and uninstall, byte and mode comparison')
    run('install','--components','theme')
    assert (data/'applications/platinum-appearance.desktop').exists()
    assert not (data/'backgrounds/Platinum').exists()
    run('activate','--monitor','screen','--pattern','Slate',error='requires desktop')
    run('activate','--accent','Lagoon')
    assert 'Platinum-Lagoon' in original.read_text()
    run('restore')
    run('uninstall')
    assert first==files()
    run('install','--components','icons')
    run('activate','--accent','Plum',error='requires theme')
    assert not (data/'themes/Platinum').exists()
    run('activate')
    assert 'IconThemeName' in original.read_text() and 'FontName' not in original.read_text()
    run('restore')
    run('uninstall')
    assert first==files()
    print('PASS icons-only installation and rollback')
    run('install','--components','qt')
    assert (data/'platinum/qt/launch.py').exists() and not gtk4.exists()
    run('activate')
    assert not (state/'platinum-theme/profile.json').exists()
    run('uninstall')
    assert first==files()
    print('PASS isolated Qt install and removal without desktop activation')
    run('install','--components','gtk4')
    assert (gtk4/'gtk-4.0/gtk.css').is_file() and not cursors.exists()
    assert not (config/'gtk-4.0').exists()
    assert original.read_bytes()==first[original.relative_to(home)][0]
    run('uninstall')
    assert first==files()
    for scale in (1,2):
        run('install','--components','cursors')
        assert (cursors/'cursors/left_ptr').is_file() and not gtk4.exists()
        run('activate','--scale',str(scale))
        channel=ET.parse(original).find("property[@name='Gtk']")
        assert channel.find("property[@name='CursorThemeSize']").get('value')==str(scale*24)
        assert channel.find("property[@name='CursorThemeName']").get('value')=='Platinum-Cursors'
        assert not (xml/'xfwm4.xml').exists()
        run('restore')
        run('uninstall')
        assert first==files()
    print('PASS optional GTK 4 isolation, cursor-only activation at both scales and restoration')
    icon=data/'icons/Platinum/index.theme'
    icon.parent.mkdir(parents=True)
    icon.write_text('user theme')
    run('install',error='Conflict')
    assert icon.read_text()=='user theme'
    icon.unlink()
    icon.symlink_to(unrelated)
    run('install',error='symbolic link')
    assert unrelated.read_text()=='unrelated user data'
    icon.unlink()
    print('PASS existing assets and symlinks refused')
    run('install')
    run('activate')
    old_panel.write_text('new panel changes')
    icon.write_text('custom icons')
    assert 'Conflict' in run('restore')
    assert next(state.rglob('xfce4-panel.xml')).read_text()=='new panel changes'
    assert 'preserving edited file' in run('uninstall')
    assert icon.read_text()=='custom icons'
    assert all(files()[p]==s for p,s in first.items())
    print('PASS changed settings archived, modified icon preserved, unrelated data intact')
