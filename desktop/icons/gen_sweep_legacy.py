#!/usr/bin/env python3
# Afterglow icons, icon sweep, wave G: the legacy DOS and dial-up set. The MS-DOS program icon library (Change Icon in a PIF's properties), the
# DOS machines, the modem and dial-up pictures.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. These are the oldest pictures in
# ReactOS and the least seen, so they use the generic 16 px profile, not hand-placed frames. The library's clip art (an apple, a beach ball, a
# traffic light, a rabbit) is redrawn as the same objects in set E's materials, so a PIF that names an index still gets a sensible picture; the
# nine library entries that were one placeholder cross share the DOS mark. Every shape here is drawn from scratch; none is traced from a stock or
# Windows icon. Deterministic: no randomness, no clock, no environment input.
import importlib.util
import math
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()
PACK.new_groups.append(("DOS and dial-up", "Mouse Keys"))
GRP = "DOS and dial-up"


def obj(icon_id, label, shadow=(8, 40, 42)):
	"""A free-standing object with a contact shadow."""
	def register_draw(draw):
		def wrapped(p):
			p.shadow(shadow[0], shadow[1], shadow[2], K.SHADOW["body"])
			draw(p)
		PACK.icons.append((icon_id, "bare", "body", wrapped, label, GRP))
		return draw
	return register_draw


# ---- the machines and the modem ------------------------------------------------------------------------------------------------------------------
@obj("pc-at", "PC AT", (4, 44, 42))
def draw_pc_at(p):
	p.face(K.RR(4, 28, 40, 13, 3), K.G["back"])
	p.fill(K.RR(8, 33, 12, 2.4, 1.2), K.VOIDN[400])
	p.face(K.RR(8, 5, 32, 25, 4), K.G["front"])
	p.sky(K.RR(12, 9, 24, 17, 2))
	p.fill("M19 23 a5 5 0 0 1 10 0 Z", K.ORANGE[200])
	p.face(K.RR(35, 33, 5, 3.4, 1.2), K.G["gold"], band=False)


@obj("pc-xt", "PC XT", (4, 44, 42))
def draw_pc_xt(p):
	p.face(K.RR(4, 26, 40, 15, 3), K.G["back"])
	p.fill(K.RR(8, 30, 13, 2.4, 1.2), K.VOIDN[400])
	p.fill(K.RR(8, 35, 13, 2.4, 1.2), K.VOIDN[400])
	p.face(K.RR(10, 5, 28, 23, 3), K.G["front"])
	p.fill(K.RR(13.5, 8.5, 21, 15, 1.5), K.DARK)
	p.line("M17 13 L21 16 L17 19", K.ORANGE[200], 2)
	p.face(K.RR(34, 32, 6, 3.6, 1.2), K.G["gold"], band=False)


@obj("modem", "Modem", (5, 43, 40))
def draw_modem(p):
	p.face(K.RR(5, 17, 38, 21, 4), K.G["back"])
	for i in range(4):
		p.fill(K.circ(12 + i * 5, 29, 1.6), K.ORANGE[200] if i % 2 == 0 else K.VOIDN[400])
	p.face(K.RR(26, 24, 12, 8, 2), K.G["front"], band=False)
	p.fill(K.RR(10, 21, 14, 2.4, 1.2), K.DARK)
	p.line("M13 17 V10 M35 17 V10", K.VOIDN[400], 2.4)


@obj("cable", "Cable", (4, 44, 40))
def draw_cable(p):
	p.line("M5 31 C14 31 14 17 24 17 C34 17 34 31 43 31", K.VOIDN[400], 3.4, K.G["back"])
	p.face(K.RR(4, 26, 10, 11, 2), K.G["front"])
	p.face(K.RR(34, 26, 10, 11, 2), K.G["front"])
	p.fill(K.RR(6.5, 29, 5, 2, 0.8), K.DARK)
	p.fill(K.RR(36.5, 29, 5, 2, 0.8), K.DARK)


