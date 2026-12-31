"""Exercise release refusal paths without modifying any real tag or archive."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as work:
    temp = Path(work)
    (temp/'tools').mkdir()
    for file in ('tools/release.py','tools/qualify.py','tools/thunar_gate.py','tools/tag.py','VERSION'):
        shutil.copyfile(root/file,temp/file)
    def git(*args):
        subprocess.run(['git','-c','user.email=test@localhost','-c','user.name=Test',
                        *args],cwd=temp,check=True,capture_output=True)
    git('init','-q')
    git('add','.')
    git('commit','-qm','fixture')
    git('tag','v'+(temp/'VERSION').read_text().strip())
    for args, expected in [(['tools/release.py'],'immutable'),
                           (['tools/qualify.py'],'smoke.txt'),
                           (['-O','tools/tag.py'],'enabled assertions')]:
        result = subprocess.run([sys.executable,"-B",*args],cwd=temp,capture_output=True,text=True)
        if not result.returncode or expected not in result.stderr:
            raise ValueError(result)
    assert not (temp/'dist').exists()
    print('PASS immutable tag, missing evidence and optimized interpreter rejected')

    gate = runpy.run_path(str(temp/'tools/thunar_gate.py'))
    required = ('Go remains open across a live panel clock resize',
                'focus change dismisses commands from the previous window')
    commands = gate['COMMANDS'] + required
    for target in gate['TARGETS']:
        (temp/f'thunar-{target}.txt').write_text(''.join(f'PASS Thunar {s}\n' for s in commands))
    assert len(list(gate['verify'](temp))) == 4
    for missing in required:
        (temp/'thunar-arch.txt').write_text(''.join(
            f'PASS Thunar {s}\n' for s in commands if s != missing))
        try:
            list(gate['verify'](temp, version='1.0.0-rc.14'))
        except ValueError as exc:
            assert 'arch:' in str(exc) and missing in str(exc)
        else:
            raise AssertionError(f'Accepted missing Thunar test: {missing}')
    print('PASS Thunar clock resize and focus checks required on every target')

# Check the first stable version independently of ordinary candidate qualification.
check = runpy.run_path(str(root/'tools/tag.py'))['check_first_stable']
with tempfile.TemporaryDirectory() as work:
    temp = Path(work)
    evidence = temp/'docs/evidence'
    evidence.mkdir(parents=True)
    tags = ['v0.9.0', *sorted(f'v1.0.0-rc.{n}' for n in range(1,11)), 'v1.0.0-rc.9-pkg.2']
    checklist = temp/'CHECKLIST.md'
    goals = ['G81','G82','G83']
    complete = '\n'.join(f'- [x] [{goal} · fixture]' for goal in goals)
    for goal in goals:
        (evidence/f'{goal}.md').write_text('Reviewed v1.0.0-rc.10')
    def rejected(reason):
        try:
            check(temp, tags)
        except ValueError as error:
            if reason in str(error):
                return
            raise
        raise AssertionError(f'Unexpected acceptance for {reason}')
    tags.remove('v1.0.0-rc.2')
    rejected('Incomplete candidate tag history')
    tags.insert(1,'v1.0.0-rc.2')
    for goal in goals:
        checklist.write_text(complete.replace(f'[x] [{goal}',f'[ ] [{goal}'))
        rejected(goal)
    checklist.write_text(complete)
    rejected('accepted candidate')
    (evidence/'G83.md').write_text('Accepted candidate · v1.0.0-rc.10\n')
    (evidence/'G81.md').write_text('Reviewed v1.0.0-rc.9')
    rejected('G81')
    (evidence/'G81.md').write_text('Reviewed v1.0.0-rc.10')
    versions = {tag[1:]:{} for tag in tags[:-1]}
    for version in versions:
        (temp/'migrations.json').write_text(json.dumps({k:v for k,v in versions.items() if k!=version}))
        rejected('Missing migration snapshots: '+version)
    (temp/'migrations.json').write_text(json.dumps(versions))
    check(temp,tags)
    print('PASS first stable tag rejects open gates, stale evidence and omitted upgrades')
