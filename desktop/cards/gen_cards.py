#!/usr/bin/env python3
# Draw the Afterglow card art for ReactOS's card games as vector masters: the card back that replaces the one carrying the ReactOS logo, two
# alternative backs for review, and the empty-pile marks redrawn on the proposed dusk felt.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
#   python3 gen_cards.py OUT_DIR
#
# Writes OUT_DIR/card-back-sunset.svg (selected), card-x.svg, card-o.svg, alternatives/card-back-lattice.svg and
# alternatives/card-back-rays.svg. Solitaire and Spider Solitaire draw their cards from cards.dll's bitmaps (72 x 112, cardlib's
# LoadCardBitmapsFromLibrary), and the back they start with is bitmap 54 (Background_1, cardlib's nBackCardIdx 53), the only back that
# carries the ReactOS logo; the other eleven backs are neutral patterns and stay. cardlib paints its own black border over each card's
# outer pixel ring and skips the corner pixels, so the art fills the whole bitmap and keeps its detail inside that ring. Each master is drawn
# in the bitmap's own pixels (its viewBox is 72 x 112) and sized four times larger, so render.py draws it at 4x and box-filters it down, as
# the dialog art is. The colours are set E's (desktop/icons/gen_e.py), so the backs are the icon set's sky, sun and gold. Deterministic: no
# randomness, no clock and no environment input.
import importlib.util
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DESKTOP = os.path.dirname(HERE)
SCALE = 4
WIDTH, HEIGHT = 72, 112


def load(name, path):
	spec = importlib.util.spec_from_file_location(name, path)
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


GEN = load("gen_e", os.path.join(DESKTOP, "icons", "gen_e.py"))
ORANGE, RED, PURPLE, INDIGO, PAPER = GEN.ORANGE, GEN.RED, GEN.PURPLE, GEN.INDIGO, GEN.PAPER
SKY1, SKY4, SKY7, HORIZON, PALE, BRAND_GOLD, DARK, _n, mix = GEN.SKY1, GEN.SKY4, GEN.SKY7, GEN.HORIZON, GEN.PALE, GEN.BRAND_GOLD, GEN.DARK, GEN._n, GEN.mix

# The felt: cardlib paints the table PALETTERGB(0, 80, 0), a constant in CardWindow's constructor compiled into sol.exe and spider.exe
# (mov dword [ebx+0x144], 0x02005000), and derives the empty-pile sinks from it. The proposed Afterglow felt is the dusk sky's deepest
# tone; the empty-pile marks below are drawn on it, so they and the felt patch go together.
FELT = SKY1
FELT_ALTERNATIVE = SKY4
NIGHT = "#141634"  # the water under the horizon: a step below the felt

HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<!--
%s

(c) Copyright 2026 Liminal HQ, Scott Morris
SPDX-License-Identifier: Apache-2.0 OR MIT

%s
-->
"""


def document(title, note, body, defs=""):
	return (HEAD % (title, note) + '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n<title>%s</title>\n<defs>%s</defs>\n%s\n</svg>\n'
		% (WIDTH * SCALE, HEIGHT * SCALE, WIDTH, HEIGHT, title, defs, body))


def vertical(gradient_id, top, bottom, stops):
	return '<linearGradient id="%s" x1="0" y1="%s" x2="0" y2="%s" gradientUnits="userSpaceOnUse">%s</linearGradient>' % (
		gradient_id, top, bottom, "".join('<stop offset="%s" stop-color="%s"/>' % (_n(offset), colour) for offset, colour in stops))


def ink(gradient_id, left, right):
	"""The gold ink line of the boot logo and the dialogs: brand gold in the middle, fading out at both ends."""
	return ('<linearGradient id="%s" x1="%s" y1="0" x2="%s" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="%s" stop-opacity="0"/>'
		'<stop offset="0.5" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>') % (gradient_id, left, right, ORANGE[200],
		BRAND_GOLD, ORANGE[200])


def frame(panel_fill):
	"""The card's white margin, the panel and its thin gold border, as every back has them."""
	return "".join([
		'<rect x="0" y="0" width="%d" height="%d" fill="%s"/>' % (WIDTH, HEIGHT, PAPER[900]),
		'<rect x="3.5" y="3.5" width="65" height="105" rx="3" fill="%s"/>' % panel_fill,
		'<rect x="5.75" y="5.75" width="60.5" height="100.5" rx="2" fill="none" stroke="%s" stroke-width="1"/>' % BRAND_GOLD,
	])


