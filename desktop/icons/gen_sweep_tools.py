#!/usr/bin/env python3
# Afterglow icons, icon sweep, wave F: applet interiors and program glyphs. The On-Screen Keyboard's key glyphs, Paint's stretch, skew and
# transparency pictures, the keyboard indicator's input method marks, the print collate pair, the sound devices and the rosapps programs.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. The key glyphs are single-colour
# marks in indigo 800, meant for the light face of a key, drawn as strokes so they stay legible at 16 px. The input method marks are drawn as
# Afterglow lettering (strokes made here), and no outline of any font is copied. Deterministic: no randomness, no clock, no environment input.
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()
PACK.new_groups.append(("Keys and input", "Mouse Keys"))
PACK.new_groups.append(("Paint pictures", "Keys and input"))
KEYS, PAINT, DEV = "Keys and input", "Paint pictures", "Devices"


def key_glyph(icon_id, label, strokes, fills=()):
	"""A key's picture: strokes (and any filled shapes) in indigo 800, nothing else, for the light face of the key."""
	def draw(p):
		for fill in fills:
			p.fill(fill, K.INDIGO[800])
		for d in strokes:
			p.line(d, K.INDIGO[800], 6 if p.size == 16 else 4.6)
	PACK.icons.append((icon_id, "bare", "flat", draw, label, KEYS))


key_glyph("key-back", "Key: Backspace", ["M8 24 H40", "M19 13 L8 24 L19 35"])
key_glyph("key-left", "Key: Left", ["M31 9 L16 24 L31 39"])
key_glyph("key-right", "Key: Right", ["M17 9 L32 24 L17 39"])
key_glyph("key-top", "Key: Up", ["M24 41 V9", "M12 21 L24 9 L36 21"])
key_glyph("key-bottom", "Key: Down", ["M24 7 V39", "M12 27 L24 39 L36 27"])
key_glyph("key-pgup", "Key: Page Up", ["M24 41 V15", "M13 26 L24 15 L35 26", "M12 7 H36"])
key_glyph("key-pgdown", "Key: Page Down", ["M24 7 V33", "M13 22 L24 33 L35 22", "M12 41 H36"])
key_glyph("key-home", "Key: Home", ["M37 37 L12 12", "M12 28 V12 H28"])
key_glyph("key-return", "Key: Return", ["M38 9 V27 H12", "M22 17 L12 27 L22 37"])
key_glyph("key-tab", "Key: Tab", ["M7 24 H31", "M23 14 L33 24 L23 34", "M41 10 V38"])
key_glyph("key-shift", "Key: Shift", ["M24 8 L40 26 H31 V40 H17 V26 H8 Z"])
key_glyph("key-menu", "Key: Menu", ["M10 12 H38 V36 H10 Z", "M16 20 H32", "M16 28 H28"])
key_glyph("key-caps", "Key: Caps Lock", ["M17 23 V17 a7 7 0 0 1 14 0 V23"], ["M12 22 H36 a3 3 0 0 1 3 3 V37 a3 3 0 0 1 -3 3 H12 a3 3 0 0 1 -3 -3 V25 a3 3 0 0 1 3 -3 Z"])


# ---- Paint: the stretch, skew and transparency pictures ------------------------------------------------------------------------------------------
def double_arrow(p, d, colour):
	p.line(d, colour, 3.2)


@PACK.icon("paint-hstretch", "Stretch, horizontal", PAINT, "bare", "body")
def draw_hstretch(p):
	p.shadow(8, 40, 42, K.SHADOW["body"])
	p.face(K.RR(8, 20, 32, 20, 2.5), K.G["paper"])
	double_arrow(p, "M7 10 H41 M13 5 L7 10 L13 15 M35 5 L41 10 L35 15", K.ORANGE[200])


