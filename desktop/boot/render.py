#!/usr/bin/env python3
# Render the Afterglow boot logo master to the exact 16-colour bitmap the ReactOS kernel boot screen loads, plus previews.
# Usage: render.py OUT_DIR
#
# boot-logo.svg (1656 x 1464) becomes a 414 x 366 bitmap in the 16 colours of palette.json. rsvg-convert draws the master at its
# own size, a box filter averages every 4 x 4 block into one pixel, and each pixel then takes the palette entry nearest to it in
# six-bit space (the VGA DAC truncates each channel to its top six bits, so that is the space the screen is seen in): the smallest
# squared distance between six-bit values wins, and a tie goes to the lower index. There is no dither: the master is drawn in flat
# palette colours, so only its edges and text need a nearer colour, and dithering would also swell the RLE4 runs past the slot.
# The progress bar's box is then forced to index 0, because the kernel draws the bar frame and fill there. Nothing in the output
# depends on the date or the machine.
#
# It writes afterglow-logo-4bit.bmp (4-bit, uncompressed), afterglow-logo-rle4.bmp (the same bitmap RLE4-compressed bottom-up,
# like the bitmap resource it replaces: BITMAPINFOHEADER, 16-entry palette, then the runs), afterglow-logo-1x.png and
# afterglow-logo-2x.png (through the colours the screen shows), and afterglow-logo-report.txt (the sizes against the slot).
#
# The Christmas logo is boot-logo-xmas.svg drawn the same way through palette-xmas.json (palette.json with entry 10 turned into the hat's red):
# afterglow-logo-xmas-4bit.bmp, afterglow-logo-xmas-rle4.bmp (the file the kernel's IDB_LOGO_XMAS is made from), afterglow-logo-xmas-1x.png,
# afterglow-logo-xmas-2x.png and afterglow-logo-xmas-report.txt, under the same slot. The hibernate strip is hibernate.svg (278 x 15, made by
# gen_hibernate.py): the 4 x 4 box filter, then index 15 where the type covers at least 43% of a pixel left of the box, index 13 where the frame
# does and index 0 elsewhere, so no fringe colour appears. It writes afterglow-hibernate-rle4.bmp, afterglow-hibernate-2x.png and
# afterglow-hibernate-report.txt.
# Needs rsvg-convert and Pillow.
#
# It also draws Afterglow's own copyright line from copyright.svg (153 x 26, made by gen_copyright.py): the same 4 x 4 box filter, then each
# pixel is index 15 where the type covers at least 43% of it and index 0 elsewhere. Only those two indices are used, because the palette has
# no ramp between the backdrop and the cream, and the nearest colour for a half-covered pixel would be a purple or a gold fringe. It writes
# afterglow-copyright-rle4.bmp (RLE4 like the logo, the file the kernel resource is made from), afterglow-copyright-2x.png and
# afterglow-copyright-report.txt. The kernel draws it at the bottom right (right edge 22 px in, bottom edge 20 px up), mirroring ReactOS's own.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import io
import json
import os
import re
import struct
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = "boot-logo.svg"
XMAS_MASTER = "boot-logo-xmas.svg"
HIBERNATE_MASTER = "hibernate.svg"
HIBERNATE_BOX_LEFT = 100  # the column where the strip's box starts; the type is to its left (gen_hibernate.py)
COPYRIGHT_MASTER = "copyright.svg"
COPYRIGHT_THRESHOLD = 0.43  # the share of a pixel the type must cover for the cream index
SCALE = 4


def load_palette(name="palette.json"):
	with open(os.path.join(HERE, name), encoding="utf-8") as f:
		spec = json.load(f)
	colours = [tuple(int(e["rgb"][i : i + 2], 16) for i in (1, 3, 5)) for e in spec["entries"]]
	assert [e["index"] for e in spec["entries"]] == list(range(16))
	assert len({tuple(c >> 2 for c in rgb) for rgb in colours}) == 16, "two entries are the same colour in six bits"
	box = spec["progressBox"]
	return spec, colours, (box["x"], box["y"], box["x"] + box["width"], box["y"] + box["height"])


def rasterise(width, height, master=MASTER):
	"""The master at its own size as 8-bit RGB. Fails when any pixel is see-through: a bitmap has nothing to blend it with."""
	try:
		result = subprocess.run(
			["rsvg-convert", "--format", "png", "--width", str(width), "--height", str(height), os.path.join(HERE, master)],
			check=True,
			stdout=subprocess.PIPE,
		)
	except FileNotFoundError:
		sys.exit("render.py: rsvg-convert is required (the librsvg2-bin package)")
	image = Image.open(io.BytesIO(result.stdout)).convert("RGBA")
	if image.getchannel("A").getextrema() != (255, 255):
		sys.exit(f"render.py: {master} has transparent pixels, and a boot bitmap cannot")
	return image.convert("RGB")