# ---- the selected back: the Afterglow sun on its horizon (replaces cards.dll bitmap 54) -------------------------------------------------------------
STARS = ((15, 17, 0.7), (25, 12, 0.5), (49, 15, 0.8), (58, 25, 0.5), (12, 33, 0.5), (41, 26, 0.5), (60, 41, 0.6), (21, 44, 0.45))


def sunset():
	"""The sun half risen over a gold horizon in the boot logo's language: the sky from the dusk's deepest tone to its rose, the sun's dusk
	arcs, a few stars, and the water under the horizon with the sun's glints on it."""
	horizon = 70
	defs = vertical("sky", 4, horizon, ((0, SKY1), (0.55, SKY4), (1, SKY7)))
	defs += vertical("water", horizon, 108, ((0, "#262c5e"), (1, NIGHT)))
	defs += ink("horizon", 6, 66)
	defs += '<clipPath id="above"><rect x="3.5" y="3.5" width="65" height="%s"/></clipPath>' % _n(horizon - 3.5)
	defs += '<clipPath id="panel"><rect x="3.5" y="3.5" width="65" height="105" rx="3"/></clipPath>'
	arcs = "".join('<circle cx="36" cy="%d" r="%s" fill="%s"/>' % (horizon, _n(radius), colour)
		for radius, colour in ((30, "#2e3468"), (24, SKY4), (18.5, "#5a3f6c"), (14, SKY7)))
	stars = "".join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (_n(x), _n(y), _n(radius), PALE) for x, y, radius in STARS)
	glints = "".join('<rect x="%s" y="%s" width="%s" height="1" rx="0.5" fill="%s" fill-opacity="%s"/>' % (_n(36 - width / 2), _n(y), _n(width), ORANGE[200],
		_n(opacity)) for y, width, opacity in ((74, 16, 0.85), (78.5, 11, 0.7), (83, 7, 0.55), (87.5, 4, 0.4)))
	body = "".join([
		frame("url(#sky)"),
		'<g clip-path="url(#panel)">',
		'<rect x="3.5" y="%d" width="65" height="%d" fill="url(#water)"/>' % (horizon, 108.5 - horizon),
		'<g clip-path="url(#above)">%s%s<circle cx="36" cy="%d" r="10" fill="%s"/><ellipse cx="33" cy="%s" rx="4" ry="2.2" fill="%s" fill-opacity="0.8"/></g>' % (
			stars, arcs, horizon, ORANGE[200], _n(horizon - 5), PALE),
		'<rect x="5" y="%s" width="62" height="1.6" rx="0.8" fill="url(#horizon)"/>' % _n(horizon - 0.8),
		glints,
		"</g>",
		'<rect x="5.75" y="5.75" width="60.5" height="100.5" rx="2" fill="none" stroke="%s" stroke-width="1"/>' % BRAND_GOLD,
	])
	return document("Afterglow card back: the sun on the horizon (selected)",
		"Master in the bitmap's pixels (72 x 112), drawn at 4x; replaces cards.dll bitmap 54 (Background_1, the back\nSolitaire and Spider Solitaire start with), the one back that carries the ReactOS logo.", body, defs)


