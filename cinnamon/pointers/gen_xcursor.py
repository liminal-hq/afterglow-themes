#!/usr/bin/env python3
# Write the Afterglow pointers as Linux pointer (Xcursor) themes, from the shapes that draw the ReactOS pointers
#
# Usage: gen_xcursor.py OUT_DIR [--sheet PNG]
#
# OUT_DIR gets one folder per theme, each with an index.theme and a cursors folder. The shapes, colours and hot spots come from
# desktop/pointers/gen-cursors.py, drawn again at each size and not enlarged. The few pointers that ReactOS has no slot for are below.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import importlib.util
import math
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageChops

sys.dont_write_bytecode = True  # importing the generator must not leave a cache folder beside it
HERE = os.path.dirname(os.path.abspath(__file__))
GENERATOR = os.path.join(HERE, "..", "..", "desktop", "pointers", "gen-cursors.py")
module_spec = importlib.util.spec_from_file_location("gen_cursors", GENERATOR)
gen = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(gen)


def grow_mask(mask, pixels):
	"""The generator's square dilation, with the same result and far less work at large sizes: each pass doubles the window it covers."""
	reach = int(pixels * gen.FACTOR * gen.SUPERSAMPLE)
	grid = np.pad(np.asarray(mask), reach, mode="edge")
	window = 2 * reach + 1
	for _ in range(2):  # across, then down
		covered = 1
		while covered < window:
			step = min(covered, window - covered)
			grid = np.maximum(grid[:, :-step], grid[:, step:])
			covered += step
		grid = grid.T
	return Image.fromarray(np.ascontiguousarray(grid))


def shrink_mask(mask, pixels):
	"""The erosion to match: what is left when the outside grows."""
	return ImageChops.invert(grow_mask(ImageChops.invert(mask), pixels))


gen.grow_mask, gen.shrink_mask = grow_mask, shrink_mask

# The light set, by the roles of gen.PALETTES. The rim is the deep gold of the icons, which keeps its shape on a white page.
gen.PALETTES["light-gold"] = dict(
	fill=(255, 240, 208), rim=(177, 118, 46), rim_light=(177, 118, 46), hi=gen.WHITE, crease=(226, 186, 124), halo=gen.INK, edge=(70, 42, 18), mark=gen.GOLD,
	dot=(177, 118, 46), track=(226, 150, 58), arc=gen.ROSE, nib=gen.NAVY, danger=gen.ROSE, disc=(255, 240, 208),
)

# theme folder: (the set's colours in gen-cursors.py, its name, its description)
THEMES = {
	"Afterglow-Dark-Gold": ("afterglow", "Afterglow Dark Gold", "Dusk navy with a gold rim"),
	"Afterglow-Light-Gold": ("light-gold", "Afterglow Light Gold", "Warm cream with a deep gold rim"),
	"Afterglow-White": ("outline", "Afterglow White", "White with a black edge"),
}
# The sizes that desktops offer. Linux names a size after the pointer and not its canvas: a 24 px arrow is the 32 x 32 drawing.
SIZES = (24, 32, 48, 64, 96)
FRAME_MS = 100  # as in the ReactOS .ani files


def open_hand_spec():
	"""The open hand that says something can be dragged: the closed fist's palm and wrist, with the fingers up and the thumb out."""
	placement = (0.84, 16, 16, 15.5, 15.5)
	pal = gen.PAL
	palm = ("rrect", 7.11, 15.0, 24.89, 27.0, 4.2)
	wrist = ("rrect", 10.5, 25.0, 22.5, 30.0, 1.5)
	thumb = ("line", [(4.6, 15.6), (9.6, 22.0)], 4.0)
	fingers = [
		("rrect", 7.11, 5.6, 11.56, 20.0, 2.2),
		("rrect", 11.56, 2.6, 16.0, 20.0, 2.2),
		("rrect", 16.0, 3.4, 20.44, 20.0, 2.2),
		("rrect", 20.44, 6.8, 24.89, 20.0, 2.2),
	]
	extras = []
	for piece in fingers:
		extras += [gen.layer(placement, [piece], pal["rim"], grow=0.6), gen.layer(placement, [piece], pal["fill"], grow=-0.3)]
	# The palm covers the foot of each finger, so the lines between them stop at the knuckles
	extras.append(gen.layer(placement, [palm, thumb], pal["fill"], grow=-0.3))
	return gen.spec(placement, [palm, wrist, thumb] + fingers, (15, 15), highlight=False, extras=extras)


