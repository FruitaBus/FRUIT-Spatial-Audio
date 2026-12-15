from pathlib import Path
import importlib.util, json, shutil, subprocess
port=Path('mac-tools/port-source').resolve()
spec=importlib.util.spec_from_file_location('libraries',port/'scripts/bundle-libraries.py')
libs=importlib.util.module_from_spec(spec)
spec.loader.exec_module(libs)
stage=Path('mac-install').resolve()
contents=stage/'Contents'
resources=contents/'Resources'
resources.mkdir(parents=True)
exe=contents/'MacOS/spring'
exe.parent.mkdir()
frameworks=contents/'Frameworks'
mesa=port/'build/mesa/lib'
roots=[(Path('mac-build/spring').resolve(),exe)]
for p in [mesa/'libEGL.1.dylib',mesa/'libvulkan_kosmickrisp.dylib',*mesa.glob('libgallium-*.dylib'),
          Path('/opt/homebrew/opt/sdl3/lib/libSDL3.dylib'),Path('/opt/homebrew/opt/vulkan-loader/lib/libvulkan.1.dylib')]:
    roots.append((p,frameworks/p.name))
libs.bundle(roots,frameworks,'arm64')
(resources/'kosmickrisp_mesa_icd.aarch64.json').write_text(json.dumps({'file_format_version':'1.0.0','ICD':{'library_path':'../Frameworks/libvulkan_kosmickrisp.dylib','api_version':'1.3.0'}}))
shutil.copyfile(port/'app/fontconfig.conf',resources/'fontconfig.conf')
shutil.copytree('mac-build/base',stage/'engine/base')
shutil.copytree('engine-src/cont/fonts',stage/'engine/fonts')
shutil.copyfile('engine-src/LICENSE.html',stage/'Recoil-GPL.html')
subprocess.run(['codesign','--verify','--strict',exe],check=True)
subprocess.run([exe,'--version'],check=True,cwd=stage)
