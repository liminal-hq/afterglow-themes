#!/usr/bin/env python3
# Write the Afterglow sound theme for Linux desktops, as Ogg Vorbis files, from the synthesizer that makes the ReactOS sounds
#
# Usage: gen_sounds.py            write the theme in cinnamon/sounds/Afterglow and the hash list (needs ffmpeg with libvorbis)
#        gen_sounds.py --check    make every sound again and compare it with the hash list (needs Python only)
#
# The instruments and the longer figures come from desktop/sounds/render.py, at 48 kHz instead of 11,025 Hz and with the room a little
# different on each side. The sounds that only a Linux desktop has are below. SHA256SUMS holds the hash of each sound's samples before
# the encoder, so a check does not depend on the encoder's version, and the hash of each committed file.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import hashlib
import importlib.util
import os
import subprocess
import sys
from array import array
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True  # importing the synthesizer must not leave a cache folder beside it
HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, "Afterglow")
SUMS = os.path.join(HERE, "SHA256SUMS")
spec = importlib.util.spec_from_file_location("afterglow_sounds", os.path.join(HERE, "..", "..", "desktop", "sounds", "render.py"))
synth = importlib.util.module_from_spec(spec)
sys.modules["afterglow_sounds"] = synth  # its dataclass looks its own module up
spec.loader.exec_module(synth)

RATE = 48000
SOURCE_RATE = synth.RATE
synth.RATE = RATE
ROOMS = {
	"left": (synth.ROOM, synth.SMALL_ROOM),
	"right": tuple(tuple((delay * 1.17, level) for delay, level in room) for room in (synth.ROOM, synth.SMALL_ROOM)),
}
plain_echo = synth.echo


def echo(buffer, rate, taps, tail, warmth=0.45):
	"""The synthesizer's echo, with its one-pole filter set for this sample rate, so the room is as warm as at 11,025 Hz."""
	return plain_echo(buffer, rate, taps, tail, 1.0 - (1.0 - warmth) ** (SOURCE_RATE / rate))


synth.echo = echo


def raise_rate(buffer):
	"""A noise sound made at 11,025 Hz, drawn through at 48 kHz with a cubic curve. Made at 48 kHz, the noise would hiss."""
	step = SOURCE_RATE / RATE
	padded = [0.0] + buffer + [0.0, 0.0]
	out = []
	for index in range(int((len(buffer) - 1) / step)):
		place = index * step
		whole = int(place)
		t = place - whole
		a, b, c, d = padded[whole : whole + 4]
		out.append(b + 0.5 * t * (c - a + t * (2.0 * a - 5.0 * b + 4.0 * c - d + t * (3.0 * (b - c) + d - a))))
	return out


def small(notes, length, tau, partials=synth.SOFT, tail=0.08):
	return synth.echo(synth.figure(notes, length, RATE, tau, partials), RATE, synth.SMALL_ROOM, tail)


def switch_workspace():
	return small([("A4", 0.0), ("E5", 0.045)], 0.24, 0.06)


def tile_window():
	return small([("D5", 0.0), ("D4", 0.0)], 0.13, 0.03, tail=0.04)


def restore_window():
	return synth.chirp(760.0, 520.0, 0.11, RATE, 0.07)


def device_added():
	return small([("D5", 0.0), ("A5", 0.1)], 0.42, 0.11)


def device_removed():
	return small([("A5", 0.0), ("D5", 0.1)], 0.42, 0.11)


def message():
	return small([("A5", 0.0), ("D6", 0.11)], 0.5, 0.13, synth.GLASS, 0.14)


def volume():
	return small([("D5", 0.0)], 0.1, 0.025, tail=0.04)


def complete():
	return small([("D5", 0.0), ("F#5", 0.09), ("A5", 0.18)], 0.62, 0.15, synth.GLASS, 0.14)


def shutter():
	out = synth.silence(0.16, RATE)
	click = raise_rate(synth.tick(1700.0, 0.045, SOURCE_RATE, 0.007, 11))
	synth.add(out, click, 0.0, RATE)
	synth.add(out, click, 0.085, RATE, 0.7)
	return out


def trash():
	out = raise_rate(synth.crinkle(0.4, SOURCE_RATE, 5)) + synth.silence(0.06, RATE)
	synth.add(out, synth.pluck(synth.midi("A6"), 0.1, 0.05, RATE, synth.SOFT), 0.37, RATE, 0.35)
	return out


def alarm():
	notes = [("A5", 0.0), ("D6", 0.14), ("A5", 0.28)]
	return small([(name, start + 0.75 * turn) for turn in range(3) for name, start in notes], 2.3, 0.16, synth.GLASS, 0.14)