# ---- alternative backs (review only) --------------------------------------------------------------------------------------------------------------
def lattice():
	"""A dusk lattice of thin horizon-violet diagonals with small gold suns at the crossings, and a sun medallion in the middle."""
	defs = vertical("sky", 4, 108, ((0, SKY1), (0.5, SKY4), (1, SKY1)))
	defs += '<clipPath id="panel"><rect x="6.5" y="6.5" width="59" height="99" rx="1.5"/></clipPath>'
	defs += '<clipPath id="medal"><rect x="20" y="40" width="32" height="20"/></clipPath>'
	lines = []
	for index in range(-12, 13):
		offset = index * 9
		lines.append("M%s 0 L%s 112" % (_n(36 + offset - 56 * 0.6), _n(36 + offset + 56 * 0.6)))
		lines.append("M%s 0 L%s 112" % (_n(36 + offset + 56 * 0.6), _n(36 + offset - 56 * 0.6)))
	dots = []
	for row in range(-1, 15):
		for column in range(-1, 10):
			x = 36 + (column - 4) * 9 + (4.5 if row % 2 else 0)
			y = 56 + (row - 6) * 7.5
			dots.append('<circle cx="%s" cy="%s" r="0.9" fill="%s"/>' % (_n(x), _n(y), ORANGE[200]))
	body = "".join([
		frame("url(#sky)"),
		'<g clip-path="url(#panel)"><path d="%s" fill="none" stroke="%s" stroke-width="0.6"/>%s</g>' % (" ".join(lines), HORIZON, "".join(dots)),
		'<circle cx="36" cy="56" r="13" fill="%s" stroke="%s" stroke-width="1"/>' % (SKY1, BRAND_GOLD),
		'<g clip-path="url(#medal)"><circle cx="36" cy="60" r="10" fill="%s"/><circle cx="36" cy="60" r="7" fill="%s"/><circle cx="36" cy="60" r="5" fill="%s"/></g>' % (
			SKY4, SKY7, ORANGE[200]),
		'<rect x="25" y="59.4" width="22" height="1.2" rx="0.6" fill="%s"/>' % BRAND_GOLD,
	])
	return document("Afterglow card back: dusk lattice (review only)",
		"Review only, not shipped: an alternative for cards.dll bitmap 54, in the same frame as card-back-sunset.svg.", body, defs)


def rays():
	"""The whole sun at the centre of a violet-to-rose sky, its rays reaching to the gold border, the same either way up."""
	defs = '<radialGradient id="glow" cx="36" cy="56" r="60" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="%s"/><stop offset="0.45" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>' % (
		SKY7, SKY4, SKY1)
	defs += '<clipPath id="panel"><rect x="6.5" y="6.5" width="59" height="99" rx="1.5"/></clipPath>'
	beams = []
	for index in range(24):
		angle = math.radians(index * 15 + 7.5)
		inner, outer = 14, 70
		beams.append("M%s %s L%s %s" % (_n(36 + inner * math.cos(angle)), _n(56 + inner * math.sin(angle)), _n(36 + outer * math.cos(angle)),
			_n(56 + outer * math.sin(angle))))
	body = "".join([
		frame("url(#glow)"),
		'<g clip-path="url(#panel)"><path d="%s" fill="none" stroke="%s" stroke-width="1.1" stroke-opacity="0.55" stroke-linecap="round"/></g>' % (
			" ".join(beams), ORANGE[200]),
		'<circle cx="36" cy="56" r="12" fill="%s" fill-opacity="0.35"/><circle cx="36" cy="56" r="9" fill="%s"/>' % (ORANGE[200], ORANGE[200]),
		'<ellipse cx="33" cy="52.5" rx="3.6" ry="2" fill="%s" fill-opacity="0.8"/>' % PALE,
	])
	return document("Afterglow card back: sun and rays (review only)",
		"Review only, not shipped: an alternative for cards.dll bitmap 54, in the same frame as card-back-sunset.svg.", body, defs)


# ---- the empty-pile marks on the dusk felt (cards.dll 67 and 68) -----------------------------------------------------------------------------------
def mark_x():
	body = '<rect x="0" y="0" width="%d" height="%d" fill="%s"/><path d="M22 42 L50 70 M50 42 L22 70" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"/>' % (
		WIDTH, HEIGHT, FELT, RED[200])
	return document("Afterglow empty-pile mark: the cross", "Master in the bitmap's pixels (72 x 112), drawn at 4x; replaces cards.dll bitmap 67 (XSign, cardlib's CS_EI_X), drawn on\nthe proposed dusk felt (%s), so it ships with the felt patch." % FELT, body)


