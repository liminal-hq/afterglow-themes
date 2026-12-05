#!/usr/bin/env python3
# Afterglow icons, icon sweep: the Afterglow mark as an icon, drawn as the boot logo and the Setup header draw it.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. The mark is the boot
# logo's composition (desktop/boot/boot-logo.svg): stepped arcs from dusk to rose around a gold half-sun with a pale cap, on a cream
# horizon line, dark water below. The Setup header (desktop/setup/setup-header.svg), the Shut Down mark and the Start orb already draw
# it this way; this icon puts the same picture on set E's plate, so the slots that held the ReactOS logo (user32 105, Setup 3001, the
# On-Screen Keyboard's logo key) show the mark itself and not the Dusk sun the screen icons use. The arc colours are the boot palette's
# dusk and rose bands (desktop/boot/palette.json, entries 6, 8 and 10), the sun its bright gold and its pale cap. Flat fills, as the mark
# is flat everywhere it appears; no blur, no gloss. Deterministic: no randomness, no clock, no environment input.

# Filled in by register(): the helpers and colours of gen_e.py, under the names set E uses.
SHARED = ("ORANGE", "BRAND_GOLD", "PALE", "TILE", "RR", "circ", "_n")

ICONS = []  # (id, kind, tier, draw, label, group)
ART16 = {}
ARCS = ("#35366a", "#523d6c", "#7a4562")  # boot palette 6, 8 and 10: the dusk band, dusk to rose, the innermost rose arc


def icon(icon_id, label, group):
	def register_draw(draw):
		ICONS.append((icon_id, "tile", "tile", draw, label, group))
		return draw
	return register_draw


@icon("afterglow-mark", "Afterglow mark", "Desktop and shell")
def draw_afterglow_mark(pen):
	cx, horizon = 24, 30
	inner = RR(5, 5, 38, 38, 8)
	pen.raw('<g clip-path="url(#%s)">' % pen.clip(inner))
	pen.raw('<g clip-path="url(#%s)">' % pen.clip(RR(0, 0, 48, horizon, 0.01)))
	for radius, colour in zip((17, 13.5, 10.2), ARCS):
		pen.fill(circ(cx, horizon, radius), colour)
	pen.fill(circ(cx, horizon, 6.8), ORANGE[200])
	pen.fill("M%s %s a3.6 2 0 1 1 7.2 0 a3.6 2 0 1 1 -7.2 0 Z" % (_n(cx - 3.6), _n(horizon - 4.2)), BRAND_GOLD)
	pen.raw("</g>")
	pen.fill(RR(0, horizon, 48, 18, 0.01), TILE)
	pen.fill(RR(5, horizon - 0.6, 38, 1.4, 0.01), PALE)
	pen.fill("M9 %s a15 1.6 0 1 0 30 0 Z" % _n(horizon + 3), ARCS[0])
	pen.raw("</g>")


def mark16():
	"""The 16 px frame, computed from the same circles on the pixel grid: arcs 6, 8 and 10 as the sky details 6 and 7 and the rose 7."""
	rows = [list("." * 16) for _ in range(16)]
	for y in range(1, 15):
		for x in range(1, 15):
			if (x in (1, 14)) and (y in (1, 14)):
				continue
			rows[y][x] = "K" if (y == 1 or x == 1) else "k"
	cx, horizon = 8.0, 10
	for y in range(2, horizon):
		for x in range(2, 14):
			d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - horizon) ** 2) ** 0.5
			if d < 3.4:
				rows[y][x] = "2"
			elif d < 5.0:
				rows[y][x] = "7"
			elif d < 6.6:
				rows[y][x] = "6"
	top = min(y for y in range(16) for x in range(16) if rows[y][x] == "2")
	for x in range(16):
		if rows[top][x] == "2":
			rows[top][x] = "f"
	for x in range(2, 14):
		rows[horizon][x] = "f"
		for y in range(horizon + 1, 14):
			rows[y][x] = "8"
	rows[horizon + 1][4:12] = list("66666666")
	return ["".join(row) for row in rows]


ART16["afterglow-mark"] = mark16()


def register(gen):
	"""Bind set E's helpers, add the mark to gen_e.py's inventory and its 16 px frame to hint16_v2.py's table."""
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