@obj("multilink", "Multilink", (6, 42, 42))
def draw_multilink(p):
	p.line("M10 9 L24 25 L38 9 M24 25 V39", K.VOIDN[400], 4, K.G["back"])
	for x, y in ((10, 9), (38, 9), (24, 39)):
		p.face(K.circ(x, y, 4.2), K.G["gold"])


PACK.composed("computer-shared", "Shared computer", GRP, "mycomputer", K.badge_over("net", 36, 36, 8))
PACK.composed("computer-web", "Computer on the Internet", GRP, "mycomputer", K.badge_over("globe", 36, 36, 8))


# ---- check boxes (the list's state images) ------------------------------------------------------------------------------------------------------
def check_box(p, mark, grey=False):
	p.face(K.RR(8, 8, 32, 32, 5), K.G["paper"] if not grey else K.G["fold"])
	if mark == "check":
		p.line("M15 24 L21.5 31 L33.5 16", K.INDIGO[800] if not grey else K.INDIGO[400], 5)
	elif mark == "mixed":
		p.fill(K.RR(15, 15, 18, 18, 3), K.INDIGO[400] if grey else K.ORANGE[200])


@obj("checkbox-on", "Check box, on", (8, 40, 41))
def draw_checkbox_on(p):
	check_box(p, "check")


@obj("checkbox-off", "Check box, off", (8, 40, 41))
def draw_checkbox_off(p):
	check_box(p, None)


@obj("checkbox-grey", "Check box, disabled", (8, 40, 41))
def draw_checkbox_grey(p):
	check_box(p, None, True)


@obj("checkbox-mixed", "Check box, partly on", (8, 40, 41))
def draw_checkbox_mixed(p):
	check_box(p, "mixed")


# ---- the MS-DOS program library's clip art, redrawn in set E ------------------------------------------------------------------------------------
@obj("clip-umbrella", "Umbrella")
def draw_umbrella(p):
	p.face("M5 24 C5 11 43 11 43 24 C39 21 36 21 33 24 C30 21 26 21 24 24 C22 21 18 21 15 24 C12 21 9 21 5 24 Z", K.G["rose"])
	p.line("M24 24 V38 a4 4 0 0 1 -8 0", K.VOIDN[400], 2.6, K.G["back"])
	p.fill(K.circ(24, 9.5, 1.6), K.VOIDN[400])


@obj("clip-block", "Toy block")
def draw_block(p):
	p.face(K.RR(8, 10, 32, 30, 4), K.G["goldl"])
	p.face(K.RR(8, 6, 32, 9, 3), K.G["gold"], band=False)
	p.fill(K.circ(24, 28, 7), K.G["violet"].base)
	p.fill(K.circ(24, 28, 3), K.PALE)


@obj("clip-news", "Newspapers")
def draw_news(p):
	p.face(K.RR(13, 8, 28, 30, 2.5), K.G["fold"])
	p.face(K.RR(7, 13, 28, 28, 2.5), K.G["paper"])
	p.fill(K.RR(11, 17, 20, 5, 1), K.INDIGO[800])
	K.bars(p, 11, 26, [20, 20, 13], 4.5, 2)


@obj("clip-apple", "Apple")
def draw_apple(p):
	p.face("M24 13 C16 7 6 13 8 25 C10 37 17 43 24 39 C31 43 38 37 40 25 C42 13 32 7 24 13 Z", K.G["rose"])
	p.line("M24 13 C24 9 26 6 29 5", K.INDIGO[600], 2.6)
	p.face("M27 8 C31 4 36 5 37 8 C34 11 30 11 27 8 Z", K.G["gold"], band=False)


@obj("clip-storm", "Storm")
def draw_storm(p):
	p.face("M13 29 a9 9 0 0 1 3 -17 a11 11 0 0 1 21 3 a7.5 7.5 0 0 1 -2 14 Z", K.G["front"])
	p.face(K.poly([(26, 24, 0.8), (17, 38, 0.6), (23, 38, 0.6), (20, 46, 0.6), (33, 30, 0.6), (26.5, 30, 0.6), (30, 24, 0.6)]), K.G["gold"])


