#!/usr/bin/env python3
# The toolbar bitmaps of the programs, drawn pixel by pixel: Paint's tool box and text bar, WordPad's format bar and date button, Media Player's
# transport buttons and Sound Recorder's buttons. Imported by strips.py, which calls write(bmp_dir).
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Each glyph is a 1-bit silhouette (shapes on a 16 x 16 grid, or a 59 x 29 face for Sound Recorder) painted in the set's tokens: a gold body with
# a dark gold edge for objects, indigo ink for letters and outlines, rose for record and erase. There is no antialiasing, so the programs'
# colour keys cannot catch a half-covered pixel. The files keep the stock files' layout (cell size and count, key colour and depth):
#   paint-tools   256 x 16, 24-bit, 16 cells over magenta RGB(255, 0, 255), which Paint's image list masks
#   paint-fonts   64 x 16, 24-bit, four cells over magenta
#   wordpad-format  128 x 16, 4-bit with a 16-entry table, eight cells over RGB(192, 192, 192), which the toolbar maps to the button face
#   wordpad-date  16 x 16, 4-bit, one cell over RGB(192, 192, 192)
#   mplay-NAME    16 x 16, 24-bit over white RGB(255, 255, 255), which Media Player's image list masks (eight files)
#   sndrec-NAME[-dis]  59 x 29, 32-bit with no alpha: the whole button face in the classic cream, normal and disabled (ten files)
# Deterministic: no randomness, no clock, no environment input.
import math
import struct

CREAM = (212, 208, 200)
KEY_PAINT = (255, 0, 255)
KEY_WORDPAD = (192, 192, 192)
KEY_MPLAY = (255, 255, 255)


def rgb(text):
	return tuple(int(text[i : i + 2], 16) for i in (1, 3, 5))


INK = rgb("#2a2840")  # indigo 700
STEEL = rgb("#8f8da6")  # indigo 400
LIGHT = rgb("#e4e2ec")  # indigo 200
PAPER = rgb("#fbfaf6")
GOLD = rgb("#ffaa40")  # orange 200
GOLD_LIT = rgb("#ffd08e")
GOLD_EDGE = rgb("#7d5422")  # orange 500
ROSE = rgb("#f43f5e")
ROSE_EDGE = rgb("#782131")
PURPLE = rgb("#8a73ce")
SKY = rgb("#42396c")


