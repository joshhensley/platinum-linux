#!/usr/bin/env python3
"""Run startup acceptance checks on a prepared disposable Debian Xfce VM."""
import argparse
import json
from pathlib import Path
import re
import shlex
import socket
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]


class Guest:
    def __init__(self, options):
        self.options = options
        self.ssh = ['ssh', '-oBatchMode=yes', '-oConnectTimeout=3',
                    '-oStrictHostKeyChecking=accept-new',
                    f'-oUserKnownHostsFile={options.output/"known_hosts"}',
                    '-i', str(options.key), '-p', str(options.port), 'tester@127.0.0.1']
        self.socket = socket.socket(socket.AF_UNIX)
        self.socket.settimeout(12)
        self.socket.connect(str(options.qmp))
        self.stream = self.socket.makefile('rwb')
        if 'QMP' not in json.loads(self.stream.readline()):
            raise RuntimeError('Expected the QEMU monitor')
        self.command('qmp_capabilities')

    def command(self, method, **parameters):
        self.stream.write(json.dumps({'execute':method,'arguments':parameters}).encode()+b'\n')
        self.stream.flush()
        while line := self.stream.readline():
            response = json.loads(line)
            if 'return' in response:
                return response['return']
            if 'error' in response:
                raise RuntimeError(response['error'])
        raise RuntimeError('QEMU monitor disconnected')

    def run(self, command, check=True, data=None, timeout=180):
        return subprocess.run([*self.ssh, command],input=data,stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE,check=check,timeout=timeout)

    def output(self, command):
        return self.run(command).stdout.decode().strip()

    def wait(self, predicate, seconds, message):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            if predicate():
                return
            time.sleep(.4)
        raise RuntimeError(message)

    def capture(self, name):
        path = self.options.output/(name+'.ppm')
        self.command('screendump',filename=str(path.resolve()))
        raw=path.read_bytes()
        header=re.match(rb'P6\s+\d+\s+\d+\s+255\s',raw)
        if not header:
            raise RuntimeError('Unexpected QEMU screenshot format')
        return raw[header.end():]

    def display_matches(self, name, colors):
        pixels=self.capture(name)
        return all(pixels.count(color)>count for color,count in colors)

    def send(self, key):
        self.command('send-key',keys=[{'type':'qcode','data':key}],**{'hold-time':70})
        time.sleep(.24)

    def type_text(self, text):
        if not re.fullmatch('[a-z0-9]+',text):
            raise ValueError('The VM fixture expects lowercase letters and numbers')
        for char in text:
            self.send(char)

    def boot_id(self):
        reply = self.run('cat /proc/sys/kernel/random/boot_id', check=False, timeout=8)
        return reply.stdout.strip() if reply.returncode == 0 else b''

    def reboot(self):
        before = self.boot_id()
        if not before:
            raise RuntimeError('Guest is unavailable before reboot')
        self.run('sudo systemctl reboot --no-block',check=False)
        return before

    def await_boot(self, before):
        self.wait(lambda: (boot := self.boot_id()) and boot != before,240,
                  'Guest did not finish rebooting')
        self.wait(lambda: self.run('systemctl is-active lightdm',check=False).returncode==0,45,
                  'LightDM did not start after reboot')

    def start_fixture(self):
        # Require the fixture to explicitly opt in before sending privileged commands.
        self.run('test -e /var/lib/platinum-vm-ready && test "$(systemd-detect-virt)" = qemu')
        self.run('mkdir -p "$HOME/startup"')
        for name in ('setup.py','login.png','platinum.plymouth','watermark.png'):
            self.run(f'cat > "$HOME/startup/{name}"', data=(ROOT/'extras/startup'/name).read_bytes())
        self.run('test -f /usr/share/themes/Platinum/gtk-3.0/gtk.css')

    def setup(self, action, component, check=True):
        return self.run(f'sudo python3 "$HOME/startup/setup.py" {action} {component}',check=check)

    def checksum_or_absent(self, path):
        safe=shlex.quote(path)
        return self.output(f'if sudo test -f {safe}; then sudo sha256sum {safe}; else echo absent; fi')


LOGIN_COLORS = [(bytes.fromhex('686989'),5000),(bytes.fromhex('d8d8e8'),100)]
BOOT_COLORS = [(bytes.fromhex('4e506e'),9000),(bytes.fromhex('d9dae9'),100)]