def mark_o():
	body = '<rect x="0" y="0" width="%d" height="%d" fill="%s"/><circle cx="36" cy="56" r="16" fill="none" stroke="%s" stroke-width="6"/>' % (WIDTH, HEIGHT, FELT,
		ORANGE[200])
	return document("Afterglow empty-pile mark: the ring", "Master in the bitmap's pixels (72 x 112), drawn at 4x; replaces cards.dll bitmap 68 (OSign, cardlib's CS_EI_CIRC: Solitaire's\nempty deck, click to deal again), drawn on the proposed dusk felt (%s), so it ships with the felt patch." % FELT, body)


# ---- the other eleven backs (cards.dll bitmaps 55 to 65, Solitaire's Deck dialog) --------------------------------------------------------------
BACKS = []  # (file stem, resource, label, drawing)
STOCK_FRAME = "M3.5 3.5"


def back(stem, resource, label):
	def register_back(draw):
		BACKS.append((stem, resource, label, draw))
		return draw
	return register_back


def back_document(stem, resource, label, body, defs=""):
	return document("Afterglow card back: %s" % label,
		"Master in the bitmap's pixels (72 x 112), drawn at 4x; replaces cards.dll bitmap %d (Background_%d), one of the neutral backs Solitaire's Deck dialog offers." % (
			resource, resource - 53), body, defs)


def panel_clip():
	return '<clipPath id="panel"><rect x="6.5" y="6.5" width="59" height="99" rx="1.5"/></clipPath>'


@back("rings", 55, "rings")
def back_rings():
	"""Ripples of a sunrise: concentric gold rings that thin out from a small sun, on the dusk sky."""
	defs = vertical("sky", 4, 108, ((0, SKY1), (0.5, SKY4), (1, SKY1))) + panel_clip()
	rings = "".join('<circle cx="36" cy="56" r="%s" fill="none" stroke="%s" stroke-width="%s" stroke-opacity="%s"/>' % (_n(r), ORANGE[200] if index % 2 else HORIZON, _n(1.5 - index * 0.09), _n(0.95 - index * 0.05))
		for index, r in enumerate(range(9, 66, 5)))
	body = frame("url(#sky)") + '<g clip-path="url(#panel)">%s</g><circle cx="36" cy="56" r="5" fill="%s"/><ellipse cx="34.5" cy="54" rx="2" ry="1.1" fill="%s" fill-opacity="0.8"/>' % (rings, ORANGE[200], PALE)
	return back_document("rings", 55, "rings", body, defs)


@back("horizon", 56, "horizon")
def back_horizon():
	"""Bands of the dusk sky stacked from night to rose with a gold line where they meet and a pale line under it."""
	bands = [SKY1, "#262c5e", "#2e3468", SKY4, "#5a3f6c", SKY7, "#8d5160"]
	height = 101.0 / len(bands)
	rects = "".join('<rect x="6" y="%s" width="60" height="%s" fill="%s"/>' % (_n(5 + index * height), _n(height + 0.2), colour) for index, colour in enumerate(bands))
	lines = "".join('<rect x="6" y="%s" width="60" height="0.9" fill="%s" fill-opacity="%s"/>' % (_n(5 + (index + 1) * height - 0.4), ORANGE[200] if index == 4 else HORIZON, "0.95" if index == 4 else "0.45") for index in range(len(bands) - 1))
	body = frame(SKY1) + '<g clip-path="url(#panel)">%s%s</g>' % (rects, lines)
	return back_document("horizon", 56, "horizon", body, panel_clip())


