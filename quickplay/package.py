"""Wrap the tested 0.2.0 engines. Execute from the repository root."""
import os, sys, subprocess, shutil, tarfile, hashlib, zipfile
from pathlib import Path
target=os.environ['TARGET']
mac=target=='mac'
win=target=='windows'
source=Path('input')
side=next(source.glob('*.sha256'))
archive=side.with_suffix('')
def sha(f):
    with f.open('rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()
assert sha(archive)==side.read_text().split()[0]
if target=='linux':
    with tarfile.open(archive) as tar: tar.extractall('payload',filter='data')
else:
    with zipfile.ZipFile(archive) as z: z.extractall('payload')
payload=next(Path('payload').iterdir())
for line in (payload/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    assert sha(payload/name)==digest, name
assert '5fe2a132f55e72448de063911ef4311ad6f0d22d' in (payload/'BUILD.txt').read_text()
for f in ('START.txt','Play.cmd','Play.sh','Play.command','SHA256SUMS'):
    (payload/f).unlink(missing_ok=True)
subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed',
                '--name','Play FRUIT','--distpath','gui','--workpath','gui-build','quickplay/launch.py'],check=True)
tag={'linux':'Linux-x64','mac':'Mac-arm64','windows':'Windows-x64'}[target]
name='FRUIT-Quickplay-0.2.1-'+tag
out=Path('package')/name
out.mkdir(parents=True)
if mac:
    app=out/'Play FRUIT.app'
    shutil.move('gui/Play FRUIT.app',app)
    rt=app/'Contents/Resources/Runtime'
    shutil.move(payload,rt)
    (rt/'Contents/MacOS/spring').chmod(0o755)
    subprocess.run(['codesign','--force','--deep','--sign','-',app],check=True)
    subprocess.run(['codesign','--verify','--deep','--strict',app],check=True)
    exe=app/'Contents/MacOS/Play FRUIT'
else:
    shutil.copytree('gui/Play FRUIT',out,dirs_exist_ok=True,symlinks=True)
    for p in payload.iterdir(): shutil.move(p,out/p.name)
    exe=out/('Play FRUIT.exe' if win else 'Play FRUIT')
shutil.copy2('quickplay/START.txt',out)
shutil.copytree('quickplay',out/'source',ignore=shutil.ignore_patterns('__pycache__'))
(out/'source/BUILD-ID.txt').write_text(os.getenv('GITHUB_SHA','local'))
Path('ready').mkdir()
if mac:
    subprocess.run(['ditto','-c','-k','--keepParent',out,'ready/'+name+'.zip'],check=True)
    subprocess.run(['ditto','-x','-k','ready/'+name+'.zip','unpacked'],check=True)
else:
    compressed=shutil.make_archive('ready/'+name,'zip' if win else 'gztar','package',name)
    shutil.unpack_archive(compressed,'unpacked')
test=Path('unpacked')/name/exe.relative_to(out)
print('Checking extracted app',test,flush=True)
subprocess.run([str(test.resolve()),'--self-test'],timeout=70,check=True)
print('Frozen launcher, real Recoil scan, sample game and map, sandbox and AI configuration, diagnostics and Tk passed.')
