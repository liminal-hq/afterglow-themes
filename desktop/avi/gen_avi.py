#!/usr/bin/env python3
# Draw the file copy and file delete animations of Explorer's progress dialog, and write them as the AVI files shell32.dll holds.
# Usage: gen_avi.py OUT_DIR   (needs rsvg-convert and Pillow)
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# shell32.dll holds the animations as AVI resources and plays them in the file operation dialog through the animation control (shlfileop.cpp):
# the copy animation as 160, 161, 167 and 168 (one file for all four) and the delete animation as 164 and 169. The stock files are 272 x 60,
# 8-bit with a 256-colour table, Microsoft RLE8 (BI_RLE8, handler "mrle"), 10 frames a second, 24 frames (copy) and 38 frames (delete), with no
# sound. These keep all of that. The first palette entry is the classic cream the dialog sits on, which is also the picture's background, so the
# animation control's transparent mode (it takes the background from the first pixel) and a plain draw look the same.
#
# Each frame is drawn as SVG in the frame's own pixels (272 x 60, at 4x) from the icon set's colours, rendered by rsvg-convert, box-filtered down
# and quantised to one 256-colour table shared by all frames (cream first; no dither). Copy: papers rise out of the folder on the left, arc across
# and drop into the folder on the right, four of them a quarter of the loop apart, so the loop is seamless. Delete: the same papers drop into a
# rose bin on the right. The frames are all key frames (no delta frames), so a player may seek anywhere. Deterministic: no randomness, no clock.
import io
import math
import os
import struct
import subprocess
import sys

from PIL import Image

WIDTH, HEIGHT, SCALE = 272, 60, 4
CREAM = (212, 208, 200)
FPS_SCALE, FPS_RATE = 10, 100  # dwScale and dwRate as the stock files have them: 10 frames a second
ORANGE = {100: "#ffd096", 200: "#ffaa40", 300: "#d28c36", 400: "#a56f2b", 500: "#7d5422"}
INDIGO = {200: "#e4e2ec", 300: "#b8b6c8", 500: "#5f5d78", 700: "#2a2840"}
RED = {100: "#f995a6", 200: "#f43f5e", 300: "#c9354e", 500: "#782131"}
PAPER = "#fbfaf6"
PAPERS = 4
FLIGHT = {"copy": (24, 224), "delete": (38, 224)}  # frames in the loop and where a paper lands


def folder_back(x, y, w=44, h=36):
	"""The back of a folder: a dark gold sheet with its tab."""
	return ('<path d="M%s %s h14 l3 4 h%s a3 3 0 0 1 3 3 v%s a3 3 0 0 1 -3 3 h-%s a3 3 0 0 1 -3 -3 z" fill="%s" stroke="%s" stroke-width="0.8"/>' % (
		x + 3, y, w - 17 - 6 + 3 - 3, h - 4 - 3 + 1, w - 6, ORANGE[400], ORANGE[500])).replace("v%s" % (h - 4 - 3 + 1), "v%s" % (h - 3))


def folder_front(x, y, w=44, h=36):
	"""The front flap of a folder: the lighter gold, lower than the back so papers show over the back and under the flap."""
	return ('<rect x="%s" y="%s" width="%s" height="%s" rx="3" fill="%s" stroke="%s" stroke-width="0.8"/><rect x="%s" y="%s" width="%s" height="1.4" rx="0.7" fill="%s" fill-opacity="0.8"/>' % (
		x, y + 12, w, h - 12, ORANGE[200], ORANGE[500], x + 3, y + 13.2, w - 6, ORANGE[100]))