@back("lantern", 57, "lantern")
def back_lantern():
	"""A paper lantern glowing gold on a string over the dusk sky, with a glow round it, a tassel and a few stars."""
	defs = vertical("sky", 4, 108, ((0, SKY1), (1, SKY4))) + panel_clip()
	defs += '<radialGradient id="glow" cx="36" cy="56" r="34" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="%s" stop-opacity="0.55"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (ORANGE[200], ORANGE[200])
	stars = "".join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (_n(x), _n(y), _n(r), PALE) for x, y, r in STARS)
	body = "".join([frame("url(#sky)"), '<g clip-path="url(#panel)"><rect x="6" y="6" width="60" height="100" fill="url(#glow)"/>%s' % stars,
		'<path d="M36 6 V28" stroke="%s" stroke-width="0.8"/>' % HORIZON,
		'<rect x="31" y="26" width="10" height="3" rx="1.2" fill="%s"/><rect x="31" y="83" width="10" height="3" rx="1.2" fill="%s"/>' % (ORANGE[500], ORANGE[500]),
		'<ellipse cx="36" cy="56" rx="16" ry="27" fill="%s"/><ellipse cx="36" cy="56" rx="10" ry="27" fill="%s"/><ellipse cx="36" cy="56" rx="4" ry="27" fill="%s"/>' % (ORANGE[300], ORANGE[200], BRAND_GOLD),
		'<rect x="20" y="40" width="32" height="1.1" fill="%s" fill-opacity="0.6"/><rect x="20" y="72" width="32" height="1.1" fill="%s" fill-opacity="0.6"/>' % (ORANGE[500], ORANGE[500]),
		'<path d="M36 86 V94 M33 94 H39" stroke="%s" stroke-width="1" stroke-linecap="round"/></g>' % ORANGE[200]])
	return back_document("lantern", 57, "lantern", body, defs)


@back("moon", 58, "moon")
def back_moon():
	"""A crescent moon over still water, its reflection broken into three strokes, on the night end of the dusk."""
	horizon = 72
	defs = vertical("sky", 4, horizon, ((0, "#141634"), (1, SKY4))) + vertical("water", horizon, 108, ((0, SKY4), (1, "#141634"))) + panel_clip()
	stars = "".join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (_n(x), _n(y), _n(r), PALE) for x, y, r in STARS)
	body = "".join([frame("url(#sky)"), '<g clip-path="url(#panel)">%s<rect x="6" y="%d" width="60" height="40" fill="url(#water)"/>' % (stars, horizon),
		'<circle cx="36" cy="40" r="14" fill="%s"/><circle cx="41" cy="37" r="12" fill="#262c5e"/>' % BRAND_GOLD,
		'<rect x="6" y="%s" width="60" height="1.2" fill="%s" fill-opacity="0.7"/>' % (_n(horizon - 0.6), HORIZON),
		'<rect x="29" y="78" width="14" height="1.4" rx="0.7" fill="%s" fill-opacity="0.8"/><rect x="31" y="83" width="10" height="1.4" rx="0.7" fill="%s" fill-opacity="0.6"/><rect x="33" y="88" width="6" height="1.4" rx="0.7" fill="%s" fill-opacity="0.45"/></g>' % (BRAND_GOLD, BRAND_GOLD, BRAND_GOLD)])
	return back_document("moon", 58, "moon", body, defs)


@back("ridges", 59, "ridges")
def back_ridges():
	"""Four ridges of hills, each paler and nearer, under a rose sky with a small gold sun."""
	defs = vertical("sky", 4, 90, ((0, SKY4), (0.6, SKY7), (1, "#a8605a"))) + panel_clip()
	ridges = []
	for index, (colour, base, amp) in enumerate(((SKY4, 56, 9), ("#3a3a74", 66, 8), ("#262c5e", 78, 7), ("#161a40", 90, 6))):
		pts = ["M6 %s" % _n(base)]
		for k in range(0, 13):
			x = 6 + k * 5
			pts.append("L%s %s" % (x, _n(base - amp * (0.5 + 0.5 * math.sin(k * 1.1 + index * 1.7)))))
		pts.append("L66 108 L6 108 Z")
		ridges.append('<path d="%s" fill="%s"/>' % (" ".join(pts), colour))
	body = frame("url(#sky)") + '<g clip-path="url(#panel)"><circle cx="48" cy="36" r="6" fill="%s"/>%s</g>' % (ORANGE[200], "".join(ridges))
	return back_document("ridges", 59, "ridges", body, defs)


