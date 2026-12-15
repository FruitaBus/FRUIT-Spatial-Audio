"""Build inputs and packages for disposable CI checkouts."""
from pathlib import Path
import sys, shutil, subprocess, hashlib, tempfile, zipfile, os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import prepare
upstream='5d49e1a83fe72a4f52e5923cd3d9c5e5b7118ad6'
names={'linux':'Linux-x64','windows':'Windows-x64','mac':'macOS-arm64'}
def patch(tree,platform):
    expected=prepare.pin if platform=='mac' else upstream
    git=['git','-C',str(tree)]
    if subprocess.check_output(git+['rev-parse','HEAD'],text=True).strip()!=expected:
        raise ValueError('Wrong engine revision')
    if subprocess.check_output(git+['status','--porcelain']):
        raise ValueError('Use a clean disposable engine clone')
    dest=tree/'rts/Fruit090'
    if dest.exists(): raise ValueError('Already patched')
    subprocess.run(git+['apply','--check',root/'recoil.patch'],check=True)
    dest.mkdir()
    for name in ['Binding.h','Mixer.h','Scene.h']:
        shutil.copyfile(root/'native'/name,dest/name)
    prepare.write_bank(dest/'Bank.h')
    subprocess.run(git+['apply',root/'recoil.patch'],check=True)

def widget(out):
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('modinfo.lua','''return {
 name="FRUIT Spatial Audio", shortName="FRUITSA", version="v0.2.0",
 game="Zero-K", shortGame="ZK", modtype=1,
 description="FRUIT Industries solo audio test", depend={"Zero-K v1.14.12.5"},
}
''')
        z.write(root/'machinery.lua','LuaUI/Widgets/snd_fruit_machines.lua')
        z.write(root/'LICENSE','LICENSE.txt')

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def package(platform,install,out):
    name='FRUIT-Audio-'+names[platform]
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as d:
        folder=Path(d)/name
        folder.mkdir()
        runtime=folder/'engine'
        if platform=='mac':
            shutil.copytree(install,folder,dirs_exist_ok=True)
            exe=folder/'Contents/MacOS/spring'
        else:
            shutil.copytree(install,runtime,ignore=shutil.ignore_patterns('*.dbg','*.debug','*.pdb'))
            exe=runtime/('spring.exe' if platform=='windows' else 'spring')
        if not (runtime/'base').is_dir(): raise ValueError('Missing engine base')
        binary=exe.read_bytes()
        if any(token not in binary for token in (b'FruitScene090',b'native slots')):
            raise ValueError('Missing audio hooks')
        if platform=='windows':
            script=folder/'Play.cmd'
            script.write_bytes((root/'distribution/Play.cmd').read_text().replace('\n','\r\n').encode())
        else:
            script=folder/('Play.sh' if platform=='linux' else 'Play.command')
            shutil.copyfile(root/'distribution/Play.sh',script)
            script.chmod(0o755)
            exe.chmod(0o755)
        widget(runtime/'games/FRUIT-Spatial-Audio-v0.2.0.sdz')
        for file in ('LICENSE','DESIGN.md','distribution/START.txt'):
            shutil.copyfile(root/file,folder/Path(file).name)
        (folder/'BUILD.txt').write_text('Audio '+os.getenv('GITHUB_SHA','local')+'\nRecoil '+(prepare.pin if platform=='mac' else upstream)+'\nhttps://github.com/FruitaBus/FRUIT-Spatial-Audio\n')
        (folder/'SHA256SUMS').write_text(''.join(digest(p)+'  '+p.relative_to(folder).as_posix()+'\n' for p in sorted(folder.rglob('*')) if p.is_file()))
        fmt='gztar' if platform=='linux' else 'zip'
        archive=Path(shutil.make_archive(str(out/name),fmt,d,name))
        (out/(archive.name+'.sha256')).write_text(digest(archive)+'  '+archive.name+'\n')
        return archive
if __name__=='__main__':
    cmd,target,path=sys.argv[1:]
    if target not in names: raise ValueError(target)
    if cmd=='patch': patch(Path(path).resolve(),target)
    elif cmd=='package': print(package(target,Path(path).resolve(),root/'dist'))
    else: raise ValueError(cmd)
