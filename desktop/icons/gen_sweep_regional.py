#!/usr/bin/env python3
# Afterglow icons, icon sweep: the Regional icon's formats variant and its flag variants for Canada, France and the United Kingdom.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace, so every icon here is
# drawn by set E's Pen with the same materials, plate, profiles and contact shadows. The globe is the shipped `regional` globe (violet,
# gold land), drawn smaller and to the upper left, as the formats variant (`regional-formats`, a paper clock badge) first drew it. The flag
# variants keep that globe and put a flag in the badge's place, so the four read as one family: the globe says "regions", the badge says
# which part of them. Each flag is our own geometry in Afterglow tokens: rose for red, paper for white and the brand blue's 400 step for
# blue, with no photograph, no traced emblem and no official artwork. The maple leaf is outlined from eleven points a side on this grid, the
# Union flag is two crosses and two saltires without the counterchange, and every flag is drawn at 3:2 so the three share one badge.
# Every icon here has a hand-placed 16 px frame, because a flag is only worth showing if it is recognizable there.
# Deterministic: no randomness, no clock, no environment input.

# Filled in by register(): the helpers and colours of gen_e.py, under the names set E uses.
SHARED = ("MATS", "SHADOW", "ORANGE", "RED", "PURPLE", "INDIGO", "PAPER", "RR", "poly", "circ", "_n", "mix", "ramp", "Mat", "Pen")

ICONS = []  # (id, kind, tier, draw, label, group)
GROUP = ("Regional variants", "Control Panel applets")  # the new sheet group and the group it follows
ART16 = {}  # id -> 16 rows of 16 characters, in hint16_v2.py's alphabet plus "b" and "B" (flag blue and its 16 px edge)


def icon(icon_id, label):
	def register_draw(draw):
		ICONS.append((icon_id, "tile", "tile", draw, label, GROUP[0]))
		return draw
	return register_draw


# ---- the shared parts ---------------------------------------------------------------------------------------------------------------------------
GLOBE = (21, 21, 12)  # the formats variant's globe: centre and radius on the 48 grid
BADGE = (25.5, 29, 17, 11.5)  # the flag badge: x, y, width and height (3:2 within half a unit), in the clock badge's corner


def small_globe(pen):
	"""The shipped Regional globe, smaller and to the upper left, so a badge fits in the lower-right corner."""
	cx, cy, r = GLOBE
	pen.face(circ(cx, cy, r), MATS["violet"])
	pen.raw('<g clip-path="url(#%s)">' % pen.clip(circ(cx, cy, r - 0.6)))
	pen.fill("M13 13 C17.5 10 20.5 14 18.8 17.4 C17 20.8 13.5 20 12.5 17 Z", ORANGE[200])
	pen.fill("M23.5 19.5 C28 18.5 31 23 27.5 29.5 C24.5 27.6 23 23.5 23.5 19.5 Z", ORANGE[200])
	pen.raw("</g>")


def maple_d(cx, cy, s):
	"""A stylized maple leaf, eleven points a side and a stem, about 2s wide and 2s tall, centred on (cx, cy)."""
	half = [(0, -1), (0.2, -0.62), (0.44, -0.72), (0.36, -0.28), (0.92, -0.44), (0.78, -0.12), (0.98, 0.04), (0.5, 0.34), (0.58, 0.56),
		(0.1, 0.46), (0.1, 0.98)]
	points = half + [(-x, y) for x, y in reversed(half[1:])]
	return poly([(cx + x * s, cy + y * s, 0.15 * s if index in (0, 10, 11) else 0.08 * s) for index, (x, y) in enumerate(points)])


