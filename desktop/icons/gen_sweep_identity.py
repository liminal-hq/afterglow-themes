#!/usr/bin/env python3
# Afterglow icons, icon sweep: the approved samples. The Setup disc, the help file page and the shared folder, each with a 16 px frame placed by hand.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. The three drawings are the
# owner-approved samples of the icon sweep, in set E's own face model: the Setup disc is the install icon (an optical disc whose label is the Dusk
# horizon, a gold install arrow as its badge; reactos.exe 3000), the help file is the document page with the gold Help disc as its badge (shell32
# 289 and 1004), and the shared folder is the M1 folder with a violet network badge (shell32 267). The Afterglow mark, the Regional icons and the
# games are in gen_sweep_mark.py, gen_sweep_regional.py and gen_sweep_games.py. Deterministic: no randomness, no clock, no environment input.
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()


@PACK.icon("setup", "Setup", "Programs")
def draw_setup(p):
	p.face(K.circ(22, 22, 14), K.G["front"])
	K.sun_window(p, 22, 22, 8.5, 4.2)
	p.fill(K.circ(22, 22, 1.6), K.INDIGO[300])
	K.badge(p, 35, 35, 7, "gold")
	K.g_down(p, 35, 35.2, 0.95, K.GLYPH_D)


@PACK.icon("helpfile", "Help file", "File types", keyline=True)
def draw_helpfile(p):
	K.page(p)
	K.bars(p, 14, 14, [19, 19, 12], 5)
	K.badge(p, 31, 33, 8, "gold")
	K.g_question(p, 31, 32.6, 0.92, K.GLYPH_D)


def draw_shared(pen):
	K.badge(pen, 35, 35, 8, "violet")
	K.g_net(pen, 35, 35.2, 0.95)


PACK.icons.append(("sharedfolder", "built", "body", None, "Shared folder", "Drives and folders"))


def build_frames():
	# Setup, 16 px: the disc, its sky label with the half sun on the horizon, the hole, and the gold install badge with its arrow
	disc = K.compose([K.disc16(7, 7, 6, "m"), (K.disc16(7, 7, 3.6, "5"), False)], K.plate16())
	grid = [list(row) for row in disc]
	for x, y in ((5, 6), (6, 5), (7, 5), (8, 5), (9, 6)):
		grid[y][x] = "6"
	for x in (6, 7, 8):
		grid[6][x] = "2"
	for x in (5, 6, 7, 8, 9):
		grid[7][x] = "2"
	for x in range(5, 10):
		grid[8][x] = "7"
	grid[7][7] = "%"
	frame = K.compose([K.disc16(11.5, 11.5, 3.6, "g")], ["".join(r) for r in grid])
	grid = [list(row) for row in frame]
	for x, y in ((11, 9), (11, 10), (10, 11), (11, 11), (12, 11), (11, 12)):
		grid[y][x] = "3"
	PACK.frame16("setup", grid)
	# Help file, 16 px: the page with its dog-ear, three lines and the gold disc with a question mark
	page_layer = K.shape(lambda x, y: 3 <= x <= 12 and 1 <= y <= 14 and not (y - 1 < 3 and x > 12 - 3 + (y - 1)), "p")
	fold = K.shape(lambda x, y: 1 <= y < 4 and 10 <= x <= 10 + (y - 1), "q")
	rows = K.compose([page_layer, fold, K.flat(K.blk(5, 3, ["1111"])), K.flat(K.blk(5, 5, ["111111"])), K.flat(K.blk(5, 7, ["1111"])), K.disc16(10.5, 10.5, 3.6, "g")])
	grid = [list(r) for r in rows]
	for x, y in ((9, 8), (10, 8), (11, 8), (11, 9), (10, 10), (11, 10), (10, 12)):
		grid[y][x] = "3"
	PACK.frame16("helpfile", grid, keyline=True)
	# Shared folder, 16 px: the folder's back and tab, its lighter front, and the violet badge with three joined dots
	back = K.shape(lambda x, y: (1 <= x <= 5 and y == 2) or (1 <= x <= 14 and 3 <= y <= 12), "g")
	front = K.shape(lambda x, y: 1 <= x <= 14 and 5 <= y <= 12, "f")
	rows = K.compose([back, front, K.disc16(11.5, 11.5, 3.6, "v")])
	grid = [list(r) for r in rows]
	for x, y in ((11, 9), (10, 10), (12, 10), (9, 11), (13, 11), (9, 12), (10, 12), (11, 12), (12, 12), (13, 12)):
		grid[y][x] = "4"
	PACK.frame16("sharedfolder", grid)


build_frames()


def register(gen):
	"""Bind set E's helpers, add the three icons to gen_e.py's inventory, and their hand-placed 16 px frames to hint16_v2.py's table."""
	K.bind(gen)
	for index, (icon_id, kind, tier, draw, label, group) in enumerate(PACK.icons):
		if icon_id == "sharedfolder":
			PACK.icons[index] = (icon_id, kind, tier, K.over_folder(draw_shared), label, group)
	PACK.register(gen)
