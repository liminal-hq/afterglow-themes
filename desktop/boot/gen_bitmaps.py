#!/usr/bin/env python3
# Draw the other ReactOS boot screen bitmaps as masters: the progress frame, the rotating line, the "safe to turn off" message, the
# hibernation bar, the text-mode header, footer and square-cell bars. Writes bitmaps/NAME.svg (flat pixel art in palette colours, 4x) and, for
# a bitmap that carries type, bitmaps/NAME-type.svg (the type alone, outlined, cream on clear).
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
#   python3 gen_bitmaps.py OUT_DIR [FONT_DIR]
#
# Every bitmap keeps the size of the stock file it replaces, because the kernel lays the screen out from those sizes (scripts/check-boot-screen.py
# in the fork checks the layout). All of them are drawn in the 16 colours of palette.json, the same palette as the logo: the kernel draws the
# progress frame, rotating line, footer and square-cell bars with their own palette zeroed, so their indices mean the logo's colours. The type is
# outlined from DejaVu Sans with desktop/dialogs/outline.py, so no font is needed to render. Deterministic: no randomness, no clock.
import importlib.util
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 4
HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<!--
Afterglow boot screen bitmap master: %s

(c) Copyright 2026 Liminal HQ, Scott Morris
SPDX-License-Identifier: Apache-2.0 OR MIT

Drawn at 4x (%d x %d) in the colours of palette.json; render.py makes the %d x %d, 16-colour, RLE4 bitmap the kernel draws.
-->
"""


def load(name, path):
	spec = importlib.util.spec_from_file_location(name, path)
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


def find_font_dir(argument):
	for folder in ([argument] if argument else []) + ["/usr/share/fonts/TTF", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/usr/share/fonts/dejavu-sans-fonts"]:
		if os.path.exists(os.path.join(folder, "DejaVuSans.ttf")):
			return folder
	sys.exit("gen_bitmaps.py: DejaVuSans.ttf not found; pass its folder as FONT_DIR")


class Canvas:
	"""A grid of palette indices, row by row from the top."""

	def __init__(self, width, height, fill=0):
		self.w, self.h = width, height
		self.px = [[fill] * width for _ in range(height)]

	def set(self, x, y, index):
		if 0 <= x < self.w and 0 <= y < self.h:
			self.px[y][x] = index

	def rect(self, x0, y0, x1, y1, index):
		"""Fills x0 <= x < x1, y0 <= y < y1."""
		for y in range(max(y0, 0), min(y1, self.h)):
			for x in range(max(x0, 0), min(x1, self.w)):
				self.px[y][x] = index

	def svg(self, title, palette):
		out = []
		for y, row in enumerate(self.px):
			x = 0
			while x < self.w:
				run = 1
				while x + run < self.w and row[x + run] == row[x]:
					run += 1
				out.append('<rect x="%d" y="%d" width="%d" height="1" fill="%s"/>' % (x, y, run, palette[row[x]]))
				x += run
		body = "\n".join(out)
		return HEAD % (title, self.w * SCALE, self.h * SCALE, self.w, self.h) + (
			'<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" shape-rendering="crispEdges">\n<title>%s</title>\n'
			'%s\n</svg>\n') % (self.w * SCALE, self.h * SCALE, self.w, self.h, title, body)


def text_svg(title, width, height, paths, ink, weight=0):
	"""The type layer; weight is a stroke added round each outline, in master units (4 per pixel), to keep thin strokes whole at 1x."""
	head = HEAD % (title + ", type", width * SCALE, height * SCALE, width, height)
	stroke = ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (ink, weight) if weight else ""
	body = "\n".join('<path d="%s" fill="%s"%s/>' % (data, ink, stroke) for data in paths)
	return head + '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n<title>%s, type</title>\n%s\n</svg>\n' % (
		width * SCALE, height * SCALE, width * SCALE, height * SCALE, title, body)


# ---- the pictures ---------------------------------------------------------------------------------------------------------------------------------
def frame(width, height=15, hole=(8, 1, 129, 13)):
	"""The progress frame: a dusk pill whose ends carry the colour and whose well (palette index 0) is where the kernel fills the bar. The well
	keeps the stock position, 8 px in from the left, one row down, 121 x 12 (the kernel fills 259, 352 to 380, 363 on the screen)."""
	c = Canvas(width, height, 0)
	radius = 7.0
	cx_left, cx_right, cy = radius, width - 1 - radius, (height - 1) / 2

	def inside(x, y, grow=0.0):
		dx = max(cx_left - x, 0, x - cx_right)
		return dx * dx + (y - cy) ** 2 <= (radius + grow) ** 2

	ramp = [5, 6, 7, 8, 9, 10]  # night to rose, from the top of the pill down
	for y in range(height):
		for x in range(width):
			if inside(x, y, 0.45):
				edge = not inside(x, y, -0.9)
				step = min(int(y * len(ramp) / height), len(ramp) - 1)
				c.px[y][x] = 12 if (edge and y <= 1) else (13 if y == 0 else ramp[step]) if not edge else (11 if y >= height - 2 else 12 if y <= 1 else 9)
	left, top, right, bottom = hole
	c.rect(left, top, right, bottom, 0)
	# a pale gold lip on the well's top edge, so the bar looks set into the plate
	c.rect(left, top - 1, right, top, 14)
	c.rect(left - 1, top, left, bottom, 11)
	c.rect(right, top, right + 1, bottom, 11)
	c.rect(left, bottom, right, bottom + 1, 10)
	return c


def line():
	"""The rotating line: a horizon glow, brightest in the middle and fading to the backdrop at both ends. The kernel slides it along the
	bottom of the screen and wraps it round, so the ends are the backdrop and the line has no seam. One brightness ramp serves every row (the
	outer rows are the same ramp a few steps down), so the steps line up across the rows."""
	c = Canvas(640, 6, 0)
	ramp = [0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
	drops = {0: 9, 1: 5, 2: 0, 3: 0, 4: 5, 5: 9}
	for x in range(640):
		t = 1 - abs(x - 319.5) / 319.5  # 0 at the ends, 1 in the middle
		level = int(round((t ** 1.6) * (len(ramp) - 1)))
		for y, drop in drops.items():
			c.set(x, y, ramp[max(level - drop, 0)])
	return c


def cells():
	"""The square-cell bar: one 22 x 9 piece of three gold cells, drawn in the boot palette (used only by the square-cell animation)."""
	c = Canvas(22, 9, 0)
	for i in range(3):
		x = i * 8
		c.rect(x, 1, x + 6, 8, 12)
		c.rect(x, 1, x + 6, 2, 14)
		c.rect(x, 7, x + 6, 8, 11)
	return c


def header():
	"""The text-mode header, 640 x 55: a dusk sky over the screen's own dusk (palette index 7), a half-set sun on a gold horizon at the right."""
	c = Canvas(640, 55, 7)
	bands = [(0, 3), (8, 4), (16, 5), (24, 6), (32, 7), (40, 8)]
	for y0, index in bands:
		c.rect(0, y0, 640, y0 + 8, index)
	c.rect(0, 48, 640, 52, 9)
	c.rect(0, 52, 640, 54, 10)
	c.rect(0, 51, 640, 52, 11)
	c.rect(0, 54, 640, 55, 7)
	# the sun, half set, with a lit cap
	sx, sy, r = 566, 51, 22
	for y in range(sy - r, sy + 1):
		for x in range(sx - r, sx + r + 1):
			d = (x + 0.5 - sx) ** 2 + (y + 0.5 - sy) ** 2
			if d <= r * r:
				c.set(x, y, 14 if d <= (r - 8) ** 2 and y < sy - 12 else 13 if d <= (r - 2) ** 2 else 12)
	c.rect(sx - 40, sy, sx + 41, sy + 1, 14)
	c.rect(0, sy, sx - 40, sy + 1, 11)
	c.rect(sx + 41, sy, 640, sy + 1, 11)
	return c