@PACK.icon("paint-vstretch", "Stretch, vertical", PAINT, "bare", "body")
def draw_vstretch(p):
	p.shadow(8, 42, 42, K.SHADOW["body"])
	p.face(K.RR(18, 8, 24, 32, 2.5), K.G["paper"])
	double_arrow(p, "M9 7 V41 M4 13 L9 7 L14 13 M4 35 L9 41 L14 35", K.ORANGE[200])


@PACK.icon("paint-hskew", "Skew, horizontal", PAINT, "bare", "body")
def draw_hskew(p):
	p.shadow(8, 40, 42, K.SHADOW["body"])
	p.face(K.poly([(16, 20, 2), (44, 20, 2), (32, 40, 2), (4, 40, 2)]), K.G["paper"])
	double_arrow(p, "M7 10 H41 M13 5 L7 10 L13 15 M35 5 L41 10 L35 15", K.ORANGE[200])


@PACK.icon("paint-vskew", "Skew, vertical", PAINT, "bare", "body")
def draw_vskew(p):
	p.shadow(8, 42, 42, K.SHADOW["body"])
	p.face(K.poly([(18, 14, 2), (42, 6, 2), (42, 32, 2), (18, 42, 2)]), K.G["paper"])
	double_arrow(p, "M9 7 V41 M4 13 L9 7 L14 13 M4 35 L9 41 L14 35", K.ORANGE[200])


def checker(p, x, y, size, cell):
	for j in range(int(size / cell)):
		for i in range(int(size / cell)):
			if (i + j) % 2 == 0:
				p.fill(K.RR(x + i * cell, y + j * cell, cell, cell, 0.01), K.INDIGO[300])


@PACK.icon("paint-transparent", "Draw opaque", PAINT, "bare", "body")
def draw_opaque(p):
	p.shadow(7, 41, 42, K.SHADOW["body"])
	p.face(K.RR(7, 7, 34, 34, 3.5), K.G["paper"])
	p.face(K.circ(24, 24, 9), K.G["gold"], band=False)


@PACK.icon("paint-nontransparent", "Draw transparent", PAINT, "bare", "body")
def draw_transparent(p):
	p.shadow(7, 41, 42, K.SHADOW["body"])
	p.face(K.RR(7, 7, 34, 34, 3.5), K.G["paper"])
	p.raw('<g clip-path="url(#%s)">' % p.clip(K.RR(7, 7, 34, 34, 3.5)))
	checker(p, 7, 7, 34, 8.5)
	p.raw("</g>")
	p.face(K.circ(24, 24, 9), K.G["gold"], band=False)


# ---- the print dialog's collate pair ------------------------------------------------------------------------------------------------------------
def sheet_stack(p, x, y, dots):
	for i, count in enumerate(dots):
		px, py = x + i * 2.8, y - 17 - i * 2.8
		p.face(K.RR(px, py, 13, 17, 1.6), K.G["paper"])
		for d in range(count):
			p.fill(K.circ(px + 4 + d * 2.8, py + 5.5, 1.1), K.SKY1)


@PACK.icon("collate", "Collated copies", "File operations", "bare", "body", keyline=True)
def draw_collate(p):
	p.shadow(5, 43, 42, K.SHADOW["body"])
	sheet_stack(p, 4, 39, (1, 2, 3))
	sheet_stack(p, 26, 39, (1, 2, 3))


@PACK.icon("nocollate", "Uncollated copies", "File operations", "bare", "body", keyline=True)
def draw_nocollate(p):
	p.shadow(5, 43, 42, K.SHADOW["body"])
	sheet_stack(p, 4, 39, (1, 1, 1))
	sheet_stack(p, 26, 39, (2, 2, 2))


def _sheets16(first, second):
	return K.compose([K.rect16(1, 4, 7, 14, "p"), K.flat(K.blk(3, 6, ["1"] if first == 1 else ["1.1"])), K.rect16(8, 1, 14, 11, "p"), K.flat(K.blk(10, 3, ["1"] if second == 1 else ["1.1"]))])