def zoom_mark_spec(plus):
	"""The magnifying glass with a plus or a minus in its lens, in place of the glint."""
	glass = gen.zoom_spec()
	marks = [("rrect", 8.0, 10.6, 15.0, 12.4, 0.5)] + ([("rrect", 10.6, 8.0, 12.4, 15.0, 0.5)] if plus else [])
	return {**glass, "extras": [gen.layer(gen.IDENTITY, marks, gen.PAL["edge"], grow=0.7), gen.layer(gen.IDENTITY, marks, gen.PAL["mark"])]}


def context_menu_spec():
	"""The arrow with a small menu at its foot."""
	lines = [("rrect", 16.6, top, 25.4, top + 1.5, 0.4) for top in (18.2, 21.2, 24.2)]
	return gen.spec(gen.ARROW_PLACEMENT, [gen.ARROW], (2, 2), extras=gen.framed_box(14, 15.4, 28, 28.4) + [gen.badge(lines)])


OWN_SPECS = {
	"open-hand": open_hand_spec,
	"zoom-in": lambda: zoom_mark_spec(True),
	"zoom-out": lambda: zoom_mark_spec(False),
	"context-menu": context_menu_spec,
}
# Drawn from another pointer with its two axes swapped, which turns an upright pointer on its side
SWAPPED = {"ibeam-side": "ibeam", "divider-side": "divider"}

# drawing: every name that Linux apps ask for it by. The first is the file and the others are links to it. The names are the CSS
# ones, the older X11 and Qt ones, and the hashes that old toolkits look up in place of a name.
NAMES = {
	"arrow": "default left_ptr arrow top_left_arrow",
	"arrow-reverse": "right_ptr draft_large draft_small",
	"help": "help question_arrow whats_this left_ptr_help dnd-ask d9ce0ab605698f320427677b458ad60b 5c6cd98b3f3ebcb1f9c7f1c204630408",
	"working": "progress left_ptr_watch half-busy 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599 00000000000000020006000e7e9ffc3f",
	"busy": "wait watch",
	"cross": "crosshair cross cross_reverse diamond_cross tcross cell plus",
	"ibeam": "text xterm ibeam",
	"ibeam-side": "vertical-text",
	"no": "not-allowed no-drop crossed_circle circle forbidden dnd-none dnd-no-drop X_cursor pirate 03b6e0fcb3499374a867c041f52298f0",
	"size-ns": "ns-resize n-resize s-resize top_side bottom_side size_ver sb_v_double_arrow v_double_arrow double_arrow 00008160000006810000408080010102",
	"size-we": "ew-resize e-resize w-resize left_side right_side size_hor sb_h_double_arrow h_double_arrow 028006030e0e7ebffc7f7070c0600140",
	"size-nwse": "nwse-resize nw-resize se-resize top_left_corner bottom_right_corner size_fdiag bd_double_arrow c7088f0f3e6c8088236ef8e1e3e70000",
	"size-nesw": "nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner size_bdiag fd_double_arrow fcf1c3c7cd4491d801f1e1c78f100000",
	"move": "move all-scroll all-resize fleur size_all 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f",
	"up": "up-arrow sb_up_arrow center_ptr",
	"hand": "pointer hand1 hand2 hand pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106",
	"open-hand": "grab openhand",
	"grab": "grabbing closedhand fcf21c00b30f7e3f83fe0dfd12e71cff",
	"drag-move": "dnd-move",
	"drag-copy": "copy dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8",
	"drag-link": "alias link dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8",
	"divider": "col-resize split_h 14fef782d02440884392942c11205230",
	"divider-side": "row-resize split_v 2870a09082c103050810ffdffffe0204",
	"context-menu": "context-menu",
	"zoom-in": "zoom-in zoom_in",
	"zoom-out": "zoom-out zoom_out",
	"paint-pencil": "pencil draft",
	"paint-picker": "color-picker",
}


def use_size(colours, size):
	"""Make the generator draw a set's colours at a nominal size, on a canvas that holds the whole drawing."""
	factor = size / 24
	gen.VARIANTS["xcursor"] = (colours, factor)
	gen.SUPERSAMPLE = 8 if size < 64 else 4  # a large pointer has smooth edges with fewer samples
	gen.use_variant("xcursor")
	gen.CURSOR_SIZE = math.ceil(32 * factor)
	gen.HIRES = gen.CURSOR_SIZE * gen.SUPERSAMPLE


def frames(drawing):
	"""The pictures of one drawing at the current size, as [(pixels, hot spot)]: eight for the busy pointers and one for the rest."""
	source = SWAPPED.get(drawing, drawing)
	if source in gen.ANIMATED:
		pictures = [gen.draw(gen.ANIMATED[source](phase)) for phase in range(8)]
	else:
		pictures = [gen.draw((OWN_SPECS.get(source) or gen.SPECS[source][0])())]
	pictures = [(gen.downsample(supersampled), hotspot) for supersampled, hotspot in pictures]
	if drawing in SWAPPED:
		pictures = [(pixels.transpose(1, 0, 2), (y, x)) for pixels, (x, y) in pictures]
	return pictures