def flag(pen, x, y, w, h, country):
	"""A flag as a paper face with its colour fields clipped inside, then the face's own inner edge laid back over the fields."""
	outline = RR(x, y, w, h, 1.6)
	pen.shadow(x, x + w, y + h, SHADOW["lift"])
	pen.face(outline, MATS["paper"])
	pen.raw('<g clip-path="url(#%s)">' % pen.clip(outline))
	if country == "ca":
		bar = w / 4
		pen.fill(RR(x - 1, y - 1, bar + 1, h + 2, 0.01), RED[200])
		pen.fill(RR(x + w - bar, y - 1, bar + 1, h + 2, 0.01), RED[200])
		pen.fill(maple_d(x + w / 2, y + h / 2 - 0.2 * h / 12, h * 0.36), RED[200])
	elif country == "fr":
		third = w / 3
		pen.fill(RR(x - 1, y - 1, third + 1, h + 2, 0.01), FLAG_BLUE)
		pen.fill(RR(x + 2 * third, y - 1, third + 1, h + 2, 0.01), RED[200])
	elif country == "gb":
		pen.fill(RR(x - 1, y - 1, w + 2, h + 2, 0.01), FLAG_BLUE)
		diagonals = "M%s %s L%s %s M%s %s L%s %s" % (_n(x), _n(y), _n(x + w), _n(y + h), _n(x + w), _n(y), _n(x), _n(y + h))
		pen.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (diagonals, PAPER[900], _n(h * 0.22)))
		pen.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (diagonals, RED[200], _n(h * 0.08)))
		cross = "M%s %s H%s M%s %s V%s" % (_n(x), _n(y + h / 2), _n(x + w), _n(x + w / 2), _n(y), _n(y + h))
		pen.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (cross, PAPER[900], _n(h * 0.34)))
		pen.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (cross, RED[200], _n(h * 0.2)))
	pen.raw("</g>")
	edge, opacity, width = pen.edge_paint(MATS["paper"], 2 * pen.u)
	pen.raw('<g clip-path="url(#%s)"><path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-opacity="%s"/></g>' % (
		pen.clip(outline), outline, edge, _n(width), _n(opacity)))


def badge_flag(country):
	def draw(pen):
		small_globe(pen)
		flag(pen, *BADGE, country)
	return draw


# ---- the icons ------------------------------------------------------------------------------------------------------------------------------------
@icon("regional-formats", "Regional Options (formats)")
def draw_regional_formats(pen):
	"""The globe with a paper clock badge: formats for numbers, currency, dates and times."""
	small_globe(pen)
	pen.shadow(26.5, 41.5, 41.5, SHADOW["lift"])
	pen.face(circ(34, 34, 7.5), MATS["paper"])
	pen.line("M34 30.2 V34 L36.8 35.6", ORANGE[300], 1.8)


for _country, _label in (("ca", "Canada"), ("fr", "France"), ("gb", "United Kingdom")):
	icon("regional-" + _country, "Regional, " + _label)(badge_flag(_country))


# The second composition the sheet shows, flag forward: a larger flag in front of a globe that sits behind it to the upper left. It reads
# better at 16 px but loses the family resemblance to `regional` and `regional-formats`; kept here, not registered, for the review sheet.
def draw_flag_forward(country):
	def draw(pen):
		pen.face(circ(19, 18, 11), MATS["violet"])
		pen.raw('<g clip-path="url(#%s)">' % pen.clip(circ(19, 18, 10.4)))
		pen.fill("M11 10 C15.5 7 18.5 11 16.8 14.4 C15 17.8 11.5 17 10.5 14 Z", ORANGE[200])
		pen.fill("M21.5 16.5 C26 15.5 29 20 25.5 26.5 C22.5 24.6 21 20.5 21.5 16.5 Z", ORANGE[200])
		pen.raw("</g>")
		flag(pen, 16.5, 21.5, 25.5, 17, country)
	return draw


ALTERNATIVES = {"flagfwd-" + country: draw_flag_forward(country) for country in ("ca", "fr", "gb")}


