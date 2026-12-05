# Fill the Appearance-page preview template for each of the five palettes in a dark and a light mode.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Every colour in a preview comes from one of two places. The sky is sampled from the palette's own wallpaper (the smooth scene in
# assets/wallpapers/, drawn small by rsvg-convert and read down a column at the left, clear of the sun), so the picture matches the
# desktop the theme sets. The window body is the classic cream client area every scheme gives (only the chrome follows the scheme); the
# window frame, caption, taskbar, Start button and the rest come from the palette's colour scheme in style/agdraw.py,
# resolved the way gen.py resolves it (use_scheme), so the preview can never drift from the style. The sun is the scene's own sun
# colour, drawn small at the upper right, because the window hides the real one.
import functools
import io
import os
import subprocess
import sys

from PIL import Image

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "style"))
sys.path.insert(0, os.path.join(HERE, "..", "themes"))
import agdraw  # noqa: E402
import gen_themes  # noqa: E402

TEMPLATE = os.path.join(HERE, "preview-template.svg")
WALLPAPERS = os.path.join(HERE, "..", "..", "assets", "wallpapers")
SKY_STOPS = (0.0, 0.3, 0.55, 0.8, 1.0)  # the template's gradient offsets
SAMPLE = (320, 180)  # the wallpaper's canvas at 1/12 scale
CROP = (40, 240)  # the centre 4:3 of that: columns 40 to 280, 240 x 180
SKY_COLUMN = 0.08  # a column near the left edge of the crop, clear of the sun at the right


def name_for(colour):
	"""`Dusk Light` becomes `dusk-light`: the file stem of a preview, theme and wallpaper scene."""
	return colour.lower().replace(" ", "-")


def scene_for(colour):
	palette, _, light = colour.partition(" ")
	return f"afterglow-{palette.lower()}-{'light' if light else 'dark'}-smooth"


def hexcolour(c):
	return agdraw.hexstr(c)


@functools.lru_cache(maxsize=None)
def sample_canvas(scene):
	"""The scene drawn small, as 8-bit RGB."""
	png = subprocess.run(
		["rsvg-convert", "--format", "png", "--width", str(SAMPLE[0]), "--height", str(SAMPLE[1]), os.path.join(WALLPAPERS, scene + ".svg")],
		check=True,
		stdout=subprocess.PIPE,
	).stdout
	return Image.open(io.BytesIO(png)).convert("RGB")


def sample_sky(scene):
	"""Five colours down the left of the scene, at the template's stops, as hex."""
	image = sample_canvas(scene)
	x = CROP[0] + int(CROP[1] * SKY_COLUMN)
	# The taskbar covers the bottom 16 of 163 rows, so the sky spans 147/163 of the picture, and the picture is the whole height
	# of the crop: the stops are taken over the first 147/163 of the rows.
	reach = SAMPLE[1] * 147 / 163
	return [hexcolour(image.getpixel((x, min(int(stop * reach), SAMPLE[1] - 1)))) for stop in SKY_STOPS]


def sun_colour(scene):
	"""The scene's sun colour, read at its centre (canvas units from scripts/build-wallpapers.mjs: day SUN, dusk DAY_SUN), as hex."""
	cx, cy = (2960, 300) if "-light-" in scene else (2880, 1846)
	return hexcolour(sample_canvas(scene).getpixel((int(cx / 12), int(cy / 12))))


def tokens(colour):
	"""All the template's tokens for a colour scheme name such as `Ember Light`."""
	agdraw.use_scheme(colour)
	P, ramp = agdraw.P, agdraw.DUSK
	light = colour.endswith("Light")
	scene = scene_for(colour)
	sky = sample_sky(scene)
	t = {f"sky{i}": c for i, c in enumerate(sky)}
	for i in (0, 1, 3, 4, 6):
		t[f"ramp{i}"] = hexcolour(ramp[i])
	t.update(
		outline=hexcolour(P["tile"]),
		tray=hexcolour(P["raised2"]) if light else hexcolour(agdraw.mix(ramp[0], P["night"], 0.4)),
		# The client area is the classic cream scheme in every colour scheme (style/ini/normal.ini [SysMetrics]): only the chrome changes.
		client=hexcolour(P["cream"]),
		client_hi=hexcolour(P["cream_hi"]),
		client_lo=hexcolour(P["shadow"]),
		client_shadow=hexcolour(P["shadow"]),
		well=hexcolour(P["white"]),
		client_text="#000000",
		client_muted=hexcolour(P["shadow"]),
		accent=hexcolour(P["gold"]),
		accent_light=hexcolour(P["gold_light"]),
		accent_down=hexcolour(agdraw.mix(P["gold"], P["night"] if not light else agdraw.rgb("#000000"), 0.25)),
		close=hexcolour(P["rose_mid"]),
		title_text=hexcolour(P["title_text"]),
		menu_text=hexcolour(P["title_text"]),
		text=hexcolour(P["text"]),
		muted=hexcolour(P["muted"]),
		desktop=hexcolour(P["desktop"]),
		task0=hexcolour(P["panel2"] if light else ramp[0]),
		task1=hexcolour(P["panel"] if light else P["tile"]),
		sun=sun_colour(scene),
		sun_x="156",
		sun_y="19",
		sun_r="5",
		sun_halo_r="9",
	)
	return t


def svg_for(colour):
	text = open(TEMPLATE, encoding="utf-8").read()
	filled = text
	for key, value in tokens(colour).items():
		filled = filled.replace("{" + key + "}", value)
	if "{" in filled.split("-->", 1)[1]:
		sys.exit(f"gen_previews.py: the template for {colour} has an unfilled token")
	return filled


def colours():
	return [colour for _, colour, _ in gen_themes.variants()]