def login(guest):
    config='/etc/lightdm/lightdm-gtk-greeter.conf'
    before=guest.checksum_or_absent(config)
    guest.run('sudo systemctl restart lightdm')
    guest.capture('login-stock')
    guest.setup('apply','login')
    try:
        guest.run('sudo systemctl restart lightdm')
        guest.wait(lambda: guest.display_matches('login-themed', LOGIN_COLORS),45,
                   'Platinum backdrop was not displayed by LightDM')
        print('PASS LightDM displayed the Platinum backdrop', flush=True)
        password = guest.options.password.read_text().strip()
        wrong = 'invalidfixture' if password != 'invalidfixture' else 'invalidfixture2'
        guest.type_text('tester')
        guest.send('tab')
        guest.type_text(wrong)
        guest.send('ret')
        time.sleep(2)
        assert guest.run('pgrep -u tester -x xfce4-session',check=False).returncode != 0
        assert guest.display_matches('login-rejected', LOGIN_COLORS)
        print('PASS invalid fixture password left the graphical greeter active', flush=True)
        guest.type_text(password)
        guest.send('ret')
        guest.wait(lambda: guest.run('pgrep -u tester -x xfce4-session',check=False).returncode==0,
                   45,'LightDM did not start the Xfce user session')
        time.sleep(2)
        guest.capture('login-desktop')
        print('PASS graphical credentials reached an Xfce session', flush=True)
    finally:
        guest.setup('restore','login')
        guest.run('sudo systemctl restart lightdm')
    guest.wait(lambda: guest.run('pgrep -x lightdm-gtk-gre',check=False).returncode==0,40,
               'LightDM did not return to the stock greeter after rollback')
    assert guest.checksum_or_absent(config)==before
    guest.run('test ! -e /usr/share/platinum-startup/login.png')
    time.sleep(2)
    assert not guest.display_matches('login-restored', LOGIN_COLORS)
    guest.type_text('tester')
    guest.send('tab')
    # The stock GTK theme's PAM prompt replaces the first password field.
    time.sleep(2)
    guest.type_text(guest.options.password.read_text().strip())
    guest.send('ret')
    guest.wait(lambda: guest.run('pgrep -u tester -x xfce4-session',check=False).returncode==0,
               45,'Stock LightDM did not start Xfce after rollback')
    print('PASS stock greeter authenticated and started Xfce after rollback', flush=True)
    print('PASS rollback restored original greeter bytes and removed the Platinum backdrop')


def boot(guest):
    config='/etc/plymouth/plymouthd.conf'
    before=guest.checksum_or_absent(config)
    guest.setup('apply','boot')
    try:
        guest.run("sudo lsinitramfs /boot/initrd.img-$(uname -r) | grep -F /platinum/watermark.png")
        print('PASS packaged artwork is present in the active kernel initramfs', flush=True)
        previous=guest.reboot()
        guest.wait(lambda: guest.display_matches('boot-themed', BOOT_COLORS),100,
                   'The firmware-to-login boot did not show the Platinum splash')
        print('PASS VM reboot showed Platinum artwork through Plymouth', flush=True)
        guest.await_boot(previous)
    finally:
        guest.setup('restore','boot')
    assert guest.checksum_or_absent(config)==before
    guest.run("sudo test ! -e /usr/share/plymouth/themes/platinum && "
              "out=$(sudo lsinitramfs /boot/initrd.img-$(uname -r)) && "
              "! printf '%s\n' \"$out\" | grep -F /themes/platinum/")
    previous=guest.reboot()
    guest.await_boot(previous)
    print('PASS rollback restored the prior Plymouth selection and booted without Platinum assets')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('component',choices=('login','boot'))
    parser.add_argument('--port',type=int,required=True)
    parser.add_argument('--key',type=Path,required=True)
    parser.add_argument('--password',type=Path)
    parser.add_argument('--qmp',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    options=parser.parse_args()
    if options.component=='login' and not options.password:
        parser.error('the login fixture needs --password')
    options.output.mkdir(parents=True,exist_ok=True)
    guest=Guest(options)
    guest.start_fixture()
    (login if options.component=='login' else boot)(guest)


if __name__=='__main__':
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr.decode(errors='replace').strip() or str(error))