@back("stars", 60, "stars")
def back_stars():
	"""A field of small gold four-point stars on a regular grid on the night sky, a larger one in the middle."""
	defs = vertical("sky", 4, 108, ((0, SKY1), (1, "#161a40"))) + panel_clip()

	def star(cx, cy, r, colour, opacity=1):
		k = r * 0.28
		return '<path d="M%s %s L%s %s L%s %s L%s %s L%s %s L%s %s L%s %s L%s %s Z" fill="%s" fill-opacity="%s"/>' % (
			_n(cx), _n(cy - r), _n(cx + k), _n(cy - k), _n(cx + r), _n(cy), _n(cx + k), _n(cy + k), _n(cx), _n(cy + r), _n(cx - k), _n(cy + k), _n(cx - r), _n(cy), _n(cx - k), _n(cy - k), colour, opacity)
	field = []
	for row in range(7):
		for column in range(5):
			x = 14 + column * 11 + (5.5 if row % 2 else 0)
			if 8 < x < 64:
				field.append(star(x, 14 + row * 14, 2.4, ORANGE[200], 0.8))
	body = frame("url(#sky)") + '<g clip-path="url(#panel)">%s%s</g>' % ("".join(field), star(36, 56, 9, BRAND_GOLD))
	return back_document("stars", 60, "stars", body, defs)


@back("waves", 61, "waves")
def back_waves():
	"""Rows of gold-edged waves, offset from row to row, on the dusk sea."""
	defs = vertical("sky", 4, 108, ((0, SKY4), (1, "#161a40"))) + panel_clip()
	rows = []
	for row in range(9):
		y = 14 + row * 10.5
		shift = 5 if row % 2 else 0
		path = "M%s %s" % (-4 + shift, _n(y)) + "".join(" q4 -5 8 0" for _ in range(9))
		rows.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.2" stroke-opacity="%s" stroke-linecap="round"/>' % (path, ORANGE[200] if row % 3 == 0 else HORIZON, "0.9" if row % 3 == 0 else "0.6"))
	body = frame("url(#sky)") + '<g clip-path="url(#panel)">%s</g>' % "".join(rows)
	return back_document("waves", 61, "waves", body, defs)


@back("aurora", 62, "aurora")
def back_aurora():
	"""Three soft ribbons of rose, gold and violet drifting down the night sky."""
	defs = vertical("sky", 4, 108, ((0, "#141634"), (1, SKY1))) + panel_clip()
	ribbons = []
	for colour, offset, opacity in ((PURPLE[300], 0, 0.55), (RED[200], 14, 0.4), (ORANGE[200], 28, 0.5)):
		ribbons.append('<path d="M%s 6 C%s 30 %s 50 %s 70 S%s 100 %s 108" fill="none" stroke="%s" stroke-width="9" stroke-opacity="%s" stroke-linecap="round"/>' % (
			14 + offset, 30 + offset, 14 + offset, 28 + offset, 40 + offset, 24 + offset, colour, opacity))
	stars = "".join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (_n(x), _n(y), _n(r), PALE) for x, y, r in STARS)
	body = frame("url(#sky)") + '<g clip-path="url(#panel)">%s%s</g>' % (stars, "".join(ribbons))
	return back_document("aurora", 62, "aurora", body, defs)


