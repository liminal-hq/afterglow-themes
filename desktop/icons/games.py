#!/usr/bin/env python3
# Minesweeper's board, drawn pixel by pixel: the faces, the LED digits and the tiles. Called by render.py, which calls write(bmp_dir).
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Three bitmaps, each a stack of cells the game copies with BitBlt (no mask, no key), 4-bit with a 16-entry table like the stock files:
#   minesweeper-faces  24 x 120: five 24 x 24 faces, in the game's order: pressed smile, cool, dead, surprised, smile
#   minesweeper-leds   13 x 276: twelve 13 x 23 cells: the digits 0 to 9, the minus sign and the dark blank (the game draws 12 px of each)
#   minesweeper-mines  16 x 256: sixteen 16 x 16 tiles: revealed and empty, the numbers 1 to 8, the raised tile, the flag, the question mark, the
#                      exploded mine, a wrongly flagged mine, a mine, and the pressed question mark
# The language is the icon set's: a dusk plate with a gold body and a dark gold edge, a rose flag, indigo ink. The numbers keep the stock hue order
# (blue, green, red, navy, maroon, teal, ink, grey) because players read the game by those colours. Deterministic: no randomness, no clock.
import math
import struct

CREAM = (212, 208, 200)
HI = (251, 250, 246)
SHADE = (143, 141, 166)  # indigo 400
DARK = (95, 93, 120)  # indigo 500
INK = (26, 24, 40)  # indigo 800
GOLD = (255, 170, 64)
GOLD_LIT = (255, 208, 142)
GOLD_EDGE = (125, 84, 34)
ROSE = (244, 63, 94)
ROSE_EDGE = (120, 33, 49)
NIGHT = (20, 22, 52)
UNLIT = (58, 42, 52)
NUMBERS = {1: (58, 111, 224), 2: (46, 139, 87), 3: ROSE, 4: (42, 47, 143), 5: ROSE_EDGE, 6: (31, 138, 138), 7: INK, 8: SHADE}


class Grid:
	def __init__(self, w, h, fill=None):
		self.w, self.h = w, h
		self.px = [[fill] * w for _ in range(h)]

	def put(self, x, y, colour):
		if 0 <= x < self.w and 0 <= y < self.h:
			self.px[y][x] = colour

	def rect(self, x0, y0, x1, y1, colour):
		for y in range(y0, y1):
			for x in range(x0, x1):
				self.put(x, y, colour)

	def disc(self, cx, cy, r, colour):
		for y in range(self.h):
			for x in range(self.w):
				if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
					self.put(x, y, colour)

	def line(self, x0, y0, x1, y1, colour):
		steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
		for i in range(steps + 1):
			self.put(int(math.floor(x0 + (x1 - x0) * i / steps)), int(math.floor(y0 + (y1 - y0) * i / steps)), colour)

	def paste(self, other, ox, oy):
		for y in range(other.h):
			for x in range(other.w):
				if other.px[y][x] is not None:
					self.put(ox + x, oy + y, other.px[y][x])


def raised(g, x0, y0, x1, y1, face=CREAM, width=2):
	g.rect(x0, y0, x1, y1, DARK)
	g.rect(x0, y0, x1 - 1, y1 - 1, HI if width == 2 else HI)
	g.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, SHADE if width == 2 else face)
	g.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, face)
	g.rect(x0, y0, x1 - 1, y0 + 1, HI)
	g.rect(x0, y0, x0 + 1, y1 - 1, HI)


