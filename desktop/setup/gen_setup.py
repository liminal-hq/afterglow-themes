#!/usr/bin/env python3
# Draw the Afterglow Setup art for ReactOS as vector masters: the Setup watermark, the Setup header mark and the live first-page logo.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
#   python3 gen_setup.py OUT_DIR [FONT_DIR]
#
# Writes OUT_DIR/setup-watermark.svg (164 x 400), setup-header.svg (49 x 49) and live-logo.svg (320 x 159). Each master is drawn in the
# bitmap's own pixels inside one scale(4) group and sized four times larger, so render.py draws it at 4x and box-filters it down, as the
# logon banner is. The wordmark is DejaVu Sans ExtraLight, the face of the logon banner's wordmark, and the small type is DejaVu Sans, both
# outlined with desktop/dialogs/outline.py, so no font is needed to render. All colours are the Afterglow palette (desktop/style/agdraw.py,
# the Dusk scheme); every text element sits in a group with the id "text" so the tests can render the art without it. Deterministic: no
# randomness, no clock and no environment input other than the two font files.
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
DESKTOP = os.path.dirname(HERE)
SCALE = 4


def load(name, path):
	spec = importlib.util.spec_from_file_location(name, path)
	module = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(module)
	return module


OUTLINE = load("outline", os.path.join(DESKTOP, "dialogs", "outline.py"))

# The palette tokens the briefs allow. No other colour appears in a master.
P = {
	"desktop": "#090e2a",
	"tile": "#0a1230",
	"night": "#050507",
	"horizon": "#4a4580",
	"gold": "#ffaa40",
	"gold_light": "#ffd08e",
	"gold_pale": "#ffe7c4",
	"white": "#ffffff",
	"text2": "#b4bfce",
}
DUSK = ("#1f2554", "#2a3164", "#35366a", "#42396c", "#523d6c", "#643f68", "#7a4562")
# Dusk arcs of the header mark, and the header gradient's middle step
ARC_OUTER, ARC_INNER, HEADER_MID, SKY_MID_HIGH = DUSK[2], DUSK[4], DUSK[1], DUSK[3]

HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<!--
%s

(c) Copyright 2026 Liminal HQ, Scott Morris
SPDX-License-Identifier: Apache-2.0 OR MIT