class Grid:
	"""A w x h grid of RGB pixels or None (clear)."""

	def __init__(self, w=16, h=16):
		self.w, self.h = w, h
		self.px = [[None] * w for _ in range(h)]

	def put(self, x, y, colour):
		if 0 <= x < self.w and 0 <= y < self.h:
			self.px[y][x] = colour

	def mask(self, inside):
		return {(x, y) for y in range(self.h) for x in range(self.w) if inside(x + 0.5, y + 0.5)}

	def paint(self, cells, colour):
		for x, y in cells:
			self.put(x, y, colour)

	def solid(self, cells, fill, edge):
		"""The cells in `fill` with a one-pixel edge round them (four neighbours) in `edge`."""
		ring = {(x + dx, y + dy) for x, y in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - cells
		self.paint(ring, edge)
		self.paint(cells, fill)

	def line(self, x0, y0, x1, y1, colour, width=1):
		steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
		for i in range(steps + 1):
			x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
			for dx in range(width):
				for dy in range(width):
					self.put(int(math.floor(x)) + dx, int(math.floor(y)) + dy, colour)

	def rect(self, x0, y0, x1, y1, colour):
		for y in range(y0, y1):
			for x in range(x0, x1):
				self.put(x, y, colour)

	def outline(self, x0, y0, x1, y1, colour):
		self.rect(x0, y0, x1, y0 + 1, colour)
		self.rect(x0, y1 - 1, x1, y1, colour)
		self.rect(x0, y0, x0 + 1, y1, colour)
		self.rect(x1 - 1, y0, x1, y1, colour)

	def paste(self, other, ox, oy):
		for y in range(other.h):
			for x in range(other.w):
				if other.px[y][x] is not None:
					self.put(ox + x, oy + y, other.px[y][x])


def poly(points):
	"""A point-in-polygon test for a list of (x, y)."""
	def inside(x, y):
		hit = False
		for i in range(len(points)):
			(x0, y0), (x1, y1) = points[i], points[(i + 1) % len(points)]
			if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
				hit = not hit
		return hit
	return inside


def ellipse(cx, cy, rx, ry):
	return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def box(x0, y0, x1, y1):
	return lambda x, y: x0 <= x < x1 and y0 <= y < y1


def union(*tests):
	return lambda x, y: any(t(x, y) for t in tests)


# ---- Media Player (16 x 16 on white) -----------------------------------------------------------------------------------------------------------
def tri(x0, x1, cy, half, right=True):
	tip, base = (x1, x0) if right else (x0, x1)
	return poly([(base, cy - half), (tip, cy), (base, cy + half)])


def transport(kind):
	g = Grid()
	cy = 8
	if kind == "play":
		shapes = [tri(4, 13, cy, 5)]
	elif kind == "stop":
		shapes = [box(4, 4, 12, 12)]
	elif kind == "pause":
		shapes = [box(4, 3, 7, 13), box(9, 3, 12, 13)]
	elif kind == "eject":
		shapes = [poly([(2.5, 9), (8, 3), (13.5, 9)]), box(2.5, 10.5, 13.5, 13.5)]
	elif kind == "backward":  # to the start: a bar and one arrow pointing left
		shapes = [box(2.5, 3, 5, 13), tri(5.5, 13.5, cy, 5, right=False)]
	elif kind == "forward":  # to the end
		shapes = [tri(2.5, 10.5, cy, 5), box(11, 3, 13.5, 13)]
	elif kind == "seekback":
		shapes = [tri(1.5, 8.5, cy, 4.5, right=False), tri(8, 15, cy, 4.5, right=False)]
	elif kind == "seekforw":
		shapes = [tri(1, 8, cy, 4.5), tri(7.5, 14.5, cy, 4.5)]
	g.solid(g.mask(union(*shapes)), GOLD, GOLD_EDGE)
	return g


# ---- Paint's tool box (sixteen cells) ------------------------------------------------------------------------------------------------------------
def dashed(g, points, colour):
	"""A dashed outline through the points: two pixels on, one off."""
	n = 0
	for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
		steps = max(abs(x1 - x0), abs(y1 - y0))
		for i in range(steps):
			if n % 3 != 2:
				g.put(round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps), colour)
			n += 1


