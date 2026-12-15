"""FRUIT Spatial Audio • standalone solo launcher. No network calls."""
import hashlib, json, os, platform, re, subprocess, sys, threading, queue
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

VERSION='0.2.1'
GAME='Zero-K v1.14.12.5'
MOD='FRUIT Spatial Audio v0.2.0'
MAC=sys.platform=='darwin'
WIN=sys.platform=='win32'
HOME=Path.home()
SUPPORT=HOME/'Library/Application Support'
if getattr(sys,'frozen',False):
    ROOT=Path(sys.executable).resolve().parent
    if MAC: ROOT=ROOT.parent/'Resources/Runtime'
else:
    ROOT=Path(__file__).resolve().parent
BASE=(Path(os.getenv('LOCALAPPDATA',HOME)) if WIN else SUPPORT if MAC else Path(os.getenv('XDG_DATA_HOME',HOME/'.local/share')))/'FRUIT Quickplay'/VERSION

def candidates(extra=()):
    """Only known locations and folders explicitly selected by the player."""
    common=[HOME/'Documents',HOME/'My Games',HOME/'Documents/My Games',HOME/'Games',
            HOME/'.local/share',SUPPORT,Path(os.getenv('APPDATA',HOME)),Path(os.getenv('LOCALAPPDATA',HOME))]
    steam=[HOME/'.steam/steam',HOME/'.local/share/Steam',SUPPORT/'Steam',
           HOME/'.var/app/com.valvesoftware.Steam/data/Steam']
    if WIN:
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k:
                steam.append(Path(winreg.QueryValueEx(k,'SteamPath')[0]))
        except OSError: pass
        steam += [Path(os.environ[k])/'Steam' for k in ('ProgramFiles','ProgramFiles(x86)') if k in os.environ]
    libraries=list(steam)
    for s in steam:
        try: v=(s/'steamapps/libraryfolders.vdf').read_text(errors='ignore')
        except OSError: continue
        for raw in re.findall(r'"path"\s+"([^"]+)"',v):
            lib=Path(raw.replace(chr(92)*2,chr(92)))
            if lib.is_absolute() and not str(lib).startswith(('//',chr(92)*2)): libraries.append(lib)
    for p in [*extra,*os.getenv('SPRING_DATADIR','').split(os.pathsep)]:
        yield Path(p)
    for k in ['ZKMACOS_DATA_DIR','ZEROK_DATA_DIR','SPRING_WRITEDIR']:
        if os.getenv(k): yield Path(os.environ[k])
    if MAC:
        yield HOME/'Downloads/Zero-K.app'
        dist=HOME/'Downloads/FRUIT-Sparkle-Development/port-source/dist'
        for name in ['fruit-playtest-090-R2','fruit-playtest-090','fruit-preview-078']:
            yield dist/name/'Zero-K.app'
    for p in libraries: yield p/'steamapps/common/Zero-K'
    for p in common:
        for name in ['Zero-K','ZeroK','Spring','FRUIT-090-Playtest']: yield p/name
    for p in [HOME/'.spring',HOME/'.config/spring',HOME/'Zero-K',HOME/'Spring',
              Path('/Applications/Zero-K.app'),HOME/'Applications/Zero-K.app']: yield p

def locate(extra=()):
    found=[]
    for p in candidates(extra):
        if not p.is_absolute() or p==ROOT or ROOT in p.parents: continue
        if p.name.lower() in ('maps','games','pool','packages'): p=p.parent
        for d in [p,p/'data',p/'Contents/Resources/data',p/'Zero-K.app/Contents/Resources/data']:
            if not d.is_dir() or not any((d/k).is_dir() for k in ('maps','games','packages','pool')): continue
            d=d.resolve()
            if os.pathsep not in str(d) and d not in found and d!=ROOT/'engine': found.append(d)
    return found

def inventory(text):
    games=set()
    maps=set()
    for block in text.split('archivedata = {')[1:]:
        block=block.split('\n\t\t\t},',1)[0]
        m=re.search(r'^\s*name\s*=\s*"([^"\r\n]+)"',block,re.M)
        typ=re.search(r'^\s*modtype\s*=\s*(\d+)',block,re.M)
        if not (m and typ): continue
        name=m[1]
        if any(c in name for c in ';{}[]\\') or not name.isprintable(): continue
        if typ[1]=='3': maps.add(name)
        if typ[1]=='1': games.add(name)
    return games,sorted(maps,key=str.casefold)

