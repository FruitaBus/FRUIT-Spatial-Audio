# Solo test packages · 0.2.0

[Open the package builds](https://github.com/FruitaBus/FRUIT-Spatial-Audio/actions/workflows/players.yml). Choose a run and scroll to **Artifacts**. Sign in to GitHub to download. Each completed job uploads its own outer ZIP. Extract that first, then unpack the archive inside it. A missing platform means that job has not produced a usable artifact. Builds are experimental and expire on GitHub. This workflow never publishes releases or updates an installed game.

| Artifact | Archive | Target |
|---|---|---|
| Developer | FRUIT-Audio-Developer.zip | Source, tests, demo, patch and build scripts |
| Solo-windows | FRUIT-Audio-Windows-x64.zip | Windows x86-64 |
| Solo-linux | FRUIT-Audio-Linux-x64.tar.gz | Linux x86-64 |
| Solo-mac | FRUIT-Audio-macOS-arm64.zip | macOS 26+ on Apple Silicon |

Each archive has a SHA-256 sidecar. From the folder containing the archive, use the appropriate command and compare with the sidecar.

```sh
sha256sum -c FRUIT-Audio-Linux-x64.tar.gz.sha256
shasum -a 256 -c FRUIT-Audio-macOS-arm64.zip.sha256
```

```powershell
Get-FileHash .\FRUIT-Audio-Windows-x64.zip -Algorithm SHA256
Get-Content .\FRUIT-Audio-Windows-x64.zip.sha256
```

### Linux runtime

The smaller Linux archive is in the **Check packaged engines** run as Solo-linux-compact. It omits AI modules and server binaries and strips debug symbols. The original Linux artifact is much larger. On Ubuntu 24.04 use the desktop runtime tested by the verification job.

```sh
sudo apt-get install libsdl2-2.0-0 libopenal1 libgl1 libglu1-mesa libxcursor1 libxrandr2 libxinerama1 libxss1 libasound2t64 libpulse0 libfontconfig1
```

## Play a test

Read [START.txt](distribution/START.txt). Supply your own trusted **Zero-K v1.14.12.5** data and map. Launch from a fresh writable folder outside any game installation. The package uses the engine's minimal solo setup. No lobby, AI opponent, matchmaking or updater. Only the audio widget is added. Keep this build away from live multiplayer. The widget's solo guard is a playback policy, not a network access control.

The launcher sets a dedicated profile as the write directory, a separate configuration file, and explicit engine and game search paths. Your data directory remains a content source. This separation does not sandbox untrusted game files. When finished, quit and remove the extracted test directory.

## What a green job proves

The developer job exercises OpenAL Soft loopback and Lua plus packaging fixtures. Linux and Windows compile Recoil at upstream commit 5d49e1a83fe72a4f52e5923cd3d9c5e5b7118ad6 in the upstream Docker environments. macOS uses the Neo-K Labs revision in prepare.py and the Mesa toolchain from [the port](https://github.com/FruitaBus/ZeroK-MacOS/tree/97d93d5fcf7df36382ead3147640cf3ac443ee71/port-source). Each packaging job checks for both engine hooks and the base directory. macOS also checks its ad hoc signature and engine version. Actual audio devices, graphics, manual launch and frame rates still require playtesting. The standalone component workflow builds test objects only.

## Build automation

Every push runs the component checks. For full packages, run **Solo test packages** from Actions on main or push packaging or audio changes on a build/ branch. The automated native checks follow successful main builds. To check another successful build manually, run **Check packaged engines** with its numeric run ID. Download the compact Linux package from the verification run. GitHub Actions artifacts expire. No production release is published by these jobs.

## Reproduce an engine build

Run the corresponding steps in [.github/workflows/players.yml](.github/workflows/players.yml) in a fresh checkout. Keep the matching recursive engine clone in engine-src. The distribution patch step edits **that disposable clone** in place because the container build needs Git and submodule metadata. For independent integration use prepare.py with the pinned Mac fork as described in README.md.

## Report a result

Include the build SHA from BUILD.txt, OS/architecture, map, audio output, debug voice count, and whether idle, movement, construction, pause and zoom behaved as expected. Include only relevant log lines with local paths removed. A useful first comparison is the same scene with audio on and off. Do not share settings, account details or entire data directories.