@obj("clip-ball", "Beach ball")
def draw_ball(p):
	p.face(K.circ(24, 24, 18), K.G["paper"])
	p.raw('<g clip-path="url(#%s)">' % p.clip(K.circ(24, 24, 17.4)))
	p.fill("M24 24 L24 5 A19 19 0 0 1 43 24 Z", K.RED[200])
	p.fill("M24 24 L5 24 A19 19 0 0 1 24 5 Z", K.ORANGE[200])
	p.fill("M24 24 L24 43 A19 19 0 0 1 5 24 Z", K.PURPLE[300])
	p.raw("</g>")
	p.fill(K.circ(24, 24, 3), K.PAPER[900])


@obj("clip-bulb", "Light bulb")
def draw_bulb(p):
	p.face("M24 4 C12 4 8 18 16 27 C18 29 18 31 18 33 H30 C30 31 30 29 32 27 C40 18 36 4 24 4 Z", K.G["glass"])
	p.face(K.RR(17.5, 33, 13, 8, 2), K.G["back"])
	p.line("M20 18 L24 25 L28 18", K.ORANGE[500], 1.8)


@obj("clip-column", "Column")
def draw_column(p):
	p.face(K.RR(8, 6, 32, 6, 2), K.G["paper"])
	p.face(K.RR(13, 12, 22, 27, 1.5), K.G["paper"])
	for x in (18.5, 24, 29.5):
		p.fill(K.RR(x - 0.8, 14, 1.6, 23, 0.8), K.INDIGO[300])
	p.face(K.RR(8, 38, 32, 6, 2), K.G["paper"])


@obj("clip-money", "Money bag")
def draw_money(p):
	p.face("M24 12 C10 16 5 31 11 40 C17 44 31 44 37 40 C43 31 38 16 24 12 Z", K.G["gold"])
	p.face(K.RR(16, 6, 16, 8, 3), K.G["goldl"], band=False)
	p.fill(K.circ(24, 29, 6.2), K.PALE)
	p.fill(K.circ(24, 29, 3), K.ORANGE[300])


@obj("clip-cabinet", "File cabinet")
def draw_cabinet(p):
	p.face(K.RR(10, 5, 28, 38, 3), K.G["back"])
	for y in (9, 19, 29):
		p.face(K.RR(13, y, 22, 8, 1.6), K.G["front"], band=False)
		p.fill(K.RR(21, y + 3, 6, 2, 1), K.INDIGO[500])


@obj("clip-board", "Blackboard")
def draw_board(p):
	p.face(K.RR(5, 8, 38, 28, 3), K.G["gold"])
	p.fill(K.RR(9, 12, 30, 20, 1.5), K.DARK)
	p.line("M13 19 H25 M13 25 H33", K.PAPER[900], 2)
	p.face(K.RR(10, 36, 28, 5, 2), K.G["front"])


@obj("clip-card", "Picture card")
def draw_card(p):
	p.face(K.RR(8, 6, 32, 36, 3), K.G["paper"])
	p.face("M24 12 L27 20 H36 L29 25 L32 34 L24 28 L16 34 L19 25 L12 20 H21 Z", K.G["gold"], band=False)


@obj("clip-pencil", "Pencil")
def draw_pencil(p):
	p.face(K.poly(K.rot([(21, 5, 1.6), (27, 5, 1.6), (27, 11, 0.3), (21, 11, 0.3)], 45, 24, 24)), K.G["rose"], band=False)
	p.face(K.poly(K.rot([(21, 11, 0.3), (27, 11, 0.3), (27, 33, 0.3), (21, 33, 0.3)], 45, 24, 24)), K.G["gold"], band=False)
	p.face(K.poly(K.rot([(21, 33, 0.3), (27, 33, 0.3), (24, 42, 0.6)], 45, 24, 24)), K.G["paper"], band=False)


@obj("clip-domino", "Domino")
def draw_domino(p):
	p.face(K.RR(13, 5, 22, 38, 4), K.G["paper"])
	p.fill(K.RR(15, 23, 18, 1.6, 0.8), K.INDIGO[400])
	for x, y in ((19, 11), (29, 17), (19, 29), (29, 29), (24, 35.5), (24, 12)):
		p.fill(K.circ(x, y, 2.2), K.SKY1)