%s
-->
"""
NOTE = """Master at 4x (%d x %d) of a %d x %d bitmap: the artwork is drawn in bitmap pixels inside one scale(4) group.
%s
Original Liminal HQ art, drawn from the brief; no ReactOS bitmap, logo or wordmark was copied or traced. "ReactOS" appears only as
descriptive text. The wordmark is outlined from DejaVu Sans ExtraLight and the small type from DejaVu Sans (Bitstream Vera / DejaVu
font licence, which allows embedding outlines), so no font is needed to render it. Colours are the Afterglow palette (Dusk scheme)."""


def document(title, detail, width, height, defs, body):
	note = NOTE % (width * SCALE, height * SCALE, width, height, detail)
	return (HEAD % (title, note) + '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n<title>%s</title>\n'
		'<defs>\n%s\n</defs>\n<g transform="scale(%d)">\n%s\n</g>\n</svg>\n' % (width * SCALE, height * SCALE, width * SCALE, height * SCALE, title, defs, SCALE, body))


def linear(name, x1, y1, x2, y2, stops):
	"""A userSpaceOnUse gradient; stops are (offset, colour) or (offset, colour, opacity)."""
	parts = []
	for stop in stops:
		opacity = ' stop-opacity="%s"' % stop[2] if len(stop) == 3 else ""
		parts.append('<stop offset="%s" stop-color="%s"%s/>' % (stop[0], stop[1], opacity))
	return '<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s" gradientUnits="userSpaceOnUse">%s</linearGradient>' % (name, x1, y1, x2, y2, "".join(parts))


def halo(name, cx, cy, radius):
	return ('<radialGradient id="%s" cx="%s" cy="%s" r="%s" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="%s" stop-opacity="0.45"/>'
		'<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>') % (name, cx, cy, radius, P["gold_light"], P["gold_light"])


def fill_path(data, colour):
	return '<path d="%s" fill="%s"/>' % (data, colour)


def fonts(font_dir):
	return (OUTLINE.Font(os.path.join(font_dir, "DejaVuSans-ExtraLight.ttf")), OUTLINE.Font(os.path.join(font_dir, "DejaVuSans.ttf")))


def find_font_dir(argument):
	candidates = [argument] if argument else ["/usr/share/fonts/TTF", "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/usr/share/fonts/dejavu-sans-fonts"]
	for folder in candidates:
		if os.path.exists(os.path.join(folder, "DejaVuSans.ttf")) and os.path.exists(os.path.join(folder, "DejaVuSans-ExtraLight.ttf")):
			return folder
	sys.exit("gen_setup.py: DejaVuSans.ttf and DejaVuSans-ExtraLight.ttf not found; pass their folder as FONT_DIR")


def lockup(light, regular, wordmark_at, wordmark_size, tag_at, tag_size, tag_tracking):
	"""The wordmark and the 'FOR REACTOS' tag in a text group. Returns the markup and the wordmark's and tag's right edges."""
	wordmark, wordmark_width = OUTLINE.text_path(light, "Afterglow", wordmark_size, wordmark_at[0], wordmark_at[1])
	tag, tag_width = OUTLINE.text_path(regular, "FOR REACTOS™", tag_size, tag_at[0], tag_at[1], tag_tracking * tag_size)
	markup = fill_path(wordmark, P["white"]) + fill_path(tag, P["gold_light"])
	return markup, wordmark_at[0] + wordmark_width, tag_at[0] + tag_width


# ---- the Setup watermark (164 x 400) ----------------------------------------------------------------------------------------------------
HORIZON_ROW = 244
SUN_X, SUN_R = 112, 30


def watermark(font_dir):
	"""Brief A. Everything that matters is above row 300 because the 96 DPI page crops the watermark at row 314."""
	light, regular = fonts(font_dir)
	markup, wordmark_end, tag_end = lockup(light, regular, (14, 54), 26, (15, 70), 7, 0.18)
	small, small_width = OUTLINE.text_path(regular, "Unofficial remaster", 8, 15, 84)
	if max(wordmark_end, tag_end, 15 + small_width) > 152:
		sys.exit("gen_setup.py: the watermark text no longer fits inside column 152")
	# The first rows of the sky are flat so pixel (0,0) is exactly the desktop colour after the 4 x 4 average.
	defs = "\n".join([
		linear("sky", 0, 0, 0, HORIZON_ROW, [(0, P["desktop"]), (0.02, P["desktop"]), (0.45, DUSK[0]), (0.75, SKY_MID_HIGH), (1, DUSK[6])]),
		halo("halo", SUN_X, HORIZON_ROW, 72),
		linear("ink", 0, 0, 164, 0, [(0, P["gold"], 0), (0.7, P["gold"]), (1, P["gold"], 0)]),
		linear("land", 0, HORIZON_ROW, 0, 400, [(0, P["night"]), (1, P["tile"])]),
		'<clipPath id="above"><rect x="0" y="0" width="164" height="%d"/></clipPath>' % HORIZON_ROW,
	])
	dashes = "".join('<rect x="%s" y="%s" width="%d" height="2.5" rx="1.25" fill="%s" fill-opacity="%s"/>' % (SUN_X - width / 2, y, width, P["gold"], opacity)
		for y, width, opacity in ((250, 46, 0.6), (262, 36, 0.48), (274, 26, 0.36), (286, 16, 0.24)))
	body = "\n".join([
		'<rect x="0" y="0" width="164" height="%d" fill="url(#sky)"/>' % HORIZON_ROW,
		'<g clip-path="url(#above)"><circle cx="%d" cy="%d" r="72" fill="url(#halo)"/><circle cx="%d" cy="%d" r="%d" fill="%s"/>'
		'<ellipse cx="104" cy="232" rx="11" ry="7" fill="%s" fill-opacity="0.8"/></g>' % (SUN_X, HORIZON_ROW, SUN_X, HORIZON_ROW, SUN_R, P["gold"], P["gold_pale"]),
		'<rect x="0" y="%d" width="164" height="%d" fill="url(#land)"/>' % (HORIZON_ROW, 400 - HORIZON_ROW),
		'<rect x="0" y="%d" width="164" height="2" fill="url(#ink)"/>' % (HORIZON_ROW - 1),
		dashes,
		'<g id="text">%s%s</g>' % (markup, fill_path(small, P["text2"])),
	])
	detail = "Setup watermark: syssetup.dll and reactos.exe bitmap 100 (IDB_WATERMARK), 164 x 400. The sun, halo and horizon are in rows 170 to 300 and all\ntext in rows 30 to 90, because the page crops the watermark at row 314 at 96 DPI."
	return document("Afterglow Setup watermark: the wordmark over a dusk sky with a half-set sun", detail, 164, 400, defs, body)


# ---- the Setup header mark (49 x 49) -----------------------------------------------------------------------------------------------------
def header():
	"""Brief B. A rounded tile on white with the boot logo's motif: two dusk arcs, a half sun on a gold horizon, night below."""
	defs = "\n".join([
		linear("sky", 0, 2.5, 0, 46.5, [(0, P["desktop"]), (0.5, HEADER_MID), (1, DUSK[5])]),
		'<clipPath id="tile"><rect x="2.5" y="2.5" width="44" height="44" rx="8"/></clipPath>',
		'<clipPath id="above"><rect x="0" y="0" width="49" height="32"/></clipPath>',
	])
	body = "\n".join([
		'<rect x="0" y="0" width="49" height="49" fill="%s"/>' % P["white"],
		'<g clip-path="url(#tile)">',
		'<rect x="2.5" y="2.5" width="44" height="44" fill="url(#sky)"/>',
		'<g clip-path="url(#above)"><circle cx="24.5" cy="31" r="17" fill="none" stroke="%s" stroke-width="2"/>'
		'<circle cx="24.5" cy="31" r="13" fill="none" stroke="%s" stroke-width="2"/>'
		'<circle cx="24.5" cy="31" r="9" fill="%s"/></g>' % (ARC_OUTER, ARC_INNER, P["gold"]),
		'<rect x="2.5" y="32" width="44" height="14.5" fill="%s"/>' % P["night"],
		'<rect x="2.5" y="31" width="44" height="1" fill="%s"/>' % P["gold_light"],
		"</g>",
	])
	detail = "Setup header mark: syssetup.dll and reactos.exe bitmap 101 (IDB_HEADER), 49 x 49. The ground is white to the edges so it melts into the\nwizard's header band, and there is a 2 px white margin on every side."
	return document("Afterglow Setup header mark: a half sun over dusk arcs in a rounded tile", detail, 49, 49, defs, body)


