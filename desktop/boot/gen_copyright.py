#!/usr/bin/env python3
# Draw Afterglow's own copyright line for the ReactOS boot screen as a vector master: copyright.svg.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
#   python3 gen_copyright.py OUT_DIR [FONT_DIR]
#
# Two lines of small type, "Afterglow additions © 2026" and "Liminal HQ", right-aligned in a bitmap 26 px high, the same height as the
# ReactOS copyright bitmap the kernel draws at the bottom left. The kernel draws this one at the bottom right with the same baseline and
# the same 22 px margin, so the two notices mirror each other. The master is drawn at 4x on the backdrop (palette index 0) in the cream
# of index 15, outlined from DejaVu Sans in FONT_DIR (default: the first folder that holds DejaVuSans.ttf) with desktop/dialogs/outline.py,
# so no font is needed to render it. The line never says "All rights reserved" or names a licence: the changes to ReactOS files are GPL.
# Deterministic: no randomness, no clock and no environment input other than the font file.
import importlib.util
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 4
HEIGHT = 26
LINES = ("Afterglow additions © 2026", "Liminal HQ")
SIZE = 11 * SCALE  # the em, in master units: 11 px at 1x
BASELINES = (10.5 * SCALE, 23.5 * SCALE)  # a 13 px line pitch, as the ReactOS bitmap's two lines have
HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<!--
Afterglow additions copyright for the ReactOS boot screen

(c) Copyright 2026 Liminal HQ, Scott Morris
SPDX-License-Identifier: Apache-2.0 OR MIT

Master at 4x (%d x %d); render.py makes the %d x 26, 16-colour bitmap the kernel draws at the bottom right of the boot screen, mirroring
ReactOS's own copyright at the bottom left. Backdrop is palette index 0 and the type is index 15; the type is outlined from DejaVu Sans
(the DejaVu font licence allows embedding outlines), so no font is needed to render it.
-->
"""


def load(name, path):
	spec = importlib.util.spec_from_file_location(name, path)
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


def find_font_dir(argument):
	candidates = [argument] if argument else ["/usr/share/fonts/TTF", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/usr/share/fonts/dejavu-sans-fonts"]
	for folder in candidates:
		if folder and os.path.exists(os.path.join(folder, "DejaVuSans.ttf")):
			return folder
	sys.exit("gen_copyright.py: DejaVuSans.ttf not found; pass its folder as FONT_DIR")


def master(font_dir):
	outline = load("outline", os.path.join(HERE, "..", "dialogs", "outline.py"))
	font = outline.Font(os.path.join(font_dir, "DejaVuSans.ttf"))
	with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as f:
		entries = json.load(f)["entries"]
	backdrop, ink = entries[0]["rgb"], entries[15]["rgb"]
	widths = [outline.text_path(font, line, SIZE, 0, 0)[1] for line in LINES]
	pixels = math.ceil(max(widths) / SCALE)  # the longer line fills the width; the type ends on the right edge
	width = pixels * SCALE
	paths = []
	for line, baseline, advance in zip(LINES, BASELINES, widths):
		data, _ = outline.text_path(font, line, SIZE, width - advance, baseline)
		paths.append('<path d="%s" fill="%s"/>' % (data, ink))
	height = HEIGHT * SCALE
	title = "Afterglow additions copyright for the ReactOS boot screen"
	return pixels, HEAD % (width, height, pixels) + '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n<title>%s</title>\n<rect width="%d" height="%d" fill="%s"/>\n%s\n</svg>\n' % (
		width, height, width, height, title, width, height, backdrop, "\n".join(paths))


def main():
	if len(sys.argv) not in (2, 3):
		sys.exit("usage: gen_copyright.py OUT_DIR [FONT_DIR]")
	pixels, text = master(find_font_dir(sys.argv[2] if len(sys.argv) == 3 else None))
	os.makedirs(sys.argv[1], exist_ok=True)
	with open(os.path.join(sys.argv[1], "copyright.svg"), "w", encoding="utf-8") as handle:
		handle.write(text)
	print("copyright master %d x %d" % (pixels, HEIGHT))


if __name__ == "__main__":
	main()
