# ReactOS desktop sounds

The Afterglow sound scheme for ReactOS: 16 short, original WAV files and a registry file that adds the scheme to Control Panel, Sounds and Audio Devices. Every sound is synthesized by `desktop/sounds/render.py` from sine partials, decaying envelopes, a seeded noise source and a few echo taps. There is no recording, no third-party sample and no audio tool in the chain, and the script uses only the Python standard library.

## The design

A dusk palette in sound: a warm, glassy pluck (a sine with a few soft overtones and a slow decay) in D major. Arriving sounds rise (startup, logon, open, device connect), leaving sounds fall (logoff, shutdown, close, device disconnect), and the things you do all day (menu, Start, minimize, maximize) are short, round ticks and glides. Warnings are low and gentle, never shrill.

Each file is 16-bit stereo PCM at 11,025 Hz, with its highest sample at −6 dBFS and its last few milliseconds faded so nothing ends on a step. A mono piece is written as two equal channels, because ReactOS's AC'97 path plays stereo only. The 16 files together are about 0.4 MB.

## The files

| File                          | Length | What it is                                                             |
| ----------------------------- | ------ | ---------------------------------------------------------------------- |
| `Afterglow_Startup.wav`       | 1.90 s | A warm D major arpeggio that settles into a soft chord                 |
| `Afterglow_Logon.wav`         | 1.20 s | A shorter, brighter A major rise                                       |
| `Afterglow_Logoff.wav`        | 1.10 s | The logon figure falling                                               |
| `Afterglow_Shutdown.wav`      | 1.20 s | A slow descent to a low D                                              |
| `Afterglow_Default.wav`       | 0.21 s | The default beep: one soft tone                                        |
| `Afterglow_Critical_Stop.wav` | 0.67 s | Two low, hollow tones falling a minor third, gentle for an error       |
| `Afterglow_Exclamation.wav`   | 0.52 s | A double ping on A                                                     |
| `Afterglow_Asterisk.wav`      | 0.55 s | A single high bell, for information                                    |
| `Afterglow_Question.wav`      | 0.50 s | Two notes rising and left open                                         |
| `Afterglow_Menu_Command.wav`  | 0.04 s | A very short, round tick                                               |
| `Afterglow_Start.wav`         | 0.07 s | A slightly lower, softer tick for the Start menu and navigation        |
| `Afterglow_Minimize.wav`      | 0.12 s | A quick glide down                                                     |
| `Afterglow_Maximize.wav`      | 0.12 s | A quick glide up                                                       |
| `Afterglow_Open.wav`          | 0.12 s | Two tiny rising notes                                                  |
| `Afterglow_Close.wav`         | 0.12 s | Two tiny falling notes                                                 |
| `Afterglow_Recycle.wav`       | 0.45 s | Crumpling paper that ends with a small bell                            |
| `afterglow-sounds.reg`        |        | The scheme: its name, and which file plays for each of 28 sound events |

The registry file adds the scheme "Afterglow" beside ReactOS's own ("ReactOS Default" and "No sounds"), selects it, and writes every event's file under the scheme and under `.Current`, which is what Winlogon and `PlaySound` read. The files are meant for `%SystemRoot%\Media`. An event with no sound (`MenuPopup`) keeps an empty value. The event table is the one the Liminal HQ ReactOS image builder used; it has not been played or checked on a booted ReactOS from here.

## Licence of every sound

Each file is the output of `desktop/sounds/render.py` and of nothing else, so each carries this repository's licence, Apache-2.0 OR MIT, and so does the registry file. The script is a port of the synthesizer in the Liminal HQ ReactOS image builder (`reactos_liminal/sounds.py`, decision RL-72), written by the same author, and without that tool's two sample-folder pieces. Its files are byte for byte the ones that tool pinned. No Windows, ReactOS or other third-party sound was used, copied or studied.

## Render and check

```sh
python3 desktop/sounds/render.py desktop/build/sounds
```

The render takes under a second and needs only Python 3. The same code gives the same bytes, so `desktop/sounds/SHA256SUMS` records each file and `desktop/sounds/SHA256SUMS.masters` the script. `bun run check:desktop` renders into a scratch folder and compares, and `node --test scripts/render-sounds.test.mjs` checks the format of each file, that two renders match and that no sound clips.