def tool(index):
	g = Grid()
	if index == 0:  # free-form select
		dashed(g, [(2, 8), (3, 4), (7, 2), (12, 4), (13, 8), (10, 12), (5, 13)], INK)
	elif index == 1:  # rectangle select
		dashed(g, [(1, 3), (14, 3), (14, 12), (1, 12)], INK)
	elif index == 2:  # eraser
		body = g.mask(poly([(2, 10), (9, 3), (14, 8), (7, 14), (3, 14)]))
		g.solid(body, ROSE, ROSE_EDGE)
		g.paint(g.mask(poly([(2, 10), (5, 7), (10, 12), (7, 14), (3, 14)])), PAPER)
	elif index == 3:  # fill: a tilted bucket and a drop
		g.solid(g.mask(poly([(2, 7), (7, 2), (12, 7), (7, 12)])), PURPLE, INK)
		g.paint(g.mask(poly([(3, 7), (7, 3), (11, 7), (7, 8)])), LIGHT)
		g.solid(g.mask(union(ellipse(13, 12, 1.6, 2), box(12, 9, 14, 11))), GOLD, GOLD_EDGE)
	elif index == 4:  # colour picker: a pipette
		g.line(4, 12, 11, 5, INK, 2)
		g.solid(g.mask(box(10, 2, 14, 6)), GOLD, GOLD_EDGE)
		g.put(3, 13, INK)
		g.put(2, 14, INK)
	elif index == 5:  # magnifier
		g.paint(g.mask(lambda x, y: 3.1 <= math.hypot(x - 6.5, y - 6.5) <= 5.2), INK)
		g.paint(g.mask(lambda x, y: math.hypot(x - 6.5, y - 6.5) < 3.1), LIGHT)
		g.line(10, 10, 14, 14, GOLD_EDGE, 2)
	elif index == 6:  # pencil
		body = g.mask(poly([(11, 1), (14, 4), (6, 12), (2, 13), (3, 9)]))
		g.solid(body, GOLD, GOLD_EDGE)
		g.paint(g.mask(poly([(3, 9), (6, 12), (2, 13)])), GOLD_LIT)
		g.put(2, 13, INK)
	elif index == 7:  # brush
		g.line(13, 2, 7, 8, GOLD_EDGE, 2)
		g.solid(g.mask(poly([(7, 7), (9, 9), (6, 13), (2, 14), (3, 10)])), PURPLE, INK)
	elif index == 8:  # airbrush: a can and a spray of dots
		g.solid(g.mask(box(6, 6, 12, 14)), STEEL, INK)
		g.solid(g.mask(box(7, 3, 11, 6)), GOLD, GOLD_EDGE)
		for x, y in ((2, 3), (4, 5), (2, 7), (4, 2), (1, 5)):
			g.put(x, y, ROSE)
	elif index == 9:  # text
		g.line(3, 13, 8, 2, INK, 2)
		g.line(8, 2, 13, 13, INK, 2)
		g.rect(5, 9, 12, 11, INK)
	elif index == 10:  # line
		g.line(2, 13, 13, 2, INK, 2)
	elif index == 11:  # curve
		pts = [(2, 12), (3, 6), (6, 3), (9, 6), (10, 10), (13, 12), (14, 4)]
		for p, q in zip(pts, pts[1:]):
			g.line(p[0], p[1], q[0], q[1], INK, 1)
	elif index == 12:  # rectangle
		g.rect(2, 4, 14, 13, LIGHT)
		g.outline(2, 4, 14, 13, INK)
	elif index == 13:  # polygon
		pts = [(2, 12), (3, 5), (8, 2), (13, 6), (12, 12)]
		g.paint(g.mask(poly(pts)), LIGHT)
		dashed_pts = pts
		for p, q in zip(dashed_pts, dashed_pts[1:] + dashed_pts[:1]):
			g.line(p[0], p[1], q[0], q[1], INK, 1)
	elif index == 14:  # ellipse
		g.paint(g.mask(ellipse(8, 8.5, 6.5, 4.5)), LIGHT)
		g.paint(g.mask(lambda x, y: 0.82 <= ((x - 8) / 6.8) ** 2 + ((y - 8.5) / 4.8) ** 2 <= 1.12), INK)
	elif index == 15:  # rounded rectangle
		g.rect(2, 4, 14, 13, LIGHT)
		g.outline(2, 4, 14, 13, INK)
		for x, y in ((2, 4), (13, 4), (2, 12), (13, 12)):
			g.put(x, y, None)
		for x, y in ((3, 5), (12, 5), (3, 11), (12, 11)):
			g.put(x, y, INK)
	return g


# ---- letters ------------------------------------------------------------------------------------------------------------------------------------
LETTERS = {
	"A": ["..##..", ".#..#.", ".#..#.", "######", "#....#", "#....#", "#....#"],
	"B": ["#####.", "#....#", "#....#", "#####.", "#....#", "#....#", "#####."],
	"I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
	"U": ["#....#", "#....#", "#....#", "#....#", "#....#", "#....#", ".####."],
}