# ---- the live first-page logo (320 x 159) -----------------------------------------------------------------------------------------------
PLATE = (8, 4, 304, 144, 10)  # x, y, width, height, radius
LIVE_HORIZON = 112
UNOFFICIAL = "unofficial remaster · not endorsed by the ReactOS project"


def live_logo(font_dir):
	"""Brief C. A rounded dusk plate with a soft shadow and nothing else outside it, so its alpha is the plate's shape."""
	light, regular = fonts(font_dir)
	markup, wordmark_end, tag_end = lockup(light, regular, (24, 70), 44, (26, 92), 10, 0.2)
	line, line_width = OUTLINE.text_path(regular, UNOFFICIAL, 8.5, 0, 134)
	if line_width > PLATE[2] - 16:
		sys.exit("gen_setup.py: the unofficial line no longer fits the plate")
	line, _ = OUTLINE.text_path(regular, UNOFFICIAL, 8.5, 160 - line_width / 2, 134)
	if wordmark_end > 236:  # the sun is below the wordmark here: at x 236 its top is row 84, under the descender of the g
		sys.exit("gen_setup.py: the wordmark runs into the sun")
	x, y, width, height, radius = PLATE
	stops = [(round(index / 6, 4), colour) for index, colour in enumerate(DUSK)]
	defs = "\n".join([
		linear("sky", x, 0, x + width, 0, stops),
		halo("halo", 252, LIVE_HORIZON, 78),
		linear("ink", x, 0, x + width, 0, [(0, P["gold"], 0), (0.7, P["gold"]), (1, P["gold"], 0)]),
		'<clipPath id="plate"><rect x="%d" y="%d" width="%d" height="%d" rx="%d"/></clipPath>' % PLATE,
		'<filter id="shadow" x="-5%%" y="-10%%" width="110%%" height="125%%"><feGaussianBlur stdDeviation="1.5"/></filter>',
	])
	body = "\n".join([
		'<rect x="%d" y="%d" width="%d" height="%d" rx="%d" transform="translate(0 3)" fill="#000000" fill-opacity="0.22" filter="url(#shadow)"/>' % PLATE,
		'<g clip-path="url(#plate)">',
		'<rect x="%d" y="%d" width="%d" height="%d" fill="url(#sky)"/>' % (x, y, width, LIVE_HORIZON - y),
		'<circle cx="252" cy="%d" r="78" fill="url(#halo)"/><circle cx="252" cy="%d" r="34" fill="%s"/>'
		'<ellipse cx="242" cy="99" rx="12" ry="7.5" fill="%s" fill-opacity="0.8"/>' % (LIVE_HORIZON, LIVE_HORIZON, P["gold"], P["gold_pale"]),
		'<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x, LIVE_HORIZON, width, y + height - LIVE_HORIZON, P["night"]),
		'<rect x="%d" y="%d" width="%d" height="2" fill="url(#ink)"/>' % (x, LIVE_HORIZON - 1, width),
		"</g>",
		'<g id="text">%s%s</g>' % (markup, fill_path(line, P["text2"])),
	])
	detail = "Live first-page logo: userinit.exe bitmaps 100 (IDB_ROSLOGO) and 101 (IDB_ROSMASK), 320 x 159. render.py writes the colour and the alpha of this\nmaster as the two bitmaps. Outside the rounded plate the art is transparent except a soft shadow; all text sits on the opaque plate."
	return document("Afterglow live first-page logo: the lockup on a dusk plate with the sun", detail, 320, 159, defs, body)


def main():
	if len(sys.argv) not in (2, 3):
		sys.exit("usage: gen_setup.py OUT_DIR [FONT_DIR]")
	out_dir = sys.argv[1]
	font_dir = find_font_dir(sys.argv[2] if len(sys.argv) == 3 else None)
	os.makedirs(out_dir, exist_ok=True)
	for name, text in (("setup-watermark.svg", watermark(font_dir)), ("setup-header.svg", header()), ("live-logo.svg", live_logo(font_dir))):
		with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
			f.write(text)


if __name__ == "__main__":
	main()
