# FRUIT Quickplay 0.2.1

Experimental solo launcher for the 0.2.0 spatial audio engine. Extract the download once and open **Play FRUIT**. Keep everything together. The Mac application includes its runtime. Windows and Linux need the files beside the launcher.

The launcher checks common Steam libraries, Zero-K profiles, the Apple Silicon app bundle and folders you add. It asks Recoil to index trusted local data in a separate profile. Exact titles come from ArchiveCache22. If Zero-K v1.14.12.5, the audio package or all maps are missing, Play stays disabled. Detection checks metadata, not the integrity of every Rapid pool object. Install missing content through your normal client. There is no auto-download, account login or online play.

Sandbox mode uses the engine's minimal setup. The optional CAI setting writes a two-team start script. Try a two-player map with fixed start positions. Actual matches and hardware audio still need player testing.

The launcher writes preferences, engine logs, caches and the optional AI script under the per-user directory in START.txt. Copy diagnostics only copies summary fields. No raw logs, folder names, account names or map names are included.

The Quickplay workflow wraps SHA-256 pinned engine artifacts from the earlier builds. Refresh those inputs after expiry. Each native job extracts the new package, indexes temporary mock game and map archives with the bundled engine, checks sandbox arguments and AI script generation, and starts the GUI to verify map selection and Play availability. These checks never enter a live match.