def paper(cx, cy, angle, kind):
	"""A page with a folded corner and three lines, centred at (cx, cy) and turned by `angle` degrees."""
	lines = "".join('<rect x="-4" y="%s" width="%s" height="1.3" rx="0.65" fill="%s"/>' % (y, w, INDIGO[300]) for y, w in ((-3.5, 8), (-0.5, 8), (2.5, 5)))
	mark = '<circle cx="3" cy="5.5" r="2" fill="%s"/>' % (ORANGE[200] if kind % 2 else INDIGO[500])
	return ('<g transform="translate(%s %s) rotate(%s) scale(1.4)"><path d="M-6.5 -8.5 h9 l4 4 v13 a1.5 1.5 0 0 1 -1.5 1.5 h-11.5 a1.5 1.5 0 0 1 -1.5 -1.5 v-15.5 a1.5 1.5 0 0 1 1.5 -1.5 z" fill="%s" stroke="%s" stroke-width="0.8"/>'
		'<path d="M2.5 -8.5 v4 h4 z" fill="%s" stroke="%s" stroke-width="0.6"/>%s%s</g>') % (round(cx, 2), round(cy, 2), round(angle, 2), PAPER, INDIGO[500], INDIGO[200], INDIGO[500], lines, mark)


def bin_back(x, y):
	return ('<path d="M%s %s h26 l-3 32 a2.5 2.5 0 0 1 -2.5 2.2 h-15 a2.5 2.5 0 0 1 -2.5 -2.2 z" fill="%s" stroke="%s" stroke-width="0.8"/>' % (x, y, RED[300], RED[500]))


def bin_front(x, y):
	ribs = "".join('<rect x="%s" y="%s" width="1.6" height="22" rx="0.8" fill="%s" fill-opacity="0.8"/>' % (x + 6 + 5 * i, y + 8, RED[100]) for i in range(4))
	panel = '<path d="M%s %s h24 l-2.4 26 a2.5 2.5 0 0 1 -2.5 2.2 h-14 a2.5 2.5 0 0 1 -2.5 -2.2 z" fill="%s" stroke="%s" stroke-width="0.8"/>' % (x + 1, y + 10, RED[300], RED[500])
	return panel + ('<rect x="%s" y="%s" width="30" height="5" rx="2" fill="%s" stroke="%s" stroke-width="0.8"/><rect x="%s" y="%s" width="10" height="3" rx="1.5" fill="%s" stroke="%s" stroke-width="0.8"/>%s' % (
		x - 2, y - 3, RED[200], RED[500], x + 8, y - 6, RED[200], RED[500], ribs))


def frame_svg(kind, index):
	frames, land = FLIGHT[kind]
	left_x, right_x = 6, 222
	end_y = 40 if kind == "copy" else 24
	flying = []
	for n in range(PAPERS):
		t = ((index / frames) + n / PAPERS) % 1.0
		x = 22 + t * (land - 22)
		y = 42 + (end_y - 42) * t ** 2 - math.sin(math.pi * t) * 30
		angle = (t - 0.5) * 36
		flying.append(paper(x, y, angle, n))
	if kind == "copy":
		# the papers rise from behind the left folder's flap and drop behind the right one's, so each loop is seamless
		body = [folder_back(left_x, 14), folder_back(right_x, 14), "".join(flying), folder_front(left_x, 14), folder_front(right_x, 14)]
	else:
		body = [folder_back(left_x, 14), bin_back(232, 12), "".join(flying), folder_front(left_x, 14), bin_front(233, 12)]
	return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="%d" height="%d" fill="rgb(%d,%d,%d)"/>%s</svg>' % (
		WIDTH * SCALE, HEIGHT * SCALE, WIDTH, HEIGHT, WIDTH, HEIGHT, *CREAM, "".join(body)))


def rasterise(svg):
	png = subprocess.run(["rsvg-convert", "--format", "png", "--width", str(WIDTH * SCALE), "--height", str(HEIGHT * SCALE), "-"], input=svg.encode(), check=True, stdout=subprocess.PIPE).stdout
	return Image.open(io.BytesIO(png)).convert("RGB").resize((WIDTH, HEIGHT), Image.BOX)


def palette_for(images):
	"""One 256-colour table for every frame: the cream first, then 255 median-cut colours of the frames' other pixels."""
	sheet = Image.new("RGB", (WIDTH, HEIGHT * len(images)))
	for i, image in enumerate(images):
		sheet.paste(image, (0, i * HEIGHT))
	reduced = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
	table = reduced.getpalette()[: 255 * 3]
	colours = [CREAM] + [tuple(table[i : i + 3]) for i in range(0, len(table), 3)]
	flat = [c for colour in colours for c in colour]
	flat += [0] * (768 - len(flat))
	return colours, flat


