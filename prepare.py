"""Generate a local sound bank or stage a new isolated Recoil tree."""
from pathlib import Path
import argparse, array, sys, shutil, subprocess, tempfile
here=Path(__file__).resolve().parent
pin='4a8a8621190bc77146e41bcf9fe1aba8890ff3fe'
def write_bank(dst):
    buf=array.array('h')
    buf.frombytes((here/'native/loops.pcm').read_bytes())
    if sys.byteorder!='little':buf.byteswap()
    if len(buf)!=6*44100: raise ValueError("Invalid bank size")
    with dst.open('w') as f:
        f.write('#pragma once\nnamespace Fruit {static const short pcm[6][44100]={\n')
        for j in range(6):
            f.write('{\n')
            for i in range(0,44100,100):
                start=j*44100+i
                f.write(','.join(map(str,buf[start:start+100]))+',\n')
            f.write('},\n')
        f.write('};}\n')

def stage(source,output):
    if source in output.parents or output.exists() or output.is_symlink():
        raise SystemExit("Choose a new directory outside the source tree")
    def git(*args):
        return subprocess.check_output(['git','-C',str(source),*args],text=True).strip()
    if git('rev-parse','HEAD')!=pin or git('status','--porcelain','--untracked-files=no'):
        raise SystemExit("Use a clean checkout of "+pin)
    if any(line.startswith(("-", "+", "U")) for line in git('submodule','status','--recursive').splitlines()):
        raise SystemExit("Initialize and pin submodules first")
    patch=here/'recoil.patch'
    git('apply','--check',str(patch))
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        tree=Path(temp)/'engine'
        shutil.copytree(source,tree,ignore=shutil.ignore_patterns('.git'),symlinks=True)
        subprocess.run(['git','apply',str(patch)],cwd=tree,check=True)
        dest=tree/'rts/Fruit090'
        dest.mkdir()
        for h in ['Binding.h','Scene.h','Mixer.h']:
            shutil.copyfile(here/'native'/h,dest/h)
        write_bank(dest/'Bank.h')
        tree.rename(output)
    print('Staged',output)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('paths',nargs='*',help='Recoil checkout and new output path')
    args=parser.parse_args()
    if len(args.paths)==2: stage(*(Path(p).resolve() for p in args.paths))
    elif not args.paths:
        (here/'build').mkdir(exist_ok=True)
        write_bank(here/'build/Bank.h')
    else: parser.error('Pass both paths or neither')
