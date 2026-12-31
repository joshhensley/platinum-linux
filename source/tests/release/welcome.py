"""Verify the activated startup entry appears once and exits during a real login."""
from input_x11 import shot, wait
import subprocess
import re


def present():
    ids = subprocess.check_output(['xprop','-root','_NET_CLIENT_LIST'], text=True)
    for xid in re.findall('0x[0-9a-f]+', ids):
        title = subprocess.run(['xprop','-id',xid,'_NET_WM_NAME'],capture_output=True,text=True)
        if 'Welcome to Platinum' in title.stdout:
            return True
    return False


for _ in range(100):
    wait(.08)
    if present():
        shot('welcome')
        break
else:
    raise AssertionError('Missing welcome window')
wait(3)
assert not present()
print('PASS post-login artwork appeared and closed')