def session(root,base,paths):
    profile=base/'profile'
    profile.mkdir(parents=True,exist_ok=True)
    engine=root/'engine'
    exe=root/'Contents/MacOS/spring' if MAC else engine/('spring.exe' if WIN else 'spring')
    if not exe.is_file(): raise RuntimeError('Keep Play FRUIT beside the engine folder. Extract the entire download again.')
    if any(os.pathsep in str(p) for p in [engine,profile]): raise RuntimeError('Move the extracted folder to a simpler path.')
    env=os.environ.copy()
    if 'LD_LIBRARY_PATH_ORIG' in env: env['LD_LIBRARY_PATH']=env['LD_LIBRARY_PATH_ORIG']
    elif getattr(sys,'frozen',False): env.pop('LD_LIBRARY_PATH',None)
    env.update(SPRING_DATADIR=os.pathsep.join(map(str,[engine,*paths])),SPRING_ISOLATED=str(profile),
               SPRING_WRITEDIR=str(profile),XDG_CACHE_HOME=str(profile/'cache'))
    if MAC:
        res=root/'Contents/Resources'
        driver=str(res/'kosmickrisp_mesa_icd.aarch64.json')
        env.update(VK_DRIVER_FILES=driver,VK_ICD_FILENAMES=driver,GALLIUM_DRIVER='zink',FONTCONFIG_FILE=str(res/'fontconfig.conf'))
    cmd=[str(exe),'--only-local','--isolation','--isolation-dir='+str(profile),'--write-dir='+str(profile),
         '--config='+str(profile/'springsettings.cfg')]
    return cmd,dict(cwd=profile,env=env,creationflags=subprocess.CREATE_NO_WINDOW if WIN else 0)

def scan(root,base,paths):
    cmd,opts=session(root,base,paths)
    with (base/'scan.log').open('wb') as f:
        result=subprocess.run(cmd+['--calc-checksum=Spring content v1'],stdout=f,stderr=subprocess.STDOUT,timeout=180,**opts)
    if result.returncode:
        log=(base/'scan.log').read_text(errors='replace')
        if 'shared libraries' in log:
            raise RuntimeError('Missing Linux libraries. See START.txt for the install command.')
        raise RuntimeError('Engine scan failed. Check START.txt and try a fresh extraction.')
    cache=opts['cwd']/'cache/ArchiveCache22.lua'
    if not cache.exists(): raise RuntimeError('No game index was created. Check the folder permissions.')
    return inventory(cache.read_text(encoding='utf-8',errors='replace'))

def startargs(opts,title,ai):
    if not title or not title.isprintable() or any(c in title for c in ';{}[]"\\'): raise ValueError('Invalid map title')
    if not ai: return ['--game='+MOD,'--map='+title]
    script=opts['cwd']/'solo.txt'
    script.write_text(f"""[GAME]
{{
  GameType={MOD};
  MapName={title};
  IsHost=1;
  MyPlayerName=Player;
  StartPosType=0;
  [PLAYER0]{{Name=Player;Team=0;Spectator=0;}}
  [AI0]{{Name=Opponent;ShortName=CAI;Team=1;Host=0;}}
  [TEAM0]{{TeamLeader=0;AllyTeam=0;RGBColor=0.2 0.9 0.5;}}
  [TEAM1]{{TeamLeader=0;AllyTeam=1;RGBColor=1 0.35 0.2;}}
  [ALLYTEAM0]{{NumAllies=0;}}
  [ALLYTEAM1]{{NumAllies=0;}}
}}
""",encoding='utf-8')
    return [str(script)]

def readiness(games,maps):
    if MOD not in games: return 'Audio files missing. Extract the entire download again.'
    if GAME not in games:
        found=sorted(n for n in games if n.startswith('Zero-K v'))
        return ('Found '+found[-1]+'. ' if found else '')+'Add a folder containing '+GAME+'.'
    if not maps: return 'No maps yet. Download a map in Zero-K, then rescan.'
    return ''

