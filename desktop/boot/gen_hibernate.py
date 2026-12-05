#!/usr/bin/env python3
# Draw Afterglow's hibernate strip for the ReactOS kernel as a vector master: hibernate.svg.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
#   python3 gen_hibernate.py OUT_DIR [FONT_DIR]
#
# "Hibernating..." in the face of Afterglow's copyright line (DejaVu Sans, outlined with desktop/dialogs/outline.py, so no font is needed to
# render it) beside an empty box, in a bitmap 278 x 15 like the one it replaces (IDB_HIBERNATE_BAR, which the kernel carries but never
# draws). The master is at 4x on the backdrop (palette index 0): the type is cream (index 15) and the box's one pixel frame is bright gold
# (index 13), so render.py can keep to the three indices 0, 13 and 15 and leave no fringe. The word stays English, as ReactOS's does.
# Deterministic: no randomness, no clock and no environment input other than the font file.
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 4
WIDTH, HEIGHT = 278, 15
TEXT = "Hibernating…"
BOX_LEFT = 100  # the box runs from here to the right edge; render.py splits the type from the box at this column
SIZE = 11 * SCALE
BASELINE = 11.5 * SCALE
HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<!--
Afterglow hibernate strip for the ReactOS kernel

(c) Copyright 2026 Liminal HQ, Scott Morris
SPDX-License-Identifier: Apache-2.0 OR MIT

Master at 4x (1112 x 60) of the 278 x 15, 16-colour bitmap IDB_HIBERNATE_BAR. Backdrop is palette index 0, the type is index 15 and the
box frame is index 13; the type is outlined from DejaVu Sans (the DejaVu font licence allows embedding outlines), so no font is needed
to render it. The box starts at x 100 (400 here) and is a one pixel frame around an empty inside.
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
	sys.exit("gen_hibernate.py: DejaVuSans.ttf not found; pass its folder as FONT_DIR")


def master(font_dir):
	outline = load("outline", os.path.join(HERE, "..", "dialogs", "outline.py"))
	font = outline.Font(os.path.join(font_dir, "DejaVuSans.ttf"))
	with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as f:
		entries = json.load(f)["entries"]
	backdrop, gold, ink = entries[0]["rgb"], entries[13]["rgb"], entries[15]["rgb"]
	data, _ = outline.text_path(font, TEXT, SIZE, 0, BASELINE)
	width, height = WIDTH * SCALE, HEIGHT * SCALE
	left = BOX_LEFT * SCALE
	frame = SCALE
	box = '<path fill="%s" fill-rule="evenodd" d="M%d 0H%dV%dH%dZM%d %dH%dV%dH%dZ"/>' % (
		gold, left, width, height, left, left + frame, frame, width - frame, height - frame, left + frame)
	return HEAD + '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n<title>Afterglow hibernate strip</title>\n<rect width="%d" height="%d" fill="%s"/>\n<path d="%s" fill="%s"/>\n%s\n</svg>\n' % (
		width, height, width, height, width, height, backdrop, data, ink, box)


def main():
	if len(sys.argv) not in (2, 3):
		sys.exit("usage: gen_hibernate.py OUT_DIR [FONT_DIR]")
	text = master(find_font_dir(sys.argv[2] if len(sys.argv) == 3 else None))
	os.makedirs(sys.argv[1], exist_ok=True)
	with open(os.path.join(sys.argv[1], "hibernate.svg"), "w", encoding="utf-8") as handle:
		handle.write(text)
	print("hibernate master %d x %d" % (WIDTH, HEIGHT))


if __name__ == "__main__":
	main()