def xcursor_file(images):
	"""The bytes of an Xcursor file from [(nominal size, pixels, hot spot, delay)]: a table of contents, then premultiplied ARGB images."""
	position = 16 + 12 * len(images)
	contents, chunks = b"", b""
	for size, pixels, (hot_x, hot_y), delay in images:
		height, width = pixels.shape[:2]
		contents += struct.pack("<III", 0xFFFD0002, size, position + len(chunks))
		chunks += struct.pack("<9I", 36, 0xFFFD0002, size, 1, width, height, hot_x, hot_y, delay)
		alpha = pixels[..., 3:4].astype(np.uint16)
		colour = ((pixels[..., :3].astype(np.uint16) * alpha + 127) // 255).astype(np.uint8)
		chunks += np.concatenate([colour[..., ::-1], pixels[..., 3:4]], axis=2).tobytes()
	return struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(images)) + contents + chunks


def draw_size(job):
	"""Every drawing of one theme at one size, as {drawing: [(nominal size, pixels, hot spot, delay)]}."""
	folder, size = job
	use_size(THEMES[folder][0], size)
	drawn = {drawing: frames(drawing) for drawing in NAMES}
	return {
		drawing: [(size, pixels, hotspot, FRAME_MS if len(pictures) > 1 else 0) for pixels, hotspot in pictures]
		for drawing, pictures in drawn.items()
	}


def draw_themes():
	"""Every theme as {folder: {drawing: images of every size}}. Each size is drawn in a process of its own."""
	jobs = [(folder, size) for folder in THEMES for size in SIZES]
	themes = {folder: {drawing: [] for drawing in NAMES} for folder in THEMES}
	with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
		for (folder, _), drawn in zip(jobs, pool.map(draw_size, jobs)):
			for drawing, images in drawn.items():
				themes[folder][drawing] += images
	return themes


def write_theme(out_dir, folder, images):
	_, name, comment = THEMES[folder]
	cursors = os.path.join(out_dir, folder, "cursors")
	os.makedirs(cursors)  # fails if the theme is already there, so nothing is mixed with an older copy
	with open(os.path.join(out_dir, folder, "index.theme"), "w") as index:
		index.write(f"# Generated by afterglow-themes (cinnamon/pointers/gen_xcursor.py), do not edit.\n[Icon Theme]\nName={name}\nComment={comment}, by Liminal HQ\nInherits=Adwaita\n")
	for drawing, pictures in images.items():
		first, *others = NAMES[drawing].split()
		with open(os.path.join(cursors, first), "wb") as cursor:
			cursor.write(xcursor_file(pictures))
		for other in others:
			os.symlink(first, os.path.join(cursors, other))
	# System Settings shows this picture beside the theme's name
	arrow = next(pixels for size, pixels, _, _ in images["arrow"] if size == 32)
	Image.fromarray(arrow, "RGBA").crop((0, 0, 32, 32)).save(os.path.join(cursors, "thumbnail.png"))


def write_sheet(path, sets, size=48):
	"""A contact sheet of every drawing in each theme, on a dark, a light and a mid-tone background."""
	cell, columns = 76, 14
	rows = -(-len(NAMES) // columns)
	grounds = [(15, 14, 26), (251, 250, 246), (128, 120, 140)]
	sheet = Image.new("RGB", (cell * columns, cell * rows * len(grounds) * len(sets)))
	for band, (images, ground) in enumerate((images, ground) for images in sets for ground in grounds):
		sheet.paste(ground, (0, band * rows * cell, sheet.width, (band + 1) * rows * cell))
		for index, pictures in enumerate(images.values()):
			pixels = next(pixels for nominal, pixels, _, _ in pictures if nominal == size)
			picture = Image.fromarray(pixels, "RGBA")
			sheet.paste(picture, (index % columns * cell + 6, (band * rows + index // columns) * cell + 6), picture)
	sheet.save(path)


if __name__ == "__main__":
	if len(sys.argv) not in (2, 4) or (len(sys.argv) == 4 and sys.argv[2] != "--sheet"):
		sys.exit("usage: gen_xcursor.py OUT_DIR [--sheet PNG]")
	themes = draw_themes()
	for folder, images in themes.items():
		write_theme(sys.argv[1], folder, images)
	if len(sys.argv) == 4:
		write_sheet(sys.argv[3], list(themes.values()))
