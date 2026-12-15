# FRUIT Spatial Audio

**Experimental developer preview · Recoil / Zero-K · solo skirmishes**

[Watch the 20-second stereo demo](FRUIT-Spatial-Audio.mp4) · [Listen to the MP3](FRUIT-Spatial-Audio.mp3) · [Read the interface notes](DESIGN.md)

Put on headphones. A vehicle accelerates across the stereo field, followed by a walker at 6 seconds, hover drive at 9.6, construction at 13.2 and a factory at 16.8. The demo uses the actual OpenAL mixer with scripted positions. It contains no gameplay footage.

## Choose a package

[Player builds and instructions](PACKAGES.md) · [Automated builds](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/workflows/players.yml)

For solo testing, download a completed platform artifact and supply your local Zero-K v1.14.12.5 content and a map. The Developer artifact contains the full source and demo. Builds are separate from the regular Zero-K launcher.

### 0.2.0 test downloads

Sign in to GitHub, download one artifact and unpack **both layers**. Keep the engine outside your regular game installation. [Read setup and troubleshooting](distribution/START.txt) before launching.

| Download | Start | Verified |
|---|---|---|
| [Windows x64 · 49 MB](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/runs/49468063297/artifacts/16848134689) | Play.cmd | Windows process exit with --version |
| [Linux x64 · 27 MB](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/runs/49483669520/artifacts/16852038863) | bash Play.sh | Ubuntu 24.04, before and after stripping debug symbols |
| [macOS ARM64 · 30 MB](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/runs/49468063297/artifacts/16847627980) | bash Play.command | macOS 26, ad hoc signature and version check |
| [Developer · 3 MB](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/runs/49468063297/artifacts/16845503175) | README.md | Source, OpenAL loopback tests, demo and build scripts |

[Build log](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/runs/49468063297) · [Native startup checks](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/runs/49483669520)

These temporary Actions downloads contain the engines from commit 5fe2a13. Linux uses the compact repack. No playthrough has been verified with these standalone archives. Linux needs SDL2 and OpenAL. See [package instructions](PACKAGES.md) for dependencies. macOS may block ad hoc builds. Do not replace your multiplayer engine.

## Can I play with this source tree?

This is source for engine and game developers. It requires both a patched Recoil engine and a LuaUI widget. Stock Zero-K lacks the new call, so the widget stays silent there. No installer or engine binary is included. Anyone can listen to the demo. Developers can run the mixer without installing Zero-K. The Mac launcher, updater, lobby and weather mod are independent of this package.

| Evidence | Scope |
|---|---|
| Apple Silicon | Earlier integrated build played in a seven-minute solo skirmish. This extraction includes a newer construction sound. |
| Linux | Compiled, started with --version and passed OpenAL Soft loopback, Lua binding and mocked widget tests. Gameplay pending. |
| Windows | Compiled and started with --version. Gameplay pending. |
| Multiplayer, replays and spectators | Disabled by the widget. No compatibility claim. |

## Run the mixer without Zero-K

On Ubuntu with Python 3, Bash, g++, Lua 5.4 and OpenAL Soft installed, run from this directory.

```sh
sudo apt-get install g++ python3 lua5.4 liblua5.4-0 libopenal1 ffmpeg
bash test.sh
ffmpeg -f s16le -ar 44100 -ac 2 -i build/pass.raw build/listen.wav
```

The harness uses a virtual output device. The tests check left/right energy, eight voices through 1,000 reorderings, timeout, teardown, reduced capacity, binding limits, and a mock scene with 300 units. These are functional tests. Frame-rate measurements remain open.

For a compile check on Linux, macOS or Windows with Python 3, CMake and a C++17 compiler, run `python prepare.py`, `cmake -S . -B out`, then `cmake --build out --config Debug`. The Audio components workflow compiles test objects on all three systems and runs the harness on Linux. It does not build game clients.

## Integrate with Recoil

Use a separate development directory. Start inside this project with Git, Python 3.9+ and the engine's build dependencies installed. Use a fresh checkout since staging copies the entire tree including untracked files except Git metadata.

```sh
git clone https://github.com/Neo-K-Labs/RecoilEngine.git ../recoil-base
git -C ../recoil-base checkout --detach 4a8a8621190bc77146e41bcf9fe1aba8890ff3fe
git -C ../recoil-base submodule update --init --recursive
python3 prepare.py ../recoil-base ../recoil-fruit
```

On Windows substitute `py -3` for `python3`. The script checks the revision and patch, stages a new directory, and generates the embedded PCM header. It refuses an existing destination. Review [the two engine hooks](recoil.patch) before building.

1. Use the [pinned fork's build instructions](https://github.com/Neo-K-Labs/RecoilEngine/tree/4a8a8621190bc77146e41bcf9fe1aba8890ff3fe) and the same platform dependencies as your working baseline. Point CMake at **../recoil-fruit** with a fresh build directory, OpenAL enabled and `-DVERSION_OVERRIDE=2026.11.08` because the staged copy omits Git metadata. The original Mac build also needed GCC 16 and its Mesa prefix. Example after configuring the toolchain:

   ```sh
   cmake -S ../recoil-fruit -B ../fruit-build -DVERSION_OVERRIDE=2026.11.08
   cmake --build ../fruit-build --config RelWithDebInfo --target engine-legacy
   ```

2. In a local development copy of the game, copy `machinery.lua` to `LuaUI/Widgets/snd_fruit_machines.lua`. Keep only one FRUIT Machinery widget. The default settings work without FRUIT Weather.
3. Launch that game copy with the newly built engine in an isolated test profile. Leave your normal launcher and online engine unchanged. Start a solo skirmish against AI. Check the log for `[FRUIT 090] native slots` and the widget's capacity message.
4. Type `/luaui fruitaudio debug`. Move a vehicle past the camera, start construction, pause, then zoom out. Check that motion changes pitch, construction stops when work stalls, and strategic zoom clears the voices. Toggle with `/luaui fruitaudio off` and `/luaui fruitaudio on`. Other arguments are `soft`, `normal`, `boost`, `engine`, `robot`, `hover`, `factory`, `build` and `idle`.
5. To roll back, launch your original profile and engine without the widget. Turning off the widget silences playback, but the patched engine still reserves its OpenAL sources.

If silent, check the engine path, OpenAL capacity, general volume, local player count, widget loading, zoom and visibility. A stock engine logs that native machinery is unavailable. For another game, review unit classification and movement speed units in the widget.

## Contribute

Windows and Linux in-game reports are especially helpful. Include OS, CPU architecture, engine commit, compiler, audio backend, slot count and the smallest reproduction. For performance comparisons use the same scene, camera and graphics settings on the original and modified engines. Remove personal paths and credentials from logs.

FRUIT Industries · Independent experiment. The included project code, generated sounds and demo are provided under GPL-2.0-or-later, following the native scene header. See [LICENSE](LICENSE). Upstream code retains its original notices. Recoil, Zero-K and OpenAL Soft are external dependencies.