@obj("clip-soccer", "Football")
def draw_soccer(p):
	p.face(K.circ(24, 24, 18), K.G["paper"])
	p.fill(K.poly([(24, 16, 0.6), (31, 21, 0.6), (28.5, 29, 0.6), (19.5, 29, 0.6), (17, 21, 0.6)]), K.SKY1)
	p.line("M24 16 V8 M31 21 L38 18 M28.5 29 L33 36 M19.5 29 L15 36 M17 21 L10 18", K.INDIGO[400], 2)


@obj("clip-flag", "Chequered flag")
def draw_flag(p):
	p.line("M10 6 V43", K.VOIDN[400], 3, K.G["back"])
	p.face(K.RR(12, 7, 30, 22, 2), K.G["paper"])
	for j in range(4):
		for i in range(5):
			if (i + j) % 2 == 0:
				p.fill(K.RR(12 + i * 6, 7 + j * 5.5, 6, 5.5, 0.01), K.SKY1)


@obj("clip-lifebuoy", "Lifebuoy")
def draw_lifebuoy(p):
	p.face(K.ring(24, 24, 18, 8), K.G["paper"])
	p.raw('<g clip-path="url(#%s)">' % p.clip(K.ring(24, 24, 17.4, 8.6)))
	for a in (45, 135, 225, 315):
		cx, cy = 24 + 13 * math.cos(math.radians(a)), 24 + 13 * math.sin(math.radians(a))
		p.fill(K.circ(cx, cy, 4.6), K.RED[200])
	p.raw("</g>")


@obj("clip-traffic", "Traffic light")
def draw_traffic(p):
	p.face(K.RR(14, 4, 20, 40, 5), K.G["back"])
	for y, tone in ((12, K.RED[200]), (24, K.ORANGE[200]), (36, K.PURPLE[300])):
		p.fill(K.circ(24, y, 4.6), tone)


@obj("clip-rabbit", "Rabbit")
def draw_rabbit(p):
	p.face(K.ellipse_d(17, 12, 3.4, 9), K.G["paper"])
	p.face(K.ellipse_d(27, 12, 3.4, 9), K.G["paper"])
	p.face(K.ellipse_d(26, 35, 14, 9), K.G["paper"])
	p.face(K.circ(22, 24, 8), K.G["paper"])
	p.fill(K.circ(19.6, 22.6, 1.2), K.SKY1)
	p.fill(K.circ(36, 37, 3.4), K.PAPER[900])


@obj("clip-swords", "Crossed swords")
def draw_swords(p):
	for sign in (1, -1):
		p.face(K.poly(K.rot([(22.4, 4, 1), (25.6, 4, 1), (25.6, 31, 0.6), (22.4, 31, 0.6)], sign * 45, 24, 24), 1), K.G["front"], band=False)
		p.face(K.poly(K.rot([(18, 31, 1), (30, 31, 1), (30, 34, 1), (18, 34, 1)], sign * 45, 24, 24), 1), K.G["gold"], band=False)
		p.face(K.poly(K.rot([(22, 34, 1), (26, 34, 1), (26, 43, 1), (22, 43, 1)], sign * 45, 24, 24), 1), K.G["dusk"], band=False)


@obj("clip-shield", "Shield and sword")
def draw_shield(p):
	p.face(K.poly(K.rot([(23, 5, 1), (25, 5, 1), (25, 38, 0.6), (23, 38, 0.6)], 25, 24, 24), 1), K.G["front"], band=False)
	p.face("M8 12 H30 V26 C30 34 24 38 19 40 C14 38 8 34 8 26 Z", K.G["violet"])
	p.fill(K.RR(17.5, 16, 3, 18, 1), K.PAPER[900])
	p.fill(K.RR(11, 22.5, 16, 3, 1), K.PAPER[900])


def register(gen):
	"""Add wave G's icons to gen_e.py's inventory."""
	PACK.register(gen)
