"""Test layouts using inert fixtures, never claiming native playback."""
import tempfile, shutil, zipfile, subprocess
from pathlib import Path
from build import package, names
with tempfile.TemporaryDirectory(prefix='fruit check ') as temp:
    work=Path(temp)
    for target in names:
        src=work/target
        runtime=src/'engine' if target=='mac' else src
        (runtime/'base').mkdir(parents=True)
        (runtime/'base/game.sdz').write_text('fixture')
        exe=src/{'mac':'Contents/MacOS/spring','windows':'spring.exe','linux':'spring'}[target]
        exe.parent.mkdir(parents=True,exist_ok=True)
        exe.write_text('#!/bin/sh\n# FruitScene090 native slots\npwd > paths\nprintf "%s\\n" "$@" "$SPRING_DATADIR" >> paths\n')
        archive=package(target,src,work/'dist')
        shutil.unpack_archive(archive,work)
        player=work/('FRUIT-Audio-'+names[target])
        with zipfile.ZipFile(next((player/'engine/games').glob('*.sdz'))) as z:
            assert 'LuaUI/Widgets/snd_fruit_machines.lua' in z.namelist()
            assert z.testzip() is None
        if target=='linux':
            data=work/'Zero K'
            data.mkdir()
            subprocess.run(['bash',player/'Play.sh'],input=str(data)+'\n\n',text=True,check=True)
            log=(player/'profile/paths').read_text()
            assert '--map=TitanDuel 2.2' in log and str(data) in log and not list(data.iterdir())
            assert '--config='+str(player/'profile/springsettings.cfg') in log
        exe.write_text('stock')
        try: package(target,src,work/'bad')
        except ValueError: pass
        else: raise AssertionError('accepted unpatched engine')
        print(target,'layout PASS')