def index_frames(images, flat):
	reference = Image.new("P", (1, 1))
	reference.putpalette(flat)
	return [list(image.quantize(palette=reference, dither=Image.Dither.NONE).tobytes()) for image in images]


def rle8(pixels):
	"""Microsoft RLE8, bottom-up: runs of three or more as encoded pairs, other pixels in absolute mode when there are three or more of them."""
	out = bytearray()
	for y in range(HEIGHT - 1, -1, -1):
		row = pixels[y * WIDTH : (y + 1) * WIDTH]
		x = 0
		literal = []

		def flush():
			if not literal:
				return
			if len(literal) < 3:
				for value in literal:
					out.extend((1, value))
			else:
				out.extend((0, len(literal)) + tuple(literal))
				if len(literal) % 2:
					out.append(0)
			literal.clear()

		while x < WIDTH:
			run = 1
			while x + run < WIDTH and row[x + run] == row[x] and run < 255:
				run += 1
			if run >= 3:
				flush()
				out.extend((run, row[x]))
			else:
				for _ in range(run):
					literal.append(row[x])
					if len(literal) == 255:
						flush()
			x += run
		flush()
		out.extend((0, 0) if y else (0, 1))
	return bytes(out)


def chunk(tag, data):
	return tag + struct.pack("<I", len(data)) + data + (b"\0" if len(data) % 2 else b"")


def avi(frames, colours):
	table = b"".join(bytes((b, g, r, 0)) for r, g, b in colours) + bytes(4 * (256 - len(colours)))
	data = [rle8(f) for f in frames]
	biggest = max(len(d) for d in data)
	bih = struct.pack("<IiiHHIIiiII", 40, WIDTH, HEIGHT, 1, 8, 1, biggest, 0, 0, 256, 0)
	avih = struct.pack("<IIIIIIIIII4I", 100000, biggest * 10, 0, 0x10, len(frames), 0, 1, biggest, WIDTH, HEIGHT, 0, 0, 0, 0)
	strh = b"vidsmrle" + struct.pack("<IHHIIIIIIIIhhhh", 0, 0, 0, 0, FPS_SCALE, FPS_RATE, 0, len(frames), biggest, 0xFFFFFFFF, 0, 0, 0, WIDTH, HEIGHT)
	strl = b"strl" + chunk(b"strh", strh) + chunk(b"strf", bih + table)
	hdrl = b"hdrl" + chunk(b"avih", avih) + chunk(b"LIST", strl)
	movi = b"movi" + b"".join(chunk(b"00dc", d) for d in data)
	index, offset = b"", 4
	for d in data:
		index += b"00dc" + struct.pack("<III", 0x10, offset, len(d))
		offset += 8 + len(d) + len(d) % 2
	return b"RIFF" + struct.pack("<I", 4 + 8 + len(hdrl) + 8 + len(movi) + 8 + len(index)) + b"AVI " + chunk(b"LIST", hdrl) + chunk(b"LIST", movi) + chunk(b"idx1", index)


def render(out_dir):
	os.makedirs(out_dir, exist_ok=True)
	for kind, name in (("copy", "160+161+167+168"), ("delete", "164+169")):
		images = [rasterise(frame_svg(kind, i)) for i in range(FLIGHT[kind][0])]
		colours, flat = palette_for(images)
		with open(os.path.join(out_dir, name + ".avi"), "wb") as f:
			f.write(avi(index_frames(images, flat), colours))
		sheet = Image.new("RGB", (WIDTH * 6, HEIGHT * math.ceil(len(images) / 6)), CREAM)
		for i, image in enumerate(images):
			sheet.paste(image, ((i % 6) * WIDTH, (i // 6) * HEIGHT))
		sheet.save(os.path.join(out_dir, kind + "-frames.png"))


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: gen_avi.py OUT_DIR")
	render(sys.argv[1])
