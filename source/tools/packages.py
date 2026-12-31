"""Build three native packages offline from a verified release directory."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
from native_stage import stage, verify_templates
import native_modules
from authenticate import ROOT, process

META = ROOT/'packaging'


def build(version, downloads, out, rev):
    if downloads is None:
        from release import contents, build as archive
        with tempfile.TemporaryDirectory() as tmp:
            archive(Path(tmp)/f'Platinum-{version}.tar.gz', contents())
            return package(version, Path(tmp), out, rev, 'HEAD')
    process(version, downloads, tag=True)
    ref = verify_templates(version, rev)
    package(version, downloads, out, rev, ref+'^{commit}')


def package(version, downloads, out, rev, ref):
    if rev < 1:
        raise ValueError('Use a positive package revision')
    if out.exists():
        raise FileExistsError(out)
    epoch = subprocess.check_output(
        ['git','show','-s','--format=%ct',ref],cwd=ROOT,text=True).strip()
    env = dict(os.environ, SOURCE_DATE_EPOCH=epoch, TZ='UTC', LC_ALL='C.UTF-8',
               PACKAGER='not joshing. <1185292+joshhensley@users.noreply.github.com>')
    base = f'Platinum-{version}'
    native = version.replace('-rc.', '~rc.')
    arch = version.replace('-rc.', 'rc')
    with tempfile.TemporaryDirectory(prefix='platinum-packages-') as tmp:
        work = Path(tmp)
        tree = work/'tree'
        dest = work/base
        with tarfile.open(downloads/(base+'.tar.gz')) as tar:
            for member in tar:
                if not member.isfile() or not member.name.startswith(base+'/'):
                    raise ValueError(member.name)
            tar.extractall(work,filter='data')
        if (dest/'VERSION').read_text().strip()!=version:
            raise ValueError('Wrong core version')
        stage(dest,tree)
        modules = work/'modules'
        native_modules.build(modules)
        def run(*args):
            subprocess.run(args, cwd=work, env=env, check=True)
        def template(file, path, ver=native):
            path.write_text((META/file).read_text().replace('@VERSION@',ver).replace('@REV@',str(rev)).replace('@ARCH@',native_modules.ARCH)
                            .replace('@DEB_ARCH@',native_modules.DEB_ARCH[native_modules.ARCH]))

        run('desktop-file-validate',tree/'usr/share/applications/com.notjoshing.Platinum.desktop')
        run('appstreamcli','validate','--no-net',*tree.glob('usr/share/metainfo/*.xml'))
        native_modules.install(modules, tree, 'rpm')
        template('platinum.spec',work/'platinum.spec')
        run('rpmbuild','-bb','--define',f'_dbpath {work}/rpmdb','--define',f'_topdir {work}','--define','_buildhost platinum',
            '--define','use_source_date_epoch_as_buildtime 1','--define','build_mtime_policy clamp_to_source_date_epoch',
            '--define','_binary_payload w3.zstdio','platinum.spec')
        native_modules.remove(tree, 'rpm')
        native_modules.install(modules, tree, 'pkg.tar.zst')
        template('PKGBUILD',work/'PKGBUILD',arch)
        # Do not include the host's package inventory or personal paths in .BUILDINFO.
        run('bwrap','--unshare-all','--die-with-parent','--ro-bind','/usr','/usr',
            '--ro-bind','/etc','/etc','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
            '--symlink','usr/lib','/lib64','--dev','/dev','--proc','/proc','--tmpfs','/tmp',
            '--dir','/var/lib/pacman/local','--bind',work,'/build','--chdir','/build',
            '--setenv','HOME','/tmp','--setenv','PATH','/usr/bin',
            'makepkg','--nodeps','--nosign','--noconfirm')
        native_modules.remove(tree, 'pkg.tar.zst')
        native_modules.install(modules, tree, 'deb')
        (tree/'DEBIAN').mkdir()
        template('control',tree/'DEBIAN/control')
        deb = f'platinum_{native}-{rev}_{native_modules.DEB_ARCH[native_modules.ARCH]}.deb'
        if shutil.which('dpkg-deb'):
            run('dpkg-deb','--root-owner-group','-Zgzip','-z6','--build','tree',deb)
        else:
            run('podman','run','--rm','--pull=never','--network=none',
                '-v',f'{work}:/work:rw','-w','/work','localhost/platinum-test:debian',
                'env',f'SOURCE_DATE_EPOCH={epoch}','dpkg-deb','--root-owner-group',
                '-Zgzip','-z6','--build','tree',deb)
        rpm, = (work/'RPMS'/native_modules.ARCH).glob('*.rpm')
        pkg, = work.glob('*.pkg.tar.zst')
        out.mkdir(parents=True)
        for file in (work/deb,rpm,pkg):
            # Use GitHub-safe asset names. Native versions remain in package metadata.
            target = out/file.name.replace('~','-')
            shutil.copyfile(file,target)
            print(target.name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('downloads',type=Path,nargs='?',help='Signed downloads. Omit only for unsigned checkout previews.')
    parser.add_argument('out',type=Path)
    parser.add_argument('--version',default=(ROOT/'VERSION').read_text().strip())
    parser.add_argument('--revision',type=int,default=1)
    args=parser.parse_args()
    build(args.version,args.downloads.resolve() if args.downloads else None,args.out,args.revision)