PACK.frame16("collate", _sheets16(1, 2), keyline=True)
PACK.frame16("nocollate", _sheets16(1, 1), keyline=True)


# ---- sound devices -------------------------------------------------------------------------------------------------------------------------------
@PACK.icon("microphone", "Microphone", DEV, "bare", "body")
def draw_microphone(p):
	p.shadow(10, 38, 43, K.SHADOW["body"])
	p.line("M13 21 a11 11 0 0 0 22 0", K.VOIDN[400], 2.6)
	p.line("M24 32 V40 M17 40 H31", K.VOIDN[400], 2.6)
	p.face(K.RR(16.5, 4, 15, 26, 7.5), K.G["front"])
	for y in (11, 16, 21):
		p.fill(K.RR(20, y, 8, 1.8, 0.9), K.INDIGO[400])


@PACK.icon("midi", "MIDI", DEV, "bare", "body")
def draw_midi(p):
	p.shadow(7, 41, 42, K.SHADOW["body"])
	p.face(K.circ(24, 23, 17), K.G["back"])
	p.fill(K.circ(24, 23, 11.5), K.DARK)
	for x, y in ((24, 14), (14.8, 18), (33.2, 18), (17, 29), (31, 29)):
		p.fill(K.circ(x, y, 2), K.ORANGE[200])
	p.fill(K.RR(20, 38.5, 8, 2.4, 1.2), K.VOIDN[400])


# ---- input method marks (Afterglow lettering, strokes made here) ----------------------------------------------------------------------------------
def pencil(p, body, tip="paper", slash=False):
	p.shadow(8, 40, 43, K.SHADOW["lift"])
	p.face(K.poly(K.rot([(21, 5, 1.6), (27, 5, 1.6), (27, 11, 0.3), (21, 11, 0.3)], 45, 24, 24)), K.G["rose"], band=False)
	p.face(K.poly(K.rot([(21, 11, 0.3), (27, 11, 0.3), (27, 33, 0.3), (21, 33, 0.3)], 45, 24, 24)), K.G[body], band=False)
	p.face(K.poly(K.rot([(21, 33, 0.3), (27, 33, 0.3), (24, 41, 0.6)], 45, 24, 24)), K.G[tip], band=False)
	if slash:
		p.line("M8 8 L40 40", K.RED[200], 3.4)


@PACK.icon("ime-open", "Input method, on", "Keys and input", "bare", "lift")
def draw_ime_open(p):
	pencil(p, "gold")


@PACK.icon("ime-closed", "Input method, off", "Keys and input", "bare", "lift")
def draw_ime_closed(p):
	pencil(p, "front")


@PACK.icon("ime-disabled", "Input method, disabled", "Keys and input", "bare", "lift")
def draw_ime_disabled(p):
	pencil(p, "back", slash=True)


def letter_a(p, cx, cy, s, colour):
	p.line("M%s %s L%s %s L%s %s M%s %s H%s" % (K._n(cx - 4 * s), K._n(cy + 4.4 * s), K._n(cx), K._n(cy - 4.6 * s), K._n(cx + 4 * s), K._n(cy + 4.4 * s),
		K._n(cx - 2.2 * s), K._n(cy + 1.2 * s), K._n(cx + 2.2 * s)), colour, 1.9 * s)


def letter_jr(p, cx, cy, s, colour):
	p.line("M%s %s V%s a%s %s 0 0 1 %s 0" % (K._n(cx - 1.4 * s), K._n(cy - 4.6 * s), K._n(cy + 1.6 * s), K._n(2.6 * s), K._n(2.6 * s), K._n(-5.2 * s)), colour, 1.8 * s)
	p.line("M%s %s V%s M%s %s a%s %s 0 0 1 %s %s" % (K._n(cx + 2.4 * s), K._n(cy + 4.4 * s), K._n(cy - 0.6 * s), K._n(cx + 2.4 * s), K._n(cy + 1.2 * s), K._n(2.6 * s), K._n(2.4 * s),
		K._n(3.2 * s), K._n(-0.6 * s)), colour, 1.5 * s)