def letter(g, ch, x, y, colour, bold=False, italic=False):
	rows = LETTERS[ch]
	for j, row in enumerate(rows):
		slant = (len(rows) - 1 - j) // 3 if italic else 0
		for i, c in enumerate(row):
			if c == "#":
				g.put(x + i + slant, y + j, colour)
				if bold:
					g.put(x + i + slant + 1, y + j, colour)


def fonts(index):
	g = Grid()
	if index == 0:
		letter(g, "A", 4, 3, INK, bold=True)
	elif index == 1:
		letter(g, "A", 3, 3, INK, italic=True)
	elif index == 2:
		letter(g, "A", 5, 2, INK)
		g.rect(3, 12, 13, 14, GOLD_EDGE)
	elif index == 3:  # vertical text: a page with a column of letters
		g.solid(g.mask(box(3, 1, 13, 15)), PAPER, INK)
		for y in (3, 6, 9):
			g.rect(5, y, 11, y + 1, STEEL)
		g.rect(5, 12, 8, 13, INK)
	return g


# ---- WordPad ------------------------------------------------------------------------------------------------------------------------------------
def wordpad(index):
	g = Grid()
	if index == 0:
		letter(g, "B", 4, 4, INK, bold=True)
	elif index == 1:
		letter(g, "I", 5, 4, INK, italic=True)
	elif index == 2:
		letter(g, "U", 5, 3, INK)
		g.rect(4, 12, 12, 13, GOLD_EDGE)
	elif index == 3:  # colour: three overlapping squares
		g.solid(g.mask(box(2, 2, 9, 9)), PURPLE, INK)
		g.solid(g.mask(box(7, 5, 14, 12)), ROSE, ROSE_EDGE)
		g.solid(g.mask(box(4, 8, 11, 14)), GOLD, GOLD_EDGE)
	elif index in (4, 5, 6):  # left, centre, right
		widths = (10, 6, 10, 6, 10)
		for n, w in enumerate(widths):
			x = {4: 3, 5: 8 - w // 2, 6: 13 - w}[index]
			g.rect(x, 3 + n * 2, x + w, 4 + n * 2, INK)
	elif index == 7:  # bullets
		for n in range(3):
			g.solid(g.mask(box(2, 3 + n * 4, 4, 5 + n * 4)), GOLD, GOLD_EDGE)
			g.rect(6, 3 + n * 4, 14, 4 + n * 4, INK)
	return g


def wordpad_date():
	g = Grid()
	g.solid(g.mask(box(2, 2, 11, 12)), PAPER, INK)
	g.rect(3, 3, 10, 5, SKY)
	g.rect(4, 7, 9, 8, STEEL)
	g.rect(4, 9, 8, 10, STEEL)
	g.solid(g.mask(ellipse(11.5, 11.5, 3.2, 3.2)), GOLD, GOLD_EDGE)
	g.line(11, 9, 11, 11, INK)
	g.line(11, 11, 13, 11, INK)
	return g


# ---- Sound Recorder (59 x 29 buttons) ------------------------------------------------------------------------------------------------------------
def button(kind, disabled):
	g = Grid(59, 29)
	g.rect(0, 0, 59, 29, CREAM)
	cx, cy = 29.5, 14.5
	if kind == "start":
		shapes = [box(cx - 8, cy - 6, cx - 5.5, cy + 6), tri(cx - 4.5, cx + 2, cy, 6, right=False), tri(cx + 1.5, cx + 8, cy, 6, right=False)]
	elif kind == "end":
		shapes = [tri(cx - 8, cx - 1.5, cy, 6), tri(cx - 2, cx + 4.5, cy, 6), box(cx + 5.5, cy - 6, cx + 8, cy + 6)]
	elif kind == "play":
		shapes = [tri(cx - 5, cx + 7, cy, 7)]
	elif kind == "stop":
		shapes = [box(cx - 6, cy - 6, cx + 6, cy + 6)]
	else:
		shapes = []
	if kind == "rec":
		disc = g.mask(ellipse(cx, cy, 7.2, 7.2))
		if disabled:
			g.solid(disc, STEEL, LIGHT)
		else:
			g.solid(disc, ROSE, ROSE_EDGE)
			g.paint(g.mask(ellipse(cx - 2.5, cy - 2.8, 2.2, 1.6)), rgb("#f995a6"))
		return g
	cells = g.mask(union(*shapes))
	if disabled:
		g.paint({(x + 1, y + 1) for x, y in cells}, PAPER)
		g.paint(cells, STEEL)
	else:
		g.solid(cells, GOLD, GOLD_EDGE)
	return g


# ---- writers ------------------------------------------------------------------------------------------------------------------------------------
def rows_bottom_up(g, key):
	for y in range(g.h - 1, -1, -1):
		yield [g.px[y][x] if g.px[y][x] is not None else key for x in range(g.w)]


def header(width, height, bits, size, colours=0):
	info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, bits, 0, 0, 0, 0, colours, 0)
	return info