# ---- hand-placed 16 px frames ------------------------------------------------------------------------------------------------------------------
# The plate is hint16_v2.py's (K rim, k sky); the globe is an 8 px violet disc at the upper left with gold land; the badge is an 8 x 5 flag
# (or the 7 x 6 clock) at the lower right, columns 7 to 14, so the shortcut arrow's corner (columns 0 to 7, rows 8 to 15) loses one column
# at most. The flags have no edge pixels: at this size a darker rim eats a third of each field, and the plate behind already separates them.
def plate16():
	rows = [list("." * 16) for _ in range(16)]
	for y in range(1, 15):
		for x in range(1, 15):
			if (x in (1, 14)) and (y in (1, 14)):
				continue
			rows[y][x] = "K" if (y == 1 or x == 1) else "k"
	return rows


GLOBE16 = [
	"..VVVV..",
	".V22vvV.",
	"V222vvvV",
	"Vv2vvvvV",
	"Vvvvv22V",
	"Vvvv22vV",
	".VvvvvV.",
	"..VVVV..",
]

BADGES16 = {
	# the paper clock: a disc with gold hands
	"formats": [
		"..PPP..",
		".PpppP.",
		"Ppp^ppP",
		"Ppp^^pP",
		"PppppP.",
		".PPPP..",
	],
	# Canada: red bars and a white pale holding a red leaf on its stem (a plain cross would read as another flag)
	"ca": [
		"rr4++4rr",
		"rr++++rr",
		"rr4++4rr",
		"rr44+4rr",
		"rr4444rr",
	],
	# France: blue, white and red bands
	"fr": [
		"bbb44rrr",
		"bbb44rrr",
		"bbb44rrr",
		"bbb44rrr",
		"bbb44rrr",
	],
	# The Union flag: blue corners, white saltire pixels, the red cross
	"gb": [
		"4bb++bb4",
		"b44++44b",
		"++++++++",
		"b44++44b",
		"4bb++bb4",
	],
}


def frame16(badge):
	rows = plate16()
	for row_index, row in enumerate(GLOBE16):
		for column_index, character in enumerate(row):
			if character != ".":
				rows[2 + row_index][2 + column_index] = character
	block = BADGES16[badge]
	top, left = (8, 8) if badge == "formats" else (9, 7)
	for row_index, row in enumerate(block):
		for column_index, character in enumerate(row):
			if character != ".":
				rows[top + row_index][left + column_index] = character
	return ["".join(row) for row in rows]


ART16["regional-formats"] = frame16("formats")
for _country in ("ca", "fr", "gb"):
	ART16["regional-" + _country] = frame16(_country)


def register(gen):
	"""Bind set E's helpers, add the icons to gen_e.py's inventory under their own sheet group, and add the hand-placed 16 px frames and the
	flag blue to hint16_v2.py's tables."""
	globals().update({name: getattr(gen, name) for name in SHARED})
	globals()["FLAG_BLUE"] = gen.ramp(BRAND_BLUE)[400]
	names = [name for name, _ in gen.GROUPS]
	if GROUP[0] not in names:
		gen.GROUPS.insert(names.index(GROUP[1]) + 1, (GROUP[0], []))
	listings = {name: items for name, items in gen.GROUPS}
	for icon_id, kind, tier, draw, label, group in ICONS:
		gen.I[icon_id] = (kind, tier, draw)
		listings[group].append((icon_id, label))
		if hasattr(gen, "LABEL"):
			gen.LABEL[icon_id] = label
	blue = gen.Mat("flag blue", FLAG_BLUE, gen.ramp(BRAND_BLUE)[300], gen.ramp(BRAND_BLUE)[500], gen.ramp(BRAND_BLUE)[600], "blue 400")
	gen.V16.COLOURS.update({"b": blue.base, "B": blue.px_edge()})
	for icon_id, rows in ART16.items():
		assert len(rows) == 16 and all(len(row) == 16 for row in rows), icon_id
		gen.V16.ART[icon_id] = rows
		if icon_id not in gen.HINTED:
			gen.HINTED.append(icon_id)


BRAND_BLUE = "#60a5fa"  # palette.mjs brand blue; its ramp follows hues.mjs like the other hues gen_e.py ramps
FLAG_BLUE = None  # set by register(): the brand blue's 400 step
