"""Build the Xfce and Thunar modules and install them in package trees."""
from pathlib import Path
import platform
import shutil
import subprocess

SOURCES = Path(__file__).resolve().parents[1]/'native'
ARCH = platform.machine()
DEB_ARCH = {'x86_64': 'amd64', 'aarch64': 'arm64'}


def libdir(kind):
    if ARCH not in DEB_ARCH:
        raise ValueError(f'Unsupported native build architecture: {ARCH}')
    return {'deb': f'lib/{ARCH}-linux-gnu', 'rpm': 'lib64', 'pkg.tar.zst': 'lib'}[kind]


def build(output):
    output.mkdir(parents=True)
    subprocess.run(['make', '-C', SOURCES/'panel', 'install',
                    f'BUILD={output/"build"}', f'DESTDIR={output}',
                    'PREFIX=/usr', 'LIBDIR=/usr/lib',
                    'CFLAGS=-O2 -g0', 'LDFLAGS=-Wl,-z,defs'], check=True)
    bridge = output/'usr/lib/thunarx-3/libplatinum-thunar.so'
    bridge.parent.mkdir()
    flags = subprocess.check_output(
        ['pkg-config', '--cflags', '--libs', 'gtk+-3.0', 'gio-2.0', 'gmodule-2.0'],
        text=True).split()
    subprocess.run(['cc', '-O2', '-g0', '-fPIC', '-shared', '-Wall', '-Wextra', '-Werror',
                    '-Wl,-z,defs', '-o', bridge, SOURCES/'thunar/menu.c', *flags], check=True)


def install(compiled, tree, kind):
    shutil.copytree(compiled/'usr/lib', tree/'usr'/libdir(kind), dirs_exist_ok=True)
    shutil.copytree(compiled/'usr/share', tree/'usr/share', dirs_exist_ok=True)


def remove(tree, kind):
    for name in ('thunarx-3', 'xfce4'):
        shutil.rmtree(tree/'usr'/libdir(kind)/name)
    shutil.rmtree(tree/'usr/share/xfce4')