def quantise(image, colours, box):
	"""Palette indices, row by row, for an RGB image."""
	width, height = image.size
	six = [tuple(c >> 2 for c in rgb) for rgb in colours]
	cache = {}

	def nearest(rgb):
		key = tuple(c >> 2 for c in rgb)
		if key not in cache:
			cache[key] = min(range(16), key=lambda i: (sum((a - b) ** 2 for a, b in zip(key, six[i])), i))
		return cache[key]

	pixels = image.load()
	rows = []
	for y in range(height):
		row = []
		for x in range(width):
			row.append(0 if box[0] <= x < box[2] and box[1] <= y < box[3] else nearest(pixels[x, y]))
		rows.append(row)
	return rows


def threshold(image, colours):
	"""Palette indices (0 and 15 only), row by row, for an RGB image of the cream type on the backdrop."""
	back, ink = colours[0][1], colours[15][1]  # the green channel separates the two best
	pixels = image.load()
	width, height = image.size
	return [[15 if (pixels[x, y][1] - back) / (ink - back) >= COPYRIGHT_THRESHOLD else 0 for x in range(width)] for y in range(height)]


def threshold_strip(image, colours):
	"""Palette indices (0, 13 and 15 only), row by row, for the hibernate strip: cream type left of the box, a gold frame from it."""
	back, ink, gold = colours[0][1], colours[15][1], colours[13][1]  # the green channel separates the three best
	pixels = image.load()
	width, height = image.size
	rows = []
	for y in range(height):
		row = []
		for x in range(width):
			g = pixels[x, y][1]
			if x < HIBERNATE_BOX_LEFT:
				row.append(15 if (g - back) / (ink - back) >= COPYRIGHT_THRESHOLD else 0)
			else:
				row.append(13 if (g - back) / (gold - back) >= COPYRIGHT_THRESHOLD else 0)
		rows.append(row)
	return rows


def palette_bytes(colours):
	return b"".join(bytes((b, g, r, 0)) for r, g, b in colours)


def bmp(width, height, colours, bits, compression):
	info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 4, compression, len(bits), 0, 0, 16, 0)
	dib = info + palette_bytes(colours) + bits
	return b"BM" + struct.pack("<IHHI", 14 + len(dib), 0, 0, 14 + 40 + 64) + dib


def raw4(rows):
	"""Uncompressed 4-bit rows, bottom-up, two pixels a byte and padded to four bytes."""
	out = bytearray()
	for row in reversed(rows):
		packed = bytearray()
		for x in range(0, len(row), 2):
			packed.append((row[x] << 4) | (row[x + 1] if x + 1 < len(row) else 0))
		packed += b"\0" * (-len(packed) % 4)
		out += packed
	return bytes(out)


def rle4(rows):
	"""Encoded-mode runs only (count, colour pair), bottom-up, an end of line after each row and an end of bitmap at the last."""
	out = bytearray()
	for row in reversed(rows):
		x = 0
		while x < len(row):
			colour, run = row[x], 1
			while x + run < len(row) and row[x + run] == colour and run < 255:
				run += 1
			out += bytes((run, (colour << 4) | colour))
			x += run
		out += b"\0\0"
	out[-2:] = b"\0\1"
	return bytes(out)