# ---- the tiles (16 x 16) -------------------------------------------------------------------------------------------------------------------------
GLYPHS = {
	1: ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
	2: [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
	3: [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
	4: ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
	5: ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
	6: [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
	7: ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
	8: [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
}


def number(g, n, colour):
	rows = GLYPHS[n]
	for j, row in enumerate(rows):
		for i, c in enumerate(row):
			if c == "#":
				g.put(5 + i, 4 + j, colour)
				g.put(6 + i, 4 + j, colour)  # two pixels wide: the strokes read at 16 px


def flat(g, background=None):
	"""A revealed tile: a darker face with a one-pixel line on the top and left."""
	g.rect(0, 0, 16, 16, SHADE)
	g.rect(1, 1, 16, 16, background or CREAM)


def mine(g, body=INK):
	g.disc(8, 8, 4.6, body)
	for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)):
		g.line(8, 8, 8 + dx, 8 + dy, body)
	g.rect(5, 5, 7, 7, HI)


def tile(index):
	g = Grid(16, 16)
	if index == 0:
		flat(g)
	elif 1 <= index <= 8:
		flat(g)
		number(g, index, NUMBERS[index])
	elif index == 9:
		raised(g, 0, 0, 16, 16)
	elif index == 10:  # flag
		raised(g, 0, 0, 16, 16)
		g.rect(7, 3, 9, 11, INK)
		g.rect(4, 11, 12, 13, INK)
		g.rect(9, 3, 12, 6, ROSE)
		g.rect(9, 6, 11, 7, ROSE)
		g.rect(9, 3, 12, 4, rgb("#f995a6"))
	elif index == 11:  # question mark
		raised(g, 0, 0, 16, 16)
		question(g, INK)
	elif index == 12:  # exploded mine
		flat(g, ROSE)
		mine(g)
	elif index == 13:  # wrongly flagged: a mine crossed through
		flat(g)
		mine(g, SHADE)
		g.line(2, 2, 14, 14, ROSE)
		g.line(3, 2, 14, 13, ROSE)
		g.line(14, 2, 2, 14, ROSE)
		g.line(13, 2, 2, 13, ROSE)
	elif index == 14:  # a mine
		flat(g)
		mine(g)
	else:  # pressed question mark
		flat(g)
		question(g, INK)
	return g


def rgb(text):
	return tuple(int(text[i : i + 2], 16) for i in (1, 3, 5))


def question(g, colour):
	for x, y in ((6, 4), (7, 4), (8, 4), (9, 4), (5, 5), (6, 5), (9, 5), (10, 5), (9, 6), (10, 6), (8, 7), (9, 7), (7, 8), (8, 8), (7, 9), (8, 9), (7, 11), (8, 11), (7, 12), (8, 12)):
		g.put(x, y, colour)


# ---- the LED digits (13 x 23, 12 of the columns drawn) ----------------------------------------------------------------------------------------------
SEGMENTS = {0: "abcdef", 1: "bc", 2: "abdeg", 3: "abcdg", 4: "bcfg", 5: "acdfg", 6: "acdefg", 7: "abc", 8: "abcdefg", 9: "abcdfg"}


def segment(g, name, colour):
	if name == "a":
		g.rect(3, 2, 9, 4, colour)
	elif name == "g":
		g.rect(3, 10, 9, 12, colour)
	elif name == "d":
		g.rect(3, 19, 9, 21, colour)
	elif name == "f":
		g.rect(1, 3, 3, 10, colour)
	elif name == "b":
		g.rect(9, 3, 11, 10, colour)
	elif name == "e":
		g.rect(1, 12, 3, 19, colour)
	elif name == "c":
		g.rect(9, 12, 11, 19, colour)


def led(index):
	g = Grid(13, 23, NIGHT)
	lit = {10: "g", 11: ""}.get(index, SEGMENTS.get(index))
	for name in "abcdefg":
		segment(g, name, UNLIT)
	for name in lit:
		segment(g, name, GOLD)
	for name in lit:
		if name in "ag":
			g.rect(3, {"a": 2, "g": 10}[name], 9, {"a": 2, "g": 10}[name] + 1, GOLD_LIT)
	return g


# ---- the faces (24 x 24) ---------------------------------------------------------------------------------------------------------------------------
def face(index):
	g = Grid(24, 24, CREAM)
	pressed = index == 0
	if pressed:
		g.rect(0, 0, 24, 24, DARK)
		g.rect(1, 1, 24, 24, SHADE)
		g.rect(2, 2, 24, 24, CREAM)
		ox = 1
	else:
		raised(g, 0, 0, 24, 24)
		ox = 0
	cx = 12 + ox
	g.disc(cx, 12 + ox, 8.4, GOLD_EDGE)
	g.disc(cx, 12 + ox, 7.4, GOLD)
	g.disc(cx - 2.2, 9.2 + ox, 2.4, GOLD_LIT)
	kind = {0: "smile", 1: "cool", 2: "dead", 3: "ooh", 4: "smile"}[index]
	y = 12 + ox
	if kind == "smile":
		for x, yy in ((cx - 3, y - 3), (cx + 2, y - 3), (cx - 3, y - 2), (cx + 2, y - 2)):
			g.put(x, yy, INK)
		for x, yy in ((cx - 4, y + 2), (cx - 3, y + 3), (cx - 2, y + 4), (cx - 1, y + 4), (cx, y + 4), (cx + 1, y + 4), (cx + 2, y + 3), (cx + 3, y + 2)):
			g.put(x, yy, INK)
	elif kind == "cool":
		g.rect(cx - 6, y - 4, cx + 6, y - 1, INK)
		g.rect(cx - 5, y - 3, cx - 1, y - 1, NIGHT)
		g.rect(cx + 1, y - 3, cx + 5, y - 1, NIGHT)
		g.rect(cx - 5, y - 3, cx - 3, y - 2, DARK)
		g.rect(cx + 1, y - 3, cx + 3, y - 2, DARK)
		for x, yy in ((cx - 4, y + 2), (cx - 3, y + 3), (cx - 2, y + 4), (cx - 1, y + 4), (cx, y + 4), (cx + 1, y + 4), (cx + 2, y + 3), (cx + 3, y + 2)):
			g.put(x, yy, INK)
	elif kind == "dead":
		for ex in (cx - 3, cx + 2):
			g.put(ex - 1, y - 4, INK)
			g.put(ex + 1, y - 4, INK)
			g.put(ex, y - 3, INK)
			g.put(ex - 1, y - 2, INK)
			g.put(ex + 1, y - 2, INK)
		for x, yy in ((cx - 3, y + 4), (cx - 2, y + 3), (cx - 1, y + 3), (cx, y + 3), (cx + 1, y + 3), (cx + 2, y + 3), (cx + 3, y + 4)):
			g.put(x, yy, INK)
	else:  # ooh
		for x, yy in ((cx - 3, y - 3), (cx + 2, y - 3), (cx - 3, y - 2), (cx + 2, y - 2)):
			g.put(x, yy, INK)
		g.rect(cx - 1, y + 2, cx + 2, y + 5, INK)
		g.put(cx, y + 3, GOLD)
	return g


# ---- the writers (4-bit, uncompressed, no key: the game copies the cells with BitBlt) ---------------------------------------------------------------
def bmp4(g):
	table = []
	for row in g.px:
		for colour in row:
			if colour not in table:
				table.append(colour)
	if len(table) > 16:
		raise SystemExit("games.py: a 4-bit bitmap needs %d colours" % len(table))
	table += [(0, 0, 0)] * (16 - len(table))
	palette = b"".join(bytes((b, gr, r, 0)) for r, gr, b in table)
	pixels = bytearray()
	for y in range(g.h - 1, -1, -1):
		indices = [table.index(c) for c in g.px[y]]
		line = bytearray()
		for x in range(0, len(indices), 2):
			line.append((indices[x] << 4) | (indices[x + 1] if x + 1 < len(indices) else 0))
		pixels += line + bytes(-len(line) % 4)
	info = struct.pack("<IiiHHIIiiII", 40, g.w, g.h, 1, 4, 0, 0, 0, 0, 16, 0)
	offset = 14 + 40 + 64
	return b"BM" + struct.pack("<IHHI", offset + len(pixels), 0, 0, offset) + info + palette + bytes(pixels)


def stack(cells, w, h):
	g = Grid(w, h * len(cells))
	for i, cell in enumerate(cells):
		g.paste(cell, 0, i * h)
	return g


def files():
	return {
		"minesweeper-faces": bmp4(stack([face(i) for i in range(5)], 24, 24)),
		"minesweeper-leds": bmp4(stack([led(i) for i in range(12)], 13, 23)),
		"minesweeper-mines": bmp4(stack([tile(i) for i in range(16)], 16, 16)),
	}


def write(bmp_dir):
	for name, data in files().items():
		with open("%s/%s.bmp" % (bmp_dir, name), "wb") as f:
			f.write(data)