def report(games,maps,paths,last,ai):
    # Only allowlisted fields. No machine name, account, map names, paths or raw logs.
    return '\n'.join(['FRUIT Quickplay '+VERSION,platform.system()+' '+platform.release()+' '+platform.machine(),
        'Engine 2026.11.08',GAME+' detected: '+str(GAME in games),'Audio widget package detected: '+str(MOD in games),
        'Data folders: '+str(len(paths)),'Maps: '+str(len(maps)),'AI selected: '+str(ai),'Last result: '+last])

def main(test_folder=None):
    BASE.mkdir(parents=True,exist_ok=True)
    prefs=BASE/'preferences.json'
    try: saved=json.loads(prefs.read_text())
    except (OSError,ValueError): saved={}
    extra=saved.get('folders',[])
    ui=tk.Tk()
    ui.title('FRUIT  /  Spatial Audio')
    bg='#10191f'; mint='#74eacb'; fg='#f1f7fa'; muted='#aec2cc'
    ui.configure(bg=bg)
    ui.minsize(570,410)
    ui.columnconfigure(0,weight=1)
    style=ttk.Style()
    style.theme_use('clam')
    style.configure('TButton',background='#25363f',foreground=fg,padding=9,borderwidth=0)
    style.map('TButton',background=[('active','#35525e')],foreground=[('disabled','#82959d')])
    style.configure('Play.TButton',background=mint,foreground=bg,font=('Helvetica',13,'bold'),padding=13)
    style.map('Play.TButton',background=[('disabled','#24323a'),('active','#99ffe1')])
    style.configure('TCombobox',padding=9)
    panel=tk.Frame(ui,bg=bg)
    panel.grid(sticky='ew',padx=28,pady=22)
    panel.columnconfigure(0,weight=1)
    def label(row,text,size,color,**kwargs):
        l=tk.Label(panel,bg=bg,fg=color,text=text,font=('Helvetica',size),anchor='w',justify='left',**kwargs)
        l.grid(row=row,column=0,sticky='ew',pady=4)
        return l
    label(0,'FRUIT INDUSTRIES     /     SOLO TEST     •     0.2.1',10,mint)
    label(1,'Spatial Audio',24,fg)
    status=label(2,'Looking for Zero-K…',11,muted,wraplength=490,height=2)
    label(3,'Battlefield',11,fg)
    choice=ttk.Combobox(panel,state='readonly',font=('Helvetica',12))
    choice.grid(row=4,column=0,sticky='ew',pady=5)
    ai=tk.BooleanVar(value=False)
    opponent=tk.Checkbutton(panel,text='Add a CAI opponent   (experimental)',variable=ai,fg=fg,bg=bg,
            activebackground=bg,activeforeground=mint,selectcolor='#273b47',highlightthickness=0)
    opponent.grid(row=5,column=0,sticky='w',pady=8)
    buttons=tk.Frame(panel,bg=bg)
    buttons.grid(row=7,column=0,sticky='ew',pady=(15,3))
    state=dict(games=set(),maps=[],paths=[],last='No scan',busy=False)
    events=queue.Queue()
    def save():
        prefs.write_text(json.dumps(dict(folders=extra,map=choice.get())),encoding='utf-8')
    def busy(value):
        state['busy']=value
        for b in [browse,refresh,opponent]: b.configure(state='disabled' if value else 'normal')
        choice.configure(state='disabled' if value else 'readonly')
        play.configure(state='disabled' if value or readiness(state['games'],state['maps']) else 'normal')
    def task(fn):
        def run():
            try: events.put(fn())
            except Exception as e: events.put(('error',str(e) if isinstance(e,RuntimeError) else 'Check permissions and try again. '+type(e).__name__))
        threading.Thread(target=run,daemon=True).start()
    def rescan():
        busy(True)
        status.config(text='Checking local game content…',fg=muted)
        def work():
            paths=locate(extra) if test_folder is None else [test_folder]
            return ('scan',paths,*scan(ROOT,BASE,paths))
        task(work)
    def add():
        path=filedialog.askdirectory(title='Choose the trusted Zero-K folder containing maps or games')
        if path:
            if path not in extra: extra.insert(0,path)
            save()
            rescan()
    def start():
        title=choice.get()
        if title not in state['maps'] or readiness(state['games'],state['maps']): return
        save()
        busy(True)
        use_ai=ai.get()
        status.config(text='Starting Zero-K…  Return here when the match ends.',fg=mint)
        def work():
            cmd,opts=session(ROOT,BASE,state['paths'])
            with (BASE/'game.log').open('wb') as stream:
                r=subprocess.run(cmd+startargs(opts,title,use_ai),stdout=stream,stderr=subprocess.STDOUT,**opts)
            return ('exit',r.returncode)
        task(work)
    def copy():
        ui.clipboard_clear()
        ui.clipboard_append(report(state['games'],state['maps'],state['paths'],state['last'],ai.get()))
        diag.config(text='Copied ✓')
        ui.after(2000,lambda:diag.config(text='Copy diagnostics'))
    def poll():
        if not events.empty():
            event,*data=events.get()
            if event=='scan':
                paths,games,maps=data
                state.update(paths=paths,games=games,maps=maps)
                choice['values']=maps
                choice.set(next((x for x in [choice.get(),saved.get('map'),'TitanDuel 2.2'] if x in maps),maps[0] if maps else ''))
                issue=readiness(games,maps)
                state['last']='Content incomplete' if issue else 'Ready'
                status.config(text=issue or f'{GAME}   •   {len(maps)} installed maps',fg='#ffcb80' if issue else mint)
            elif event=='error':
                state['last']='Launcher error'
                state['games']=set()
                status.config(text=data[0],fg='#ffcb80')
            else:
                state['last']='Engine exit '+str(data[0])
                status.config(text='Session ended. Choose another map or play again.' if not data[0] else 'Game closed with an error. Try sandbox mode or another map.',fg=muted)
            busy(False)
        ui.after(130,poll)
    play=ttk.Button(panel,text='Play',command=start,style='Play.TButton')
    play.grid(row=6,column=0,sticky='ew')
    browse=ttk.Button(buttons,text='Add game folder…',command=add)
    refresh=ttk.Button(buttons,text='Rescan',command=rescan)
    diag=ttk.Button(buttons,text='Copy diagnostics',command=copy)
    browse.pack(side='left')
    refresh.pack(side='left',padx=8)
    diag.pack(side='right')
    label(8,'Local only   •   Your normal Zero-K profile stays separate.',10,muted)
    ui.protocol('WM_DELETE_WINDOW',lambda:ui.bell() if state['busy'] else ui.destroy())
    rescan()
    poll()
    if test_folder is not None:
        def check_ui():
            if state['busy']:
                ui.after(150,check_ui)
                return
            passed.append(state['last']=='Ready' and choice.get()=='Frost 2.0' and not play.instate(['disabled']))
            ui.destroy()
        passed=[]
        ui.after(200,check_ui)
    ui.mainloop()
    if test_folder is not None and passed!=[True]:
        raise RuntimeError('GUI did not reach Ready')

