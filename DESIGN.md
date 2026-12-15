# From a moving unit to a stereo signal

The LuaUI widget samples visible units at most once per 80 ms. It builds a visibility lookup, considers retained voices, up to 16 selected units and a rotating window of 96 visible IDs. The lookup still scales with the visible set. It scores activity and distance, favors selected units and keeps a small preference for existing voices to reduce churn.

The default budget is six units. The device and widget may reduce that. A unit farther than 3,400 world units is excluded. Above 3,500 units of camera height over terrain, the scene clears. Lua computes distance attenuation. OpenAL uses listener-relative direction with rolloff disabled to avoid attenuating twice.

## Unsynced interface

`Spring.FruitScene090(...)` accepts a flat sequence of zero to eight groups of seven numbers. Each call replaces the whole scene. Send no arguments to clear. A valid call returns capacity and the latest mixed unit count, which can lag one sound update. Use one producer. The mailbox is shared and last writer wins.

| Field | Meaning |
|---|---|
| id | Unique stable unit ID, integer 0 to 16777215 |
| kind | 1 motor, 2 walker, 3 hover, 4 construction, 5 factory |
| right, up, front | Camera-relative direction components in [-1,1], positive front maps to negative OpenAL Z |
| gain | Pre-attenuated amplitude clamped to [0,0.48] |
| rpm | Normalized activity in [0,1] |

The binding checks finite numbers, record count, ID and kind ranges and duplicate IDs. Supply integer IDs and kinds because the binding casts to integers. Synced callers are excluded. The solo policy lives in Lua. This API provides no network compatibility guarantee.

The C++ mailbox holds a timestamped snapshot under a mutex. On the audio thread each unit keeps an idle and active mono source. Matching by ID and kind preserves loop phase across list reorderings. Speed smooths pitch and idle-to-motion blending. Construction follows increases in build progress. Walker rhythm approximates movement without animation synchronization. Snapshots older than 380 ms fall silent. Engine initialization reserves at most 16 sources, potentially reducing available stock sources on constrained devices. There is no occlusion or Doppler model.

Optional FRUIT settings use fruit076machines, fruit076volume and fruit076voices (indices 1–4 map to 6, 2, 4, 8 voices). WG.FRUIT_Spatial=false mutes the widget and WG.FRUIT_AudioQuiet reduces machinery during thunder.

## Edit the sound bank

Six two-second mono loops use signed little-endian 16-bit samples at 22,050 Hz. The order is idle, drive, walker, hover, construction, factory. The checked-in bank is sufficient for builds. With NumPy and SciPy installed, run the following in a working copy to regenerate it.

```sh
python3 native/bank.py
python3 native/hydraulics.py
python3 prepare.py
```

The second script advances the original random sequence and replaces the construction slot with three uneven hydraulic strokes. Both scripts overwrite native/loops.pcm. Re-stage into a new directory and rebuild to hear edits in game. The Linux loopback test offers a faster audition.