@back("petals", 63, "petals")
def back_petals():
	"""Eight gold petals round a small sun, repeated at the four corners at half size, on the rose end of the dusk."""
	defs = vertical("sky", 4, 108, ((0, SKY4), (1, SKY1))) + panel_clip()

	def flower(cx, cy, scale):
		petals = "".join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" fill-opacity="0.9" transform="rotate(%d %s %s)"/>' % (_n(cx), _n(cy - 11 * scale), _n(3.6 * scale), _n(8 * scale), ORANGE[200] if index % 2 else BRAND_GOLD, index * 45, _n(cx), _n(cy))
			for index in range(8))
		return petals + '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (_n(cx), _n(cy), _n(4 * scale), SKY7)
	body = frame("url(#sky)") + '<g clip-path="url(#panel)">%s%s</g>' % ("".join(flower(x, y, 0.45) for x, y in ((14, 16), (58, 16), (14, 96), (58, 96))), flower(36, 56, 1))
	return back_document("petals", 63, "petals", body, defs)


@back("sail", 64, "sail")
def back_sail():
	"""A small sailing boat with a gold sail on the dusk sea under a low sun."""
	horizon = 66
	defs = vertical("sky", 4, horizon, ((0, SKY1), (0.6, SKY4), (1, SKY7))) + vertical("water", horizon, 108, ((0, "#262c5e"), (1, "#141634"))) + panel_clip()
	body = "".join([frame("url(#sky)"), '<g clip-path="url(#panel)"><rect x="6" y="%d" width="60" height="42" fill="url(#water)"/>' % horizon,
		'<circle cx="52" cy="%d" r="7" fill="%s"/>' % (horizon, ORANGE[200]),
		'<rect x="6" y="%s" width="60" height="1.2" fill="%s" fill-opacity="0.8"/>' % (_n(horizon - 0.6), BRAND_GOLD),
		'<path d="M34 28 V62" stroke="%s" stroke-width="1.1"/><path d="M35.5 30 L47 58 H35.5 Z" fill="%s"/><path d="M32.5 36 L24 58 H32.5 Z" fill="%s"/>' % (INDIGO[200], BRAND_GOLD, ORANGE[300]),
		'<path d="M22 62 H48 L44 67 H26 Z" fill="%s"/>' % VOIDN_DARK,
		'<rect x="30" y="72" width="14" height="1.3" rx="0.65" fill="%s" fill-opacity="0.7"/><rect x="26" y="77" width="22" height="1.3" rx="0.65" fill="%s" fill-opacity="0.5"/></g>' % (ORANGE[200], ORANGE[200])])
	return back_document("sail", 64, "sail", body, defs)


@back("path", 65, "path")
def back_path():
	"""A winding path of gold stepping stones climbing to a small sun at the top of the dusk sky."""
	defs = vertical("sky", 4, 108, ((0, SKY7), (0.35, SKY4), (1, SKY1))) + panel_clip()
	stones = []
	for index in range(11):
		t = index / 10
		y = 98 - t * 74
		x = 36 + math.sin(t * 5.2) * 14 * (1 - t * 0.5)
		stones.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" fill-opacity="%s"/>' % (_n(x), _n(y), _n(6 - t * 3.6), _n(2.6 - t * 1.3), ORANGE[200], _n(0.95 - t * 0.35)))
	body = frame("url(#sky)") + '<g clip-path="url(#panel)"><circle cx="36" cy="18" r="9" fill="%s" fill-opacity="0.35"/><circle cx="36" cy="18" r="5.5" fill="%s"/>%s</g>' % (ORANGE[200], BRAND_GOLD, "".join(stones))
	return back_document("path", 65, "path", body, defs)


VOIDN_DARK = "#1f2230"


def main():
	if len(sys.argv) != 2:
		sys.exit("usage: gen_cards.py OUT_DIR")
	out = sys.argv[1]
	os.makedirs(os.path.join(out, "alternatives"), exist_ok=True)
	files = {
		"card-back-sunset.svg": sunset(),
		"card-x.svg": mark_x(),
		"card-o.svg": mark_o(),
		"alternatives/card-back-lattice.svg": lattice(),
		"alternatives/card-back-rays.svg": rays(),
	}
	for stem, _resource, _label, draw in BACKS:
		files["card-back-%s.svg" % stem] = draw()
	for name, text in files.items():
		with open(os.path.join(out, name), "w") as handle:
			handle.write(text)
	print("card masters", len(files))


if __name__ == "__main__":
	main()