def rle4_decode(bits, width, height):
	"""The pixels an RLE4 stream draws, for the round-trip check; handles encoded and absolute runs and the escapes."""
	rows = [[0] * width for _ in range(height)]
	x, y, i = 0, height - 1, 0
	while i < len(bits):
		count, value = bits[i], bits[i + 1]
		i += 2
		if count:
			for k in range(count):
				if 0 <= y < height and x < width:
					rows[y][x] = (value >> 4) if k % 2 == 0 else (value & 15)
				x += 1
		elif value == 0:
			x, y = 0, y - 1
		elif value == 1:
			break
		elif value == 2:
			x, y, i = x + bits[i], y - bits[i + 1], i + 2
		else:
			for k in range(value):
				byte = bits[i + k // 2]
				if 0 <= y < height and x < width:
					rows[y][x] = (byte >> 4) if k % 2 == 0 else (byte & 15)
				x += 1
			i += ((value + 1) // 2 + 1) & ~1
	return rows


def display(colours):
	"""The colours a capture of the booted screen shows: the top six bits, with the two low bits set when the six-bit value is odd."""
	return [tuple((c >> 2 << 2) | (3 if (c >> 2) & 1 else 0) for c in rgb) for rgb in colours]


def render_copyright(out_dir, colours):
	"""Afterglow's copyright bitmap, its preview and its report; returns the report text."""
	with open(os.path.join(HERE, COPYRIGHT_MASTER), encoding="utf-8") as f:
		head = f.read(2000)
	big_width, big_height = (int(v) for v in re.search(r'<svg[^>]* width="(\d+)" height="(\d+)"', head).groups())
	width, height = big_width // SCALE, big_height // SCALE
	rows = threshold(rasterise(big_width, big_height, COPYRIGHT_MASTER).resize((width, height), Image.BOX), colours)
	compressed = rle4(rows)
	assert rle4_decode(compressed, width, height) == rows, "the RLE4 stream does not decode to the copyright bitmap"
	data = bmp(width, height, colours, compressed, 2)
	with open(os.path.join(out_dir, "afterglow-copyright-rle4.bmp"), "wb") as f:
		f.write(data)
	shown = Image.new("RGB", (width, height))
	shown.putdata([display(colours)[i] for row in rows for i in row])
	shown.resize((width * 2, height * 2), Image.NEAREST).save(os.path.join(out_dir, "afterglow-copyright-2x.png"), optimize=False)
	report = (
		f"copyright canvas {width} x {height}\n"
		f"palette indices used: {' '.join(map(str, sorted({i for row in rows for i in row})))}\n"
		f"RLE4 DIB (header, palette and runs): {len(data) - 14} bytes\n"
		f"drawn at x {640 - 22 - width}, y {480 - 20 - height} on the 640 x 480 screen (bottom right, mirroring ReactOS's own)\n"
	)
	with open(os.path.join(out_dir, "afterglow-copyright-report.txt"), "w", encoding="utf-8") as f:
		f.write(report)
	return report


# The other boot bitmaps (gen_bitmaps.py): output file, art master, and the type layers drawn over it (a layer's ink is a palette colour).
BITMAPS = {
	"progress": ("progress.svg", []),
	"line": ("line.svg", []),
	"bar": ("bar.svg", []),
	"header": ("header.svg", ["header-type.svg", "header-line-type.svg"]),
	"footer": ("footer.svg", []),
	"hserver": ("header-server.svg", ["header-type.svg", "header-line-type.svg"]),
	"fserver": ("footer-server.svg", []),
	"shutdown": ("shutdown.svg", ["shutdown-type.svg"]),
}
BITMAP_DIR = "bitmaps"


def rasterise_rgba(path, width, height):
	result = subprocess.run(["rsvg-convert", "--format", "png", "--width", str(width), "--height", str(height), path], check=True, stdout=subprocess.PIPE)
	return Image.open(io.BytesIO(result.stdout)).convert("RGBA")


def bitmap_rows(name, colours):
	"""Palette indices for one of the other boot bitmaps: the art quantised to the nearest palette colour (it is drawn flat, so each pixel is
	exact), then each type layer's cover of at least COPYRIGHT_THRESHOLD set to the layer's ink index."""
	art, layers = BITMAPS[name]
	path = os.path.join(HERE, BITMAP_DIR, art)
	with open(path, encoding="utf-8") as f:
		width, height = (int(v) // SCALE for v in re.search(r'<svg[^>]* width="(\d+)" height="(\d+)"', f.read(3000)).groups())
	big = rasterise_rgba(path, width * SCALE, height * SCALE)
	if big.getchannel("A").getextrema() != (255, 255):
		sys.exit(f"render.py: {art} has transparent pixels, and a boot bitmap cannot")
	six = [tuple(c >> 2 for c in rgb) for rgb in colours]
	small = big.convert("RGB").resize((width, height), Image.BOX)
	pixels = small.load()
	rows = [[min(range(16), key=lambda i: (sum((a - b) ** 2 for a, b in zip(tuple(c >> 2 for c in pixels[x, y]), six[i])), i)) for x in range(width)] for y in range(height)]
	for layer in layers:
		lpath = os.path.join(HERE, BITMAP_DIR, layer)
		with open(lpath, encoding="utf-8") as f:
			ink = re.search(r'fill="#([0-9a-f]{6})"', f.read()).group(1)
		index = colours.index(tuple(int(ink[i : i + 2], 16) for i in (0, 2, 4)))
		alpha = rasterise_rgba(lpath, width * SCALE, height * SCALE).getchannel("A").resize((width, height), Image.BOX).load()
		for y in range(height):
			for x in range(width):
				if alpha[x, y] / 255 >= COPYRIGHT_THRESHOLD:
					rows[y][x] = index
	return width, height, rows


def render_bitmaps(out_dir, colours):
	"""The other boot bitmaps as RLE4 files with their previews; returns the report lines."""
	report = []
	for name in BITMAPS:
		width, height, rows = bitmap_rows(name, colours)
		compressed = rle4(rows)
		assert rle4_decode(compressed, width, height) == rows, f"the RLE4 stream does not decode to {name}"
		with open(os.path.join(out_dir, f"afterglow-{name}-rle4.bmp"), "wb") as f:
			f.write(bmp(width, height, colours, compressed, 2))
		shown = Image.new("RGB", (width, height))
		shown.putdata([display(colours)[i] for row in rows for i in row])
		shown.save(os.path.join(out_dir, f"afterglow-{name}-1x.png"), optimize=False)
		report.append(f"{name} {width} x {height}: indices {' '.join(map(str, sorted({i for row in rows for i in row})))}, RLE4 {len(compressed)} bytes\n")
	return "".join(report)


def render_logo(out_dir, master, palette_name, stem):
	"""One boot logo: its two BMPs, two previews and report, written as `stem`-*; returns (report text, RLE4 bytes, palette colours)."""
	spec, colours, box = load_palette(palette_name)
	width, height = spec["size"]
	rows = quantise(rasterise(width * SCALE, height * SCALE, master).resize((width, height), Image.BOX), colours, box)
	compressed = rle4(rows)
	assert rle4_decode(compressed, width, height) == rows, "the RLE4 stream does not decode to the bitmap"
	files = {
		f"{stem}-4bit.bmp": bmp(width, height, colours, raw4(rows), 0),
		f"{stem}-rle4.bmp": bmp(width, height, colours, compressed, 2),
	}
	shown = Image.new("RGB", (width, height))
	shown.putdata([display(colours)[i] for row in rows for i in row])
	shown.save(os.path.join(out_dir, f"{stem}-1x.png"), optimize=False)
	shown.resize((width * 2, height * 2), Image.NEAREST).save(os.path.join(out_dir, f"{stem}-2x.png"), optimize=False)
	for name, data in files.items():
		with open(os.path.join(out_dir, name), "wb") as f:
			f.write(data)
	dib = len(files[f"{stem}-rle4.bmp"]) - 14
	used = sorted({i for row in rows for i in row})
	report = (
		f"canvas {width} x {height}\n"
		f"palette indices used: {' '.join(map(str, used))}\n"
		f"RLE4 pixel data: {len(compressed)} bytes\n"
		f"RLE4 DIB (header, palette and runs): {dib} bytes, slot {spec['slot']}, {spec['slot'] - dib} to spare\n"
		f"4-bit uncompressed file: {len(files[f'{stem}-4bit.bmp'])} bytes\n"
	)
	with open(os.path.join(out_dir, f"{stem}-report.txt"), "w", encoding="utf-8") as f:
		f.write(report)
	if dib > spec["slot"]:
		sys.exit(f"render.py: the RLE4 DIB of {master} is {dib} bytes and the slot holds {spec['slot']}")
	return report, colours


def render_hibernate(out_dir, colours):
	"""The hibernate strip, its preview and its report; returns the report text."""
	with open(os.path.join(HERE, HIBERNATE_MASTER), encoding="utf-8") as f:
		head = f.read(2000)
	big_width, big_height = (int(v) for v in re.search(r'<svg[^>]* width="(\d+)" height="(\d+)"', head).groups())
	width, height = big_width // SCALE, big_height // SCALE
	rows = threshold_strip(rasterise(big_width, big_height, HIBERNATE_MASTER).resize((width, height), Image.BOX), colours)
	compressed = rle4(rows)
	assert rle4_decode(compressed, width, height) == rows, "the RLE4 stream does not decode to the hibernate strip"
	data = bmp(width, height, colours, compressed, 2)
	with open(os.path.join(out_dir, "afterglow-hibernate-rle4.bmp"), "wb") as f:
		f.write(data)
	shown = Image.new("RGB", (width, height))
	shown.putdata([display(colours)[i] for row in rows for i in row])
	shown.resize((width * 2, height * 2), Image.NEAREST).save(os.path.join(out_dir, "afterglow-hibernate-2x.png"), optimize=False)
	report = (
		f"hibernate strip {width} x {height}\n"
		f"palette indices used: {' '.join(map(str, sorted({i for row in rows for i in row})))}\n"
		f"RLE4 DIB (header, palette and runs): {len(data) - 14} bytes\n"
	)
	with open(os.path.join(out_dir, "afterglow-hibernate-report.txt"), "w", encoding="utf-8") as f:
		f.write(report)
	return report


def render(out_dir):
	os.makedirs(out_dir, exist_ok=True)
	report, colours = render_logo(out_dir, MASTER, "palette.json", "afterglow-logo")
	xmas_report, _ = render_logo(out_dir, XMAS_MASTER, "palette-xmas.json", "afterglow-logo-xmas")
	return report + xmas_report + render_copyright(out_dir, colours) + render_hibernate(out_dir, colours) + render_bitmaps(out_dir, colours)


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	print(render(sys.argv[1]), end="")