def footer():
	"""The text-mode footer, 640 x 3, drawn over the footer's near-black fill: a gold hairline on top."""
	c = Canvas(640, 3, 1)
	c.rect(0, 0, 640, 1, 12)
	c.rect(0, 1, 640, 2, 11)
	return c


def hibernate():
	"""Hibernating: the word on the left (type layer) and a frame on the right, 278 x 15."""
	c = Canvas(278, 15, 0)
	f = frame(178, 15, hole=(8, 1, 169, 13))
	for y in range(15):
		for x in range(178):
			c.px[y][x + 100] = f.px[y][x]
	return c


def main():
	if len(sys.argv) not in (2, 3):
		sys.exit("usage: gen_bitmaps.py OUT_DIR [FONT_DIR]")
	out = sys.argv[1]
	os.makedirs(out, exist_ok=True)
	with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as f:
		palette = [e["rgb"] for e in json.load(f)["entries"]]
	outline = load("outline", os.path.join(HERE, "..", "dialogs", "outline.py"))
	font = outline.Font(os.path.join(find_font_dir(sys.argv[2] if len(sys.argv) == 3 else None), "DejaVuSans.ttf"))

	def write(name, text):
		with open(os.path.join(out, name), "w", encoding="utf-8") as handle:
			handle.write(text)

	for name, canvas, title in (("progress", frame(138), "the progress frame"), ("line", line(), "the rotating line"), ("bar", cells(), "the square-cell bar"),
			("header", header(), "the text-mode header"), ("footer", footer(), "the text-mode footer"), ("hibernate", hibernate(), "the hibernation bar")):
		write(name + ".svg", canvas.svg("Afterglow boot screen: " + title, palette))

	# the shutdown message: 213 x 11, the stock bitmap's size, cream type on the backdrop
	message = "It is now safe to turn off your computer."
	size = 9.6 * SCALE
	data, advance = outline.text_path(font, message, size, 0, 0)
	fit = size * (211 * SCALE) / advance  # fill the stock bitmap's width, with a pixel to spare on each side
	data, advance = outline.text_path(font, message, fit, 1 * SCALE, 8.4 * SCALE)
	shutdown = Canvas(213, 11, 0)
	write("shutdown.svg", shutdown.svg("Afterglow boot screen: the shutdown message", palette))
	write("shutdown-type.svg", text_svg("Afterglow boot screen: the shutdown message", 213, 11, [data], palette[15], 1.2))

	# the hibernation word, left of the frame
	data, advance = outline.text_path(font, "Hibernating...", 9.8 * SCALE, 1 * SCALE, 11.2 * SCALE)
	write("hibernate-type.svg", text_svg("Afterglow boot screen: the hibernation bar", 278, 15, [data], palette[15], 1.2))

	# the text-mode header: the wordmark and its line
	word, wadv = outline.text_path(font, "Afterglow", 27 * SCALE, 28 * SCALE, 29 * SCALE, tracking=0.4 * SCALE)
	sub, sadv = outline.text_path(font, "FOR REACTOS  ·  UNOFFICIAL REMASTER", 9.5 * SCALE, 30 * SCALE, 46.5 * SCALE, tracking=1.0 * SCALE)
	write("header-type.svg", text_svg("Afterglow boot screen: the text-mode header", 640, 55, [word], palette[15]))
	write("header-line-type.svg", text_svg("Afterglow boot screen: the text-mode header's line", 640, 55, [sub], palette[13], 1.4))
	print("boot bitmap masters written")


if __name__ == "__main__":
	main()