def mark_pencil(icon_id, label, letters, wide):
	def draw(p):
		pencil(p, "gold")
		width = 20 if wide else 14
		x = 48 - width - 3
		p.shadow(x, x + width, 44, K.SHADOW["lift"])
		p.face(K.RR(x, 28, width, 15, 4), K.G["paper"])
		letters(p, x + width / 2, 35.5, 1.0, K.SKY1)
	PACK.icons.append((icon_id, "bare", "lift", draw, label, "Keys and input"))


mark_pencil("ime-a-half", "Hangul, half width", letter_a, False)
mark_pencil("ime-a-full", "Hangul, full width", letter_a, True)
mark_pencil("ime-jr-half", "Jr, half width", letter_jr, False)
mark_pencil("ime-jr-full", "Jr, full width", letter_jr, True)


@PACK.icon("ime-unicode", "Unicode input", "Keys and input", "tile", "tile")
def draw_ime_unicode(p):
	p.line("M15 14 V27 a9 9 0 0 0 18 0 V14", K.PAPER[900], 4.4)
	p.fill(K.RR(15, 38, 18, 2.8, 1.4), K.ORANGE[200])


# ---- the input method marks at 16 px, hand placed: the diagonal pencil, and a paper chip with the letters ---------------------------------------------
def _pencil16(body, slash=False):
	band = lambda x, y: 13 <= x + y <= 15 and 3 <= x <= 12 and 2 <= y <= 12
	layers = [K.shape(lambda x, y: band(x, y) and x >= 10, "r"), K.shape(lambda x, y: band(x, y) and 6 <= x <= 9, body),
		K.shape(lambda x, y: band(x, y) and x <= 5 and x + y >= 14, "p"), K.flat(K.blk(3, 12, ["8"]))]
	if slash:
		layers.append(K.flat(K.shape(lambda x, y: x == y and 1 <= x <= 13, "+")))
	return layers


_GLYPH_A = [".#.", "#.#", "###", "#.#", "#.#"]
_GLYPH_J = ["..#", "..#", "#.#", ".#."]
_GLYPH_R = ["##", "#.", "#."]


def _chip16(wide, glyph):
	left, width = (6, 9) if wide else (8, 7)
	chip = K.rect16(left, 8, left + width - 1, 14, "p", True)
	marks = []
	if glyph == "a":
		marks = [(left + (width - 3) // 2, 9, _GLYPH_A)]
	else:
		start = left + (width - 5) // 2
		marks = [(start, 9, _GLYPH_J), (start + 3, 10, _GLYPH_R)]
	layers = [chip]
	for x, y, rows in marks:
		layers.append(K.flat(K.blk(x, y, [row.replace("#", "8") for row in rows])))
	return layers


PACK.frame16("ime-open", K.compose(_pencil16("g")))
PACK.frame16("ime-closed", K.compose(_pencil16("m")))
PACK.frame16("ime-disabled", K.compose(_pencil16("n", True)))
PACK.frame16("ime-a-half", K.compose(_pencil16("g") + _chip16(False, "a")))
PACK.frame16("ime-a-full", K.compose(_pencil16("g") + _chip16(True, "a")))
PACK.frame16("ime-jr-half", K.compose(_pencil16("g") + _chip16(False, "jr")))
PACK.frame16("ime-jr-full", K.compose(_pencil16("g") + _chip16(True, "jr")))


# ---- rosapps: the virtual floppy drive tools and the font editor --------------------------------------------------------------------------------
PACK.composed("vfd-config", "Virtual floppy drive settings", "Programs", "floppy", K.badge_over("gear", 36, 35, 8))
PACK.composed("fontedit", "VGA font editor", "Programs", "font", K.badge_over("caret", 35, 35, 8))


def register(gen):
	"""Add wave F's icons to gen_e.py's inventory."""
	PACK.register(gen)