def ring():
	notes = [("D5", 0.0), ("F#5", 0.13), ("A5", 0.26), ("F#5", 0.39), ("D6", 0.52)]
	return small([(name, start + 1.15 * turn) for turn in range(2) for name, start in notes], 2.4, 0.2, synth.GLASS, 0.14)


# The name of each file in the freedesktop.org sound naming specification (`desktop-switch` and `window-tiled` are not in it), how it is
# made, and its highest sample in dBFS. What plays all day is the quietest.
SOUNDS = {
	"desktop-login": (synth.startup, -16.0),
	"desktop-logout": (synth.logoff, -16.0),
	"desktop-switch": (switch_workspace, -24.0),
	"window-new": (synth.open_window, -22.0),
	"window-close": (synth.close_window, -22.0),
	"window-minimized": (synth.minimize, -24.0),
	"window-maximized": (synth.maximize, -24.0),
	"window-unmaximized": (restore_window, -24.0),
	"window-tiled": (tile_window, -22.0),
	"device-added": (device_added, -16.0),
	"device-removed": (device_removed, -16.0),
	"power-plug": (device_added, -16.0),
	"power-unplug": (device_removed, -16.0),
	"message-new-instant": (message, -14.0),
	"audio-volume-change": (volume, -18.0),
	"dialog-information": (synth.asterisk, -14.0),
	"dialog-question": (synth.question, -14.0),
	"dialog-warning": (synth.exclamation, -13.0),
	"dialog-error": (synth.critical_stop, -12.0),
	"bell": (synth.beep, -16.0),
	"complete": (complete, -14.0),
	"trash-empty": (trash, -16.0),
	"camera-shutter": (shutter, -18.0),
	"screen-capture": (shutter, -18.0),
	"alarm-clock-elapsed": (alarm, -9.0),
	"phone-incoming-call": (ring, -9.0),
}


def samples(name):
	"""A sound as 16-bit stereo samples, little-endian, with its highest one at the level in SOUNDS and its end faded to nothing."""
	make, level = SOUNDS[name]
	channels = []
	for side in ("left", "right"):
		synth.ROOM, synth.SMALL_ROOM = ROOMS[side]
		channels.append(make())
	length = max(map(len, channels))
	fade = int(0.006 * RATE)
	for channel in channels:
		channel += [0.0] * (length - len(channel))
		for index in range(fade):
			channel[length - 1 - index] *= index / fade
	scale = 10.0 ** (level / 20.0) * 32767.0 / max(abs(value) for channel in channels for value in channel)
	frames = array("h", (round(value * scale) for pair in zip(*channels) for value in pair))
	if sys.byteorder == "big":
		frames.byteswap()
	return frames.tobytes()


def write(path, pcm):
	command = f"ffmpeg -y -v error -f s16le -ar {RATE} -ac 2 -i - -c:a libvorbis -q:a 5 -fflags +bitexact -flags:a +bitexact".split()
	tags = ["-metadata", "COPYRIGHT=(c) 2026 Liminal HQ, Scott Morris", "-metadata", "LICENSE=Apache-2.0 OR MIT"]
	subprocess.run([*command, *tags, "-f", "ogg", path], input=pcm, check=True)


def main():
	with ProcessPoolExecutor(max_workers=4) as pool:
		sounds = dict(zip(SOUNDS, pool.map(samples, SOUNDS)))
	hashes = {f"{name}.pcm": hashlib.sha256(pcm).hexdigest() for name, pcm in sounds.items()}
	if sys.argv[1:] == ["--check"]:
		with open(SUMS, encoding="ascii") as handle:
			recorded = {name: digest for digest, name in (line.split() for line in handle)}
		changed = [name for name, digest in hashes.items() if recorded.get(name) != digest]
		sys.exit(f"these differ from SHA256SUMS: {', '.join(changed)}" if changed else 0)
	os.makedirs(os.path.join(THEME, "stereo"), exist_ok=True)
	for name, pcm in sounds.items():
		path = os.path.join(THEME, "stereo", f"{name}.oga")
		write(path, pcm)
		with open(path, "rb") as handle:
			hashes[f"Afterglow/stereo/{name}.oga"] = hashlib.sha256(handle.read()).hexdigest()
	with open(SUMS, "w", encoding="ascii", newline="\n") as handle:
		handle.writelines(f"{digest}  {name}\n" for name, digest in hashes.items())


if __name__ == "__main__":
	main()
