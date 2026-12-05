#!/usr/bin/env python3
# Afterglow icons, icon sweep: the games. The Applications Manager's "Games and Fun" category, and hand-placed 16 px frames for the three
# games ReactOS 0.4.16 ships (Solitaire, Spider Solitaire and Minesweeper, drawn in gen_v2.py).
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace, so every icon here is
# drawn by set E's Pen with the same materials, plate, profiles and contact shadows. "Games and Fun" (rapps.exe 56) borrowed Solitaire's
# cards, so the category list and the Solitaire entry inside it showed the same picture; it gets its own: two paper dice on the plate, one
# metaphor, nothing a card game claims. The three game icons keep their masters; at 16 px they fell back to the generic downscale, where
# Solitaire and Spider were two violet smudges, so each gets a frame placed by hand: the card back and the front card with a red heart or
# a dark spider, and the mine on its board. Deterministic: no randomness, no clock, no environment input.
import math

# Filled in by register(): the helpers and colours of gen_e.py, under the names set E uses.
SHARED = ("MATS", "SHADOW", "SKY1", "poly", "rot", "circ", "_n")

ICONS = []  # (id, kind, tier, draw, label, group)
ART16 = {}  # id -> 16 rows of 16 characters, in hint16_v2.py's alphabet


def icon(icon_id, label, group):
	def register_draw(draw):
		ICONS.append((icon_id, "tile", "tile", draw, label, group))
		return draw
	return register_draw


def die(pen, cx, cy, size, angle, pips):
	"""A paper die, rounded, turned by `angle` degrees, with dark pips at the given (column, row) cells of a 3 x 3 grid."""
	half = size / 2
	corners = rot([(cx - half, cy - half), (cx + half, cy - half), (cx + half, cy + half), (cx - half, cy + half)], angle, cx, cy)
	pen.shadow(cx - half, cx + half, cy + half, SHADOW["lift"])
	pen.face(poly(corners, size * 0.22), MATS["paper"])
	step, radius = size * 0.27, size * 0.095
	c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
	for column, row in pips:
		dx, dy = (column - 1) * step, (row - 1) * step
		pen.fill(circ(cx + dx * c - dy * s, cy + dx * s + dy * c, radius), SKY1)


@icon("games", "Games and Fun", "Programs")
def draw_games(pen):
	die(pen, 19, 19.5, 15, -14, [(0, 0), (1, 1), (2, 2)])
	die(pen, 29.5, 29, 15, 9, [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)])


# ---- hand-placed 16 px frames ------------------------------------------------------------------------------------------------------------------
# hint16_v2.py's alphabet: K and k the plate, V and v violet, * purple 200, P and p paper, M and m device front, d dusk, + red 200, 4 paper 900,
# 5 sky 1, 6 sky 4, 8 dark.
def plate16():
	rows = [list("." * 16) for _ in range(16)]
	for y in range(1, 15):
		for x in range(1, 15):
			if (x in (1, 14)) and (y in (1, 14)):
				continue
			rows[y][x] = "K" if (y == 1 or x == 1) else "k"
	return rows


def put(rows, left, top, block):
	for row_index, row in enumerate(block):
		for column_index, character in enumerate(row):
			if character != ".":
				rows[top + row_index][left + column_index] = character
	return rows


CARD_BACK = [
	"VVVVVV",
	"V*v*vV",
	"Vv*v*V",
	"V*v*vV",
	"Vv*v*V",
	"V*v*vV",
	"Vv*v*V",
	"V*v*vV",
	"VVVVVV",
]


def front_card(mark):
	card = ["PPPPPPP"] + ["Ppppppp"[:6] + "P" for _ in range(7)] + ["PPPPPPP"]
	card = [list(row) for row in card]
	for row_index, row in enumerate(mark):
		for column_index, character in enumerate(row):
			if character != ".":
				card[2 + row_index][1 + column_index] = character
	return ["".join(row) for row in card]


HEART = [
	".+.+.",
	"+++++",
	"+++++",
	".+++.",
	"..+..",
]
SPIDER = [
	"5.5.5",
	".555.",
	"55555",
	".555.",
	"5.5.5",
]

ART16["sol"] = ["".join(row) for row in put(put(plate16(), 3, 3, CARD_BACK), 6, 4, front_card(HEART))]
ART16["spider"] = ["".join(row) for row in put(put(plate16(), 3, 3, CARD_BACK), 6, 4, front_card(SPIDER))]
ART16["winmine"] = ["".join(row) for row in put(plate16(), 3, 3, [
	"MMMMMMMMMM",
	"Mmmm88mmmM",
	"Mm8m88m8mM",
	"MmmddddmmM",
	"M88d4dd88M",
	"M88dddd88M",
	"MmmddddmmM",
	"Mm8m88m8mM",
	"Mmmm88mmmM",
	"MMMMMMMMMM",
])]
ART16["games"] = ["".join(row) for row in put(put(plate16(), 2, 2, [
	"PPPPPP",
	"P8pppP",
	"PpppPP",
	"Ppp8pP",
	"PppppP",
	"PPPPPP",
]), 7, 7, [
	"PPPPPPP",
	"P8ppp8P",
	"PpppppP",
	"Ppp8ppP",
	"PpppppP",
	"P8ppp8P",
	"PPPPPPP",
])]


def register(gen):
	"""Bind set E's helpers, add "Games and Fun" to gen_e.py's inventory, and add the hand-placed 16 px frames to hint16_v2.py's table."""
	globals().update({name: getattr(gen, name) for name in SHARED})
	listings = {name: items for name, items in gen.GROUPS}
	for icon_id, kind, tier, draw, label, group in ICONS:
		gen.I[icon_id] = (kind, tier, draw)
		listings[group].append((icon_id, label))
		if hasattr(gen, "LABEL"):
			gen.LABEL[icon_id] = label
	for icon_id, rows in ART16.items():
		assert len(rows) == 16 and all(len(row) == 16 for row in rows), icon_id
		gen.V16.ART[icon_id] = rows
		if icon_id not in gen.HINTED:
			gen.HINTED.append(icon_id)