if __name__=='__main__':
    if WIN and getattr(sys,'frozen',False):
        import ctypes
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    if sys.argv[1:]==['--self-test']:
        import tempfile, zipfile
        with tempfile.TemporaryDirectory(prefix='FRUIT test ') as td:
            tmp=Path(td)
            data=tmp/'Zero-K'
            for d in ('games','maps'): (data/d).mkdir(parents=True)
            with zipfile.ZipFile(data/'games/test.sdz','w') as f:
                f.writestr('modinfo.lua','return {name="Zero-K",version="v1.14.12.5",modtype=1}')
            with zipfile.ZipFile(data/'maps/snow.sdz','w') as f:
                f.writestr('maps/Frost.smf',bytes(512))
                f.writestr('mapinfo.lua','return {name="Frost",version="2.0",mapfile="maps/Frost.smf"}')
            assert data.resolve() in locate([data])
            games,maps=scan(ROOT,tmp,[data])
            assert not readiness(games,maps) and 'Frost 2.0' in maps, (games,maps)
            assert readiness({MOD},maps) and readiness(games,[])
            _,opts=session(ROOT,tmp,[data])
            assert startargs(opts,'Frost 2.0',False)[1]=='--map=Frost 2.0'
            assert 'ShortName=CAI' in Path(startargs(opts,'Frost 2.0',True)[0]).read_text()
            assert str(data) not in report(games,maps,[data],'Ready',False)
            BASE=tmp
            main(data)
    else: main()