def file(info, palette, pixels):
	offset = 14 + len(info) + len(palette)
	return b"BM" + struct.pack("<IHHI", offset + len(pixels), 0, 0, offset) + info + palette + pixels


def bmp24(g, key):
	pixels = bytearray()
	for row in rows_bottom_up(g, key):
		line = b"".join(bytes((b, gr, r)) for r, gr, b in row)
		pixels += line + bytes(-len(line) % 4)
	return file(header(g.w, g.h, 24, 0), b"", bytes(pixels))


def bmp32(g):
	pixels = b"".join(bytes((b, gr, r, 255)) for row in rows_bottom_up(g, CREAM) for r, gr, b in row)
	return file(header(g.w, g.h, 32, 0), b"", pixels)


def bmp4(g, key):
	"""4-bit uncompressed with a 16-entry table: the key first, then every other colour in order of first use."""
	table = [key]
	for row in rows_bottom_up(g, key):
		for colour in row:
			if colour not in table:
				table.append(colour)
	if len(table) > 16:
		raise SystemExit("programs.py: a 4-bit bitmap needs more than 16 colours")
	table += [(0, 0, 0)] * (16 - len(table))
	palette = b"".join(bytes((b, gr, r, 0)) for r, gr, b in table)
	pixels = bytearray()
	for row in rows_bottom_up(g, key):
		indices = [table.index(c) for c in row]
		line = bytearray()
		for x in range(0, len(indices), 2):
			line.append((indices[x] << 4) | (indices[x + 1] if x + 1 < len(indices) else 0))
		pixels += line + bytes(-len(line) % 4)
	return file(header(g.w, g.h, 4, 0, 16), palette, bytes(pixels))


def strip(cells):
	g = Grid(16 * len(cells), 16)
	for i, cell in enumerate(cells):
		g.paste(cell, i * 16, 0)
	return g


def files():
	"""name -> bytes of every bitmap this module writes."""
	out = {
		"paint-tools": bmp24(strip([tool(i) for i in range(16)]), KEY_PAINT),
		"paint-fonts": bmp24(strip([fonts(i) for i in range(4)]), KEY_PAINT),
		"wordpad-format": bmp4(strip([wordpad(i) for i in range(8)]), KEY_WORDPAD),
		"wordpad-date": bmp4(wordpad_date(), KEY_WORDPAD),
	}
	for kind in ("play", "stop", "eject", "backward", "seekback", "seekforw", "forward", "pause"):
		out["mplay-" + kind] = bmp24(transport(kind), KEY_MPLAY)
	for kind in ("start", "end", "play", "stop", "rec"):
		out["sndrec-" + kind] = bmp32(button(kind, False))
		out["sndrec-" + kind + "-dis"] = bmp32(button(kind, True))
	return out


def write(bmp_dir):
	for name, data in files().items():
		with open("%s/%s.bmp" % (bmp_dir, name), "wb") as f:
			f.write(data)
