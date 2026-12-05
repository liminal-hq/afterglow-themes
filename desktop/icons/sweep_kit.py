#!/usr/bin/env python3
# Afterglow icons, icon sweep: the shared kit the gen_sweep_*.py files draw with.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own, and not registered by gen_e.py (its name does not start with gen_sweep_): each gen_sweep_*.py loads it by path, makes a
# Pack, decorates its drawings with pack.icon(...), and calls pack.register(gen) from its own register(gen). The kit holds the pieces the
# sweep repeats so that no sweep file forks set E's drawing code: the badge discs and glyphs for the lower right corner, the printer, device
# and page bodies the families share, and a small pixel toolkit (shapes on a 16 x 16 grid with set E's 16 px alphabet) for hand-placed
# 16 px frames. Every colour is a gen_e.py token; nothing here picks a colour by eye. Deterministic: no randomness, no clock.
import math

# Filled in by bind(): set E's helpers and tokens under the names gen_e.py uses.
SHARED = ("MATS", "SHADOW", "ORANGE", "RED", "PURPLE", "INDIGO", "PAPER", "VOIDN", "BRAND_GOLD", "PALE", "SKY1", "SKY4", "SKY7", "HORIZON", "TILE",
	"DARK", "GLYPH", "GLYPH_D", "LINE", "RR", "circ", "ring", "ellipse_d", "poly", "rot", "_n", "page", "bars", "monitor", "globe", "gear", "keys", "window",
	"drive", "build", "Pen", "plate", "page_d", "fold_d", "arrow_small", "bin_", "I", "FG", "M1")


def bind(gen):
	globals().update({name: getattr(gen, name) for name in SHARED})
	globals()["G"] = gen.MATS


# ---- registration ------------------------------------------------------------------------------------------------------------------------------
class Pack:
	"""The icons and 16 px frames of one sweep file, and the registration gen_e.py's register(gen) contract asks for."""

	def __init__(self):
		self.icons = []  # (id, kind, tier, draw, label, group)
		self.art16 = {}
		self.keylined = set()
		self.keylined16 = set()
		self.new_groups = []  # (group, after)
		self.bases16 = {}  # base id -> 16 rows: a hand-placed base for badged icons whose base master has no frame of its own
		self.over16 = []  # (id, base id, badge kind, material): 16 px frames built from the base's hinted frame and a pixel badge

	def icon(self, icon_id, label, group, kind="tile", tier="tile", keyline=False):
		def register_draw(draw):
			self.icons.append((icon_id, kind, tier, draw, label, group))
			if keyline:
				self.keylined.add(icon_id)
			return draw
		return register_draw

	def composed(self, icon_id, label, group, base, over, tier="body"):
		"""An icon that is an existing master with an overlay (a badge, a mark) drawn over it."""
		self.icons.append((icon_id, "built", tier, composed(base, over), label, group))
		if getattr(over, "kind", None):
			self.over16.append((icon_id, base, over.kind, over.mat))

	def frame16(self, icon_id, rows, keyline=False):
		rows = ["".join(row) for row in rows]
		assert len(rows) == 16 and all(len(row) == 16 for row in rows), icon_id
		self.art16[icon_id] = rows
		if keyline:
			self.keylined16.add(icon_id)

	def register(self, gen):
		bind(gen)
		names = [name for name, _ in gen.GROUPS]
		for group, after in self.new_groups:
			if group not in names:
				gen.GROUPS.insert([name for name, _ in gen.GROUPS].index(after) + 1, (group, []))
		listings = {name: items for name, items in gen.GROUPS}
		for icon_id, kind, tier, draw, label, group in self.icons:
			assert icon_id not in gen.I, "icon %s is already drawn" % icon_id
			gen.I[icon_id] = (kind, tier, draw)
			listings[group].append((icon_id, label))
		gen.KEYLINED.update(self.keylined)
		for base, rows in self.bases16.items():
			gen.V16.ART["~" + base] = ["".join(row) for row in rows]
		for icon_id, base, kind, material in self.over16:
			if "~" + base in gen.V16.ART:
				base = "~" + base
			if icon_id in self.art16 or not (base in gen.V16.ART or base in gen.M1_H16 or base in gen.H16):
				continue
			gen.V16.ART[icon_id] = badge_frame16(gen, base, kind, material)
			gen.HINTED.append(icon_id)
		for icon_id, rows in self.art16.items():
			gen.V16.ART[icon_id] = rows
			if icon_id not in gen.HINTED:
				gen.HINTED.append(icon_id)
		gen.KEYLINED_16.update(self.keylined16)


