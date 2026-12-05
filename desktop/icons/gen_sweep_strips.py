#!/usr/bin/env python3
# Afterglow icons, bitmap sweep, WP-BMP-C: the Explorer toolbar cells that had no glyph of their own.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. browseui's four Explorer
# strips (214 to 217) hold 47 cells; strips.py takes 18 of them from the glyphs the set already had and the rest from these eleven new glyphs
# and from existing icons that mean the same thing (Redo, Help, Print preview, the three view modes). All of them draw on set E's face model, with
# the 24 px profile the 24 px strip needs and the keyline the cream toolbar needs. Deterministic: no randomness, no clock, no environment input.
import importlib.util
import math
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()
GROUP = "Explorer toolbar"
IDS = []


def glyph(icon_id, label):
	IDS.append(icon_id)
	return PACK.icon(icon_id, label, GROUP, "bare", "lift", keyline=True)


def stroke(p):
	"""A mark's width: at least one screen pixel at the profile's size."""
	return max(2.6, 1.15 * p.u)


def star_d(cx, cy, outer, inner, corner=0.9):
	points = []
	for index in range(10):
		angle = math.radians(-90 + index * 36)
		radius = outer if index % 2 == 0 else inner
		points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle), corner if index % 2 == 0 else corner * 0.5))
	return K.poly(points)


def down_arrow(p, x=36):
	"""The gold sort arrow at the right of a sort glyph."""
	p.face(K.poly([(x - 4, 7, 1.4), (x + 4, 7, 1.4), (x + 4, 27, 0.6), (x + 9, 27, 1), (x, 42, 1.8), (x - 9, 27, 1), (x - 4, 27, 0.6)]), K.G["gold"])


@glyph("favadd", "Add to Favourites")
def draw_favadd(p):
	p.shadow(6, 42, 43, K.SHADOW["lift"])
	K.page(p, 6, 5, 28, 36, 9, shadow=False)
	K.bars(p, 11, 17, [14, 14, 9], 6, 2.4)
	p.face(star_d(34, 33, 11.5, 5.2, 1.6), K.G["gold"])


@glyph("newwindow", "New window")
def draw_newwindow(p):
	p.shadow(6, 42, 42, K.SHADOW["lift"])
	K.window(p, 6, 8, 36, 32, K.G["dusk"], 9)
	p.fill(K.RR(10, 14, 28, 22, 1.5), K.PAPER[900])
	K.bars(p, 14, 19, [14, 10], 6, 2.4)


@glyph("viewdetails", "Details view")
def draw_viewdetails(p):
	p.shadow(6, 42, 42, K.SHADOW["lift"])
	p.face(K.RR(6, 7, 36, 34, 3.5), K.G["paper"])
	p.face(K.poly([(6, 7, 3.5), (42, 7, 3.5), (42, 15, 0.01), (6, 15, 0.01)]), K.G["dusk"], band=False)
	for y in (21, 28, 35):
		p.fill(K.RR(10, y, 7, 2.6, 1.3), K.ORANGE[300])
		p.fill(K.RR(21, y, 17, 2.6, 1.3), K.LINE)
	p.fill(K.RR(19.4, 7, 1.6, 34, 0.5), K.INDIGO[300])


def sort_base(p):
	p.shadow(6, 42, 43, K.SHADOW["lift"])
	p.face(K.RR(5, 8, 21, 32, 3.5), K.G["paper"])
	down_arrow(p, 36)


@glyph("sorttype", "Sort by type")
def draw_sorttype(p):
	sort_base(p)
	p.fill(K.circ(11.5, 15.5, 3.2), K.ORANGE[300])
	p.fill(K.RR(8.4, 22.4, 6.2, 6.2, 1), K.INDIGO[300])
	p.fill(K.poly([(11.5, 31.2, 0.6), (14.9, 37, 0.6), (8.1, 37, 0.6)]), K.PURPLE[300])
	for y in (14, 22.5, 31.5):
		p.fill(K.RR(17.5, y + 0.8, 5, 2.6, 1.3), K.LINE)


@glyph("sortsize", "Sort by size")
def draw_sortsize(p):
	sort_base(p)
	p.fill(K.RR(8, 11, 14, 6, 1.5), K.ORANGE[300])
	p.fill(K.RR(8, 20, 10, 6, 1.5), K.ORANGE[300])
	p.fill(K.RR(8, 29, 6, 6, 1.5), K.ORANGE[300])


@glyph("sortdate", "Sort by date")
def draw_sortdate(p):
	sort_base(p)
	p.line("M15.5 13 V24 L22 28", K.INDIGO[700], stroke(p))
	p.fill(K.circ(15.5, 24, 1.8), K.INDIGO[700])
	p.line("M8 36 H23", K.LINE, stroke(p))


@glyph("transfer", "Move or copy items")
def draw_transfer(p):
	p.shadow(5, 43, 43.5, K.SHADOW["lift"])
	p.face(K.RR(5, 6, 20, 24, 3), K.G["fold"])
	p.face(K.RR(15, 15, 20, 22, 3), K.G["paper"])
	K.bars(p, 20, 22, [10, 10], 5.5, 2.2)
	p.face(K.poly([(24, 38, 1.2), (34, 38, 0.6), (34, 33.5, 1.2), (44, 40, 1.8), (34, 46.5, 1.2), (34, 42, 0.6), (24, 42, 1.2)]), K.G["gold"])


def handheld(p):
	p.shadow(13, 35, 43, K.SHADOW["lift"])
	p.face(K.RR(12, 5, 24, 38, 5), K.G["front"])
	p.sky(K.RR(16, 10, 16, 18, 2))
	p.fill("M16 28 L16 24 Q22 20 32 22 L32 28 Z", K.ORANGE[200])
	p.face(K.circ(24, 36, 3.3), K.G["gold"], band=False)


@glyph("handheld", "Portable device")
def draw_handheld(p):
	handheld(p)


@glyph("handheld-sync", "Portable device, syncing")
def draw_handheld_sync(p):
	handheld(p)
	p.face(K.circ(36, 36, 8), K.G["gold"])
	p.line("M32.5 34 H39 M36.5 31 L39.5 34 M39.5 38 H33 M35.5 41 L32.5 38", K.GLYPH_D, max(2.2, 1.1 * p.u))


@glyph("docin", "Import into a document")
def draw_docin(p):
	p.shadow(6, 42, 43, K.SHADOW["lift"])
	K.page(p, 16, 5, 27, 36, 9, shadow=False)
	K.bars(p, 22, 17, [14, 14, 9], 6, 2.4)
	p.face(K.poly([(3, 30, 1.2), (14, 30, 0.6), (14, 25, 1.2), (26, 32.5, 1.8), (14, 40, 1.2), (14, 35, 0.6), (3, 35, 1.2)]), K.G["gold"])


@glyph("docout", "Export from a document")
def draw_docout(p):
	p.shadow(6, 42, 43, K.SHADOW["lift"])
	K.page(p, 5, 5, 27, 36, 9, shadow=False)
	K.bars(p, 11, 17, [14, 14, 9], 6, 2.4)
	p.face(K.poly([(22, 30, 1.2), (33, 30, 0.6), (33, 25, 1.2), (45, 32.5, 1.8), (33, 40, 1.2), (33, 35, 0.6), (22, 35, 1.2)]), K.G["gold"])


@glyph("textab", "Text and names")
def draw_textab(p):
	p.shadow(6, 42, 42, K.SHADOW["lift"])
	p.face(K.RR(5, 7, 38, 34, 4), K.G["paper"])
	w = stroke(p) + 0.8
	p.line("M10 34 L15.5 14 L21 34 M12 27.5 H19", K.INDIGO[800], w)
	p.line("M26 14 V34 H31 a5 5 0 0 0 0 -10 H26 M26 24 H30 a4.5 4.5 0 0 0 0 -10 H26", K.INDIGO[800], w)


TOOLBAR_24 = IDS


def register(gen):
	"""Add the Explorer strip glyphs to gen_e.py's inventory."""
	PACK.register(gen)