_BOOST = [False]


def W(p, width):
	"""A glyph stroke width. Inside with_badge it stays at least one screen pixel at the pen's size (a glyph drawn for 48 would vanish at 16);
	called directly, as gen_sweep_identity.py does, it is the width asked for."""
	return max(width, 1.05 * p.u) if _BOOST[0] else width


# ---- drawing pieces: badges and glyphs ---------------------------------------------------------------------------------------------------------
def badge(p, cx=35, cy=35, r=7.5, m="violet"):
	"""A status disc in the lower right corner: lifted, in one of set E's materials."""
	p.shadow(cx - r, cx + r, cy + r, SHADOW["lift"])
	p.face(circ(cx, cy, r), G[m])


def glyph_colour(m):
	return GLYPH_D if m in ("gold", "goldl", "glass", "paper") else GLYPH


def g_check(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s L%s %s L%s %s" % (_n(cx - 3 * s), _n(cy + 0.2 * s), _n(cx - 0.8 * s), _n(cy + 2.6 * s), _n(cx + 3.4 * s), _n(cy - 2.6 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_plus(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s H%s M%s %s V%s" % (_n(cx - 3.2 * s), _n(cy), _n(cx + 3.2 * s), _n(cx), _n(cy - 3.2 * s), _n(cy + 3.2 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_minus(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s H%s" % (_n(cx - 3.2 * s), _n(cy), _n(cx + 3.2 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_cross(p, cx, cy, s=1.0, colour=None):
	d = 2.7 * s
	p.line("M%s %s L%s %s M%s %s L%s %s" % (_n(cx - d), _n(cy - d), _n(cx + d), _n(cy + d), _n(cx + d), _n(cy - d), _n(cx - d), _n(cy + d)), colour or GLYPH, W(p, 2.2 * s))


def g_down(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s V%s M%s %s L%s %s L%s %s" % (_n(cx), _n(cy - 3.4 * s), _n(cy + 3.2 * s), _n(cx - 2.8 * s), _n(cy + 0.4 * s), _n(cx), _n(cy + 3.4 * s), _n(cx + 2.8 * s), _n(cy + 0.4 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_up(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s V%s M%s %s L%s %s L%s %s" % (_n(cx), _n(cy + 3.4 * s), _n(cy - 3.2 * s), _n(cx - 2.8 * s), _n(cy - 0.4 * s), _n(cx), _n(cy - 3.4 * s), _n(cx + 2.8 * s), _n(cy - 0.4 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_right(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s H%s M%s %s L%s %s L%s %s" % (_n(cx - 3.4 * s), _n(cy), _n(cx + 3.2 * s), _n(cx + 0.4 * s), _n(cy - 2.8 * s), _n(cx + 3.4 * s), _n(cy), _n(cx + 0.4 * s), _n(cy + 2.8 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_left(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s H%s M%s %s L%s %s L%s %s" % (_n(cx + 3.4 * s), _n(cy), _n(cx - 3.2 * s), _n(cx - 0.4 * s), _n(cy - 2.8 * s), _n(cx - 3.4 * s), _n(cy), _n(cx - 0.4 * s), _n(cy + 2.8 * s)), colour or GLYPH, W(p, 2.2 * s))


def g_question(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH_D
	p.line("M%s %s a%s %s 0 1 1 %s %s c%s %s %s %s %s %s" % (_n(cx - 2.8 * s), _n(cy - 2.6 * s), _n(2.9 * s), _n(2.9 * s), _n(4.6 * s), _n(2.3 * s), _n(-1.1 * s), _n(0.8 * s),
		_n(-1.6 * s), _n(1.4 * s), _n(-1.6 * s), _n(2.8 * s)), colour, W(p, 2.3 * s))
	p.fill(circ(cx + 0.2 * s, cy + 4.9 * s, 1.35 * s), colour)


def g_bang(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s V%s" % (_n(cx), _n(cy - 3.6 * s), _n(cy + 1.2 * s)), colour, W(p, 2.4 * s))
	p.fill(circ(cx, cy + 3.9 * s, 1.3 * s), colour)


def g_info(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.fill(circ(cx, cy - 3.4 * s, 1.35 * s), colour)
	p.line("M%s %s V%s" % (_n(cx), _n(cy - 0.8 * s), _n(cy + 3.8 * s)), colour, W(p, 2.4 * s))


def g_net(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	for x, y in ((cx - 3.4 * s, cy + 2.8 * s), (cx + 3.4 * s, cy + 2.8 * s), (cx, cy - 3.2 * s)):
		p.fill(circ(x, y, 2.0 * s), colour)
	p.line("M%s %s L%s %s L%s %s Z" % (_n(cx - 3.4 * s), _n(cy + 2.8 * s), _n(cx), _n(cy - 3.2 * s), _n(cx + 3.4 * s), _n(cy + 2.8 * s)), colour, W(p, 1.1 * s))


def g_clock(p, cx, cy, s=1.0, colour=None):
	p.line("M%s %s V%s H%s" % (_n(cx), _n(cy - 4 * s), _n(cy), _n(cx + 3 * s)), colour or HORIZON, W(p, 1.9 * s))


def g_lock(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s v%s a%s %s 0 0 1 %s 0 v%s" % (_n(cx - 2.2 * s), _n(cy - 0.2 * s), _n(-1.6 * s), _n(2.2 * s), _n(2.2 * s), _n(4.4 * s), _n(1.6 * s)), colour, W(p, 1.7 * s))
	p.fill(RR(cx - 3.6 * s, cy - 0.4 * s, 7.2 * s, 5.4 * s, W(p, 1.1 * s)), colour)


def g_x_mark(p, cx, cy, s=1.0):
	g_cross(p, cx, cy, s)


def g_note(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.fill(circ(cx - 1.4 * s, cy + 3 * s, 2.0 * s), colour)
	p.line("M%s %s V%s L%s %s" % (_n(cx + 0.5 * s), _n(cy + 3 * s), _n(cy - 4.2 * s), _n(cx + 3.6 * s), _n(cy - 2.4 * s)), colour, W(p, 1.6 * s))


def g_play(p, cx, cy, s=1.0, colour=None):
	p.fill(poly([(cx - 2.2 * s, cy - 3.4 * s, 0.6), (cx + 3.4 * s, cy, 0.6), (cx - 2.2 * s, cy + 3.4 * s, 0.6)]), colour or GLYPH)


def g_pause(p, cx, cy, s=1.0, colour=None):
	for dx in (-1.9, 1.9):
		p.fill(RR(cx + dx * s - 1.1 * s, cy - 3.2 * s, 2.2 * s, 6.4 * s, 0.7), colour or GLYPH)


def g_page(p, cx, cy, s=1.0):
	p.face(poly([(cx - 3 * s, cy - 3.8 * s, 0.8), (cx + 3 * s, cy - 3.8 * s, 0.8), (cx + 3 * s, cy + 3.8 * s, 0.8), (cx - 3 * s, cy + 3.8 * s, 0.8)]), G["paper"], band=False)


def g_lens(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s a%s %s 0 1 0 %s 0 a%s %s 0 1 0 %s 0 Z" % (_n(cx - 1.2 * s - 2.6 * s), _n(cy - 1.2 * s), _n(2.6 * s), _n(2.6 * s), _n(5.2 * s), _n(2.6 * s), _n(2.6 * s), _n(-5.2 * s)),
		colour, W(p, 1.7 * s))
	p.line("M%s %s L%s %s" % (_n(cx + 1.0 * s), _n(cy + 1.0 * s), _n(cx + 4 * s), _n(cy + 4 * s)), colour, W(p, 2.2 * s))


def g_caret(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s V%s M%s %s H%s M%s %s H%s" % (_n(cx), _n(cy - 3.4 * s), _n(cy + 3.4 * s), _n(cx - 2.2 * s), _n(cy - 3.4 * s), _n(cx + 2.2 * s), _n(cx - 2.2 * s), _n(cy + 3.4 * s), _n(cx + 2.2 * s)),
		colour, W(p, 1.8 * s))


def g_globe(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s a%s %s 0 1 0 %s 0 a%s %s 0 1 0 %s 0 Z" % (_n(cx - 3.8 * s), _n(cy), _n(3.8 * s), _n(3.8 * s), _n(7.6 * s), _n(3.8 * s), _n(3.8 * s), _n(-7.6 * s)), colour, W(p, 1.3 * s))
	p.line("M%s %s H%s M%s %s V%s" % (_n(cx - 3.8 * s), _n(cy), _n(cx + 3.8 * s), _n(cx), _n(cy - 3.8 * s), _n(cy + 3.8 * s)), colour, W(p, 1.1 * s))


def g_blocks(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
		p.fill(RR(cx + dx * 2.2 * s - 1.7 * s, cy + dy * 2.2 * s - 1.7 * s, 3.4 * s, 3.4 * s, 0.6 * s), colour)


def g_palette(p, cx, cy, s=1.0, colour=None):
	for dx, dy, tone in ((-2.4, -1.6, ORANGE[200]), (2.4, -1.6, RED[200]), (0, 2.6, PURPLE[300])):
		p.fill(circ(cx + dx * s, cy + dy * s, 2.1 * s), tone)


def g_text(p, cx, cy, s=1.0, colour=None):
	colour = colour or LINE
	for dy in (-2.6, 0.4, 3.4):
		p.fill(RR(cx - 3.8 * s, cy + dy * s - 0.9 * s, 7.6 * s if dy < 3 else 4.8 * s, 1.8 * s, 0.9 * s), colour)


def g_phone(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s C%s %s %s %s %s %s" % (_n(cx - 3.2 * s), _n(cy - 2.4 * s), _n(cx - 3.2 * s), _n(cy + 3 * s), _n(cx + 0.6 * s), _n(cy + 3.4 * s), _n(cx + 3.2 * s), _n(cy + 3.2 * s)), colour, W(p, 2.4 * s))
	p.fill(circ(cx - 3.2 * s, cy - 2.6 * s, 1.5 * s), colour)
	p.fill(circ(cx + 3.2 * s, cy + 3.2 * s, 1.5 * s), colour)


def g_gearmark(p, cx, cy, s=1.0, colour=None):
	gear(p, cx, cy, 5.2 * s, 3.9 * s, 1.7 * s, "paper")


def g_record(p, cx, cy, s=1.0, colour=None):
	p.fill(circ(cx, cy, 3.1 * s), colour or GLYPH)


def g_cycle(p, cx, cy, s=1.0, colour=None):
	colour = colour or GLYPH
	p.line("M%s %s A%s %s 0 1 0 %s %s" % (_n(cx + 3.4 * s), _n(cy - 1.2 * s), _n(3.6 * s), _n(3.6 * s), _n(cx + 1.2 * s), _n(cy + 3.4 * s)), colour, W(p, 1.8 * s))
	p.fill(poly([(cx + 1.2 * s, cy - 4.8 * s, 0.4), (cx + 5.4 * s, cy - 1.2 * s, 0.4), (cx + 1.0 * s, cy + 0.4 * s, 0.4)], 0.4), colour)


GLYPHS = {"check": g_check, "plus": g_plus, "minus": g_minus, "cross": g_cross, "down": g_down, "up": g_up, "right": g_right, "left": g_left, "question": g_question,
	"bang": g_bang, "info": g_info, "net": g_net, "clock": g_clock, "lock": g_lock, "note": g_note, "play": g_play, "pause": g_pause, "lens": g_lens, "caret": g_caret, "globe": g_globe, "blocks": g_blocks, "palette": g_palette, "text": g_text,
	"phone": g_phone, "gear": g_gearmark, "record": g_record, "cycle": g_cycle}
BADGE_MAT = {"check": "gold", "plus": "gold", "minus": "rose", "cross": "rose", "down": "gold", "up": "gold", "right": "gold", "left": "gold", "question": "gold",
	"bang": "rose", "info": "violet", "net": "violet", "clock": "paper", "lock": "violet", "note": "violet", "play": "gold", "pause": "gold", "lens": "gold", "caret": "gold", "globe": "violet", "blocks": "gold", "palette": "paper", "text": "paper",
	"phone": "violet", "gear": "gold", "record": "rose", "cycle": "gold"}


def with_badge(p, kind, cx=35, cy=35, r=7.5, m=None, s=1.0):
	"""A lower-right badge: the disc in its usual material (gold to do or ask, rose for no, violet for information and network, paper for a
	clock) and the glyph. At 16 px the disc is made larger so the glyph keeps a pixel to stand on."""
	m = m or BADGE_MAT[kind]
	if p.size == 16:
		r = max(r, 8.4)
		cx, cy = min(cx, 48 - r - 2), min(cy, 48 - r - 2)
	badge(p, cx, cy, r, m)
	k = r / 7.5 * s
	colour = glyph_colour(m)
	_BOOST[0] = True
	try:
		if kind == "clock":
			g_clock(p, cx, cy, k)
		elif kind == "question":
			g_question(p, cx, cy - 0.6 * k, k * 0.9, GLYPH_D if m in ("gold", "goldl") else GLYPH)
		elif kind == "bang":
			g_bang(p, cx, cy, k)
		else:
			GLYPHS[kind](p, cx, cy, k, colour)
	finally:
		_BOOST[0] = False


def badge_over(kind, cx=35, cy=35, r=7.5, m=None, s=1.0):
	"""An overlay function for Pack.composed: the badge alone."""
	def over(p):
		with_badge(p, kind, cx, cy, r, m, s)
	over.kind, over.mat = kind, m or BADGE_MAT[kind]
	return over


def sun_window(p, cx, cy, r, sun):
	"""The Dusk sun: a sky disc with a flat gold half-sun on a pale horizon line (screens and the system itself only)."""
	d = circ(cx, cy, r)
	p.sky(d)
	p.raw('<g clip-path="url(#%s)">' % p.clip(d))
	hy = cy + r * 0.28
	p.fill("M%s %s a%s %s 0 0 1 %s 0 Z" % (_n(cx - sun), _n(hy), _n(sun), _n(sun), _n(2 * sun)), ORANGE[200])
	p.fill(RR(cx - r, hy, 2 * r, r, 0.01), TILE)
	p.fill(RR(cx - r, hy - 0.4, 2 * r, 1.3, 0.6), PALE)
	p.raw("</g>")


def composed(base, over, pre_tag="f"):
	"""A 'built' icon function: the existing master `base` as set E builds it, then `over(pen)` drawn on top (a badge, a mark)."""
	def built(size, pre):
		defs, body = build(base, size, pre + pre_tag)
		pen = Pen(pre, size)
		over(pen)
		return defs + "".join(pen.defs.values()), body + "".join(pen.out)
	return built


def over_folder(draw_over):
	return composed("folder", draw_over)


# ---- a pixel toolkit for hand-placed 16 px frames ----------------------------------------------------------------------------------------------
# hint16_v2.py's alphabet: lowercase is a material's base (g gold, f light gold, p paper, q paper back, m device front, n device body, d dusk,
# r rose, v violet, a glass) and its uppercase the baked 16 px edge; K and k the plate; digits and symbols the flat details (1 indigo 400,
# 2 orange 200, 3 orange 600, 4 paper 900, 5 sky 1, 6 sky 4, 7 sky 7, 8 dark, 9 void 400, 0 indigo 200, + red 200, * purple 200, ^ orange 400,
# % indigo 300, - void 300, = void 500, # indigo 600).
def empty():
	return [["."] * 16 for _ in range(16)]


def plate16():
	grid = empty()
	for y in range(1, 15):
		for x in range(1, 15):
			if (x in (1, 14)) and (y in (1, 14)):
				continue
			grid[y][x] = "K" if (y == 1 or x == 1) else "k"
	return grid


def shape(fn, ch):
	"""A layer of one character where fn(x, y) is true."""
	return [[ch if fn(x, y) else "." for x in range(16)] for y in range(16)]


def rect16(x0, y0, x1, y1, ch, round_corners=False):
	def inside(x, y):
		if not (x0 <= x <= x1 and y0 <= y <= y1):
			return False
		if round_corners and x in (x0, x1) and y in (y0, y1):
			return False
		return True
	return shape(inside, ch)


def disc16(cx, cy, r, ch):
	return shape(lambda x, y: (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r, ch)


def poly16(points, ch):
	"""A filled polygon (corner points in pixel units), by even-odd on pixel centres."""
	def inside(x, y):
		px, py, hit = x + 0.5, y + 0.5, False
		for i in range(len(points)):
			ax, ay = points[i]
			bx, by = points[(i + 1) % len(points)]
			if (ay > py) != (by > py) and px < (bx - ax) * (py - ay) / (by - ay) + ax:
				hit = not hit
		return hit
	return shape(inside, ch)


def blk(left, top, rows, ch=None):
	"""A hand-drawn block as a layer; `ch` replaces every non-dot cell when given."""
	grid = empty()
	for j, row in enumerate(rows):
		for i, c in enumerate(row):
			if c != "." and 0 <= left + i < 16 and 0 <= top + j < 16:
				grid[top + j][left + i] = ch or c
	return grid


def compose(layers, base=None):
	"""Frames from layers, painted in order. A layer is a grid, or (grid, edged): with edged=True the cells of a material letter that touch
	the outside of their own layer take the uppercase edge tone, as gen_e.py's px_layers does; an unedged layer is flat detail."""
	out = [list(row) for row in (base or empty())]
	for layer in layers:
		grid, edged = layer if isinstance(layer, tuple) else (layer, True)
		cells = {(x, y): c for y, row in enumerate(grid) for x, c in enumerate(row) if c != "."}
		for (x, y), c in cells.items():
			outside = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
			out[y][x] = c.upper() if (edged and outside and c.isalpha() and c not in "kK") else c
	return ["".join(row) for row in out]


def flat(grid):
	return (grid, False)


# ---- 16 px badges: the base's hand-placed frame with a seven pixel disc and a small glyph set over its lower right -------------------------------------
DISC7 = ("..###..", ".#####.", "#######", "#######", "#######", ".#####.", "..###..")
GLYPH16 = {
	"check": [(2, 3), (3, 4), (4, 3), (5, 2)], "plus": [(3, 2), (2, 3), (3, 3), (4, 3), (3, 4)], "minus": [(2, 3), (3, 3), (4, 3)],
	"cross": [(2, 2), (4, 2), (3, 3), (2, 4), (4, 4)], "right": [(1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (4, 2), (4, 4)],
	"left": [(1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (2, 2), (2, 4)], "up": [(3, 1), (2, 2), (4, 2), (3, 2), (3, 3), (3, 4), (3, 5)],
	"down": [(3, 1), (3, 2), (3, 3), (3, 4), (2, 4), (4, 4), (3, 5)], "bang": [(3, 1), (3, 2), (3, 3), (3, 5)],
	"lens": [(2, 1), (3, 1), (4, 1), (2, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 4)], "caret": [(2, 1), (3, 1), (4, 1), (3, 2), (3, 3), (3, 4), (2, 5), (3, 5), (4, 5)],
	"clock": [(3, 1), (3, 2), (3, 3), (4, 3)], "gear": [(3, 1), (1, 3), (5, 3), (3, 5), (2, 2), (3, 2), (4, 2), (2, 3), (4, 3), (2, 4), (3, 4), (4, 4)],
	"globe": [(2, 1), (3, 1), (4, 1), (1, 2), (5, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (1, 4), (5, 4), (2, 5), (3, 5), (4, 5), (3, 2), (3, 4)],
	"phone": [(2, 2), (2, 3), (3, 4), (4, 4), (5, 4)], "net": [(3, 1), (2, 2), (4, 2), (1, 4), (2, 4), (3, 4), (4, 4), (5, 4)],
	"blocks": [(2, 2), (4, 2), (2, 4), (4, 4)], "text": [(2, 2), (3, 2), (4, 2), (2, 4), (3, 4)], "question": [(2, 1), (3, 1), (4, 2), (3, 3), (3, 5)],
	"lock": [(3, 1), (2, 2), (4, 2), (2, 3), (3, 3), (4, 3), (2, 4), (3, 4), (4, 4)], "note": [(3, 1), (4, 1), (3, 2), (3, 3), (2, 4), (3, 4)],
	"play": [(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (3, 4), (4, 3)], "pause": [(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5)],
	"palette": [(2, 2), (4, 2), (3, 4)], "record": [(2, 2), (3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (2, 4), (3, 4), (4, 4)],
	"cycle": [(2, 1), (3, 1), (4, 1), (5, 1), (1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 5), (5, 4), (5, 3)],
}
PALETTE16 = {(2, 2): "ORANGE200", (4, 2): "RED200", (3, 4): "PURPLE300"}


def _frame_pixels(svg):
	"""{(x, y): colour} from a hinted frame's rects."""
	import re
	pixels = {}
	for match in re.finditer(r'<rect x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)" fill="(#[0-9a-fA-F]{6})"', svg):
		x, y, w, h = (int(match.group(i)) for i in range(1, 5))
		for dx in range(w):
			for dy in range(h):
				pixels[(x + dx, y + dy)] = match.group(5).lower()
	return pixels


def badge_frame16(gen, base, kind, material, left=8, top=8):
	"""16 rows for `base` with a seven pixel badge: the disc in the material's base and its baked edge, the glyph in dark gold on gold, light on
	rose and violet, and dark indigo on paper. Colours the alphabet has no letter for get a character of their own."""
	pixels = _frame_pixels(gen.hinted(base))
	mat = gen.MATS[material]
	disc = {(x, y) for y, row in enumerate(DISC7) for x, c in enumerate(row) if c == "#"}
	for x, y in disc:
		edge = any((x + dx, y + dy) not in disc for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
		pixels[(left + x, top + y)] = (mat.px_edge() if edge else mat.base).lower()
	ink = gen.GLYPH_D if material in ("gold", "goldl") else gen.INDIGO[400] if material == "paper" else gen.GLYPH
	for x, y in GLYPH16[kind]:
		tone = ink
		if kind == "palette":
			tone = {"ORANGE200": gen.ORANGE[200], "RED200": gen.RED[200], "PURPLE300": gen.PURPLE[300]}[PALETTE16[(x, y)]]
		pixels[(left + x, top + y)] = tone.lower()
	chars = {value.lower(): key for key, value in gen.V16.COLOURS.items() if key not in "kK"}
	rows = []
	for y in range(16):
		row = ""
		for x in range(16):
			colour = pixels.get((x, y))
			if colour is None:
				row += "."
				continue
			if colour not in chars:
				chars[colour] = chr(0x3400 + len(chars))
				gen.V16.COLOURS[chars[colour]] = colour
			row += chars[colour]
		rows.append(row)
	return rows
