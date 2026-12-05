#!/usr/bin/env python3
# Render the Afterglow Appearance-page preview master to the exact bitmap ReactOS Setup loads, plus PNG previews for the docs.
# Usage: render.py OUT_DIR
#
# theme-preview.svg (720 x 652) becomes afterglow-preview.bmp, 180 x 163: the picture syssetup.dll's Appearance page shows for a style
# (the stock ones are thmclassic.bmp, thmlautus.bmp, thmlunar.bmp and thmmizu.bmp). It is a 24-bit uncompressed BMP, bottom-up, with
# a zeroed pixel density and no colour profile, so the same master gives the same bytes. The master is four times the target, so
# rsvg-convert draws it at 720 x 652 and a box filter averages every 4 x 4 block into one pixel. The page adds its bitmaps to an image
# list with ImageList_AddMasked and RGB(255, 0, 255) as the key colour, so the render stops if any pixel is exactly that colour (the
# stock previews have none): the picture is opaque. The PNGs are the bitmap at 2x and 4x, and afterglow-appearance-preview.png shows
# the bitmap at 1x and 2x on the dialog face. Needs rsvg-convert and Pillow.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import io
import os
import struct
import subprocess
import sys

from PIL import Image

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 4
SIZE = (180, 163)
GALLERY = (220, 199)  # the large picture of the gallery page, for every palette and mode and for Classic
THUMB = (72, 65)  # the thumbnail in the gallery's grid
MASTER = "theme-preview.svg"
KEY = (255, 0, 255)
FACE = (212, 208, 200)


def rasterise(master, width, height):
	return rasterise_file(os.path.join(HERE, master), width, height)


def rasterise_file(path, width, height):
	"""The master at the given size as 8-bit RGB. Fails when any pixel is see-through: a BMP has nothing to blend it with."""
	master = os.path.basename(path)
	try:
		result = subprocess.run(
			["rsvg-convert", "--format", "png", "--width", str(width), "--height", str(height), path],
			check=True,
			stdout=subprocess.PIPE,
		)
	except FileNotFoundError:
		sys.exit("render.py: rsvg-convert is required (the librsvg2-bin package)")
	image = Image.open(io.BytesIO(result.stdout)).convert("RGBA")
	if image.getchannel("A").getextrema() != (255, 255):
		sys.exit(f"render.py: {master} has transparent pixels, and this bitmap cannot")
	return image.convert("RGB")


def bmp24(image):
	"""A 24-bit BI_RGB BMP, rows bottom-up and padded to four bytes, with a zeroed pixel density and no colour table."""
	width, height = image.size
	pad = b"\0" * (-width * 3 % 4)
	pixels = image.tobytes()
	rows = []
	for y in range(height - 1, -1, -1):
		row = pixels[y * width * 3 : (y + 1) * width * 3]
		rows.append(b"".join(row[x : x + 3][::-1] for x in range(0, len(row), 3)) + pad)
	data = b"".join(rows)
	offset = 14 + 40
	header = struct.pack("<2sIHHI", b"BM", offset + len(data), 0, 0, offset)
	info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, len(data), 0, 0, 0, 0)
	return header + info + data


def write_palettes(out_dir):
	"""The ten palette previews, afterglow-preview-<palette>[-light].bmp, each drawn from preview-template.svg (see gen_previews.py)."""
	import tempfile

	sys.path.insert(0, HERE)
	import gen_previews

	for colour in gen_previews.colours():
		with tempfile.TemporaryDirectory() as scratch:
			path = os.path.join(scratch, "preview.svg")
			with open(path, "w", encoding="utf-8") as f:
				f.write(gen_previews.svg_for(colour))
			big = rasterise_file(path, SIZE[0] * SCALE, SIZE[1] * SCALE)
		small = big.resize(SIZE, Image.BOX)
		if any(c == KEY for _, c in small.getcolors(SIZE[0] * SIZE[1])):
			sys.exit(f"render.py: the {colour} preview contains #ff00ff, which the Appearance page would key out")
		with open(os.path.join(out_dir, f"afterglow-preview-{gen_previews.name_for(colour)}.bmp"), "wb") as f:
			f.write(bmp24(small))


def write_gallery(out_dir):
	"""The Setup gallery's pictures from the same template: afterglow-gallery-<name>.bmp at 220 x 199 and afterglow-thumb-<name>.bmp at
	72 x 65 for the ten palette and mode colours and for Classic (name `classic`). The template's 180 x 163 is 1.222 times 220 x 199
	and 72 x 65 is 0.4 times 180 x 163 (less 0.1 percent of stretch), drawn at four times the size and averaged down like the others."""
	import tempfile

	sys.path.insert(0, HERE)
	import gen_previews

	for colour in gen_previews.all_colours():
		with tempfile.TemporaryDirectory() as scratch:
			path = os.path.join(scratch, "preview.svg")
			with open(path, "w", encoding="utf-8") as f:
				f.write(gen_previews.svg_for(colour))
			for stem, size in (("gallery", GALLERY), ("thumb", THUMB)):
				big = rasterise_file(path, size[0] * SCALE, size[1] * SCALE)
				small = big.resize(size, Image.BOX)
				if any(c == KEY for _, c in small.getcolors(size[0] * size[1])):
					sys.exit(f"render.py: the {colour} {stem} contains #ff00ff, which the Appearance page would key out")
				with open(os.path.join(out_dir, f"afterglow-{stem}-{gen_previews.name_for(colour)}.bmp"), "wb") as f:
					f.write(bmp24(small))


def write_classic(out_dir):
	"""The Classic style's preview (syssetup.dll thmclassic.bmp): preview-classic.svg, drawn by hand in the classic scheme's colours."""
	small = rasterise("preview-classic.svg", SIZE[0] * SCALE, SIZE[1] * SCALE).resize(SIZE, Image.BOX)
	if any(c == KEY for _, c in small.getcolors(SIZE[0] * SIZE[1])):
		sys.exit("render.py: the Classic preview contains #ff00ff, which the Appearance page would key out")
	with open(os.path.join(out_dir, "afterglow-preview-classic.bmp"), "wb") as f:
		f.write(bmp24(small))


def render(out_dir):
	os.makedirs(out_dir, exist_ok=True)
	write_classic(out_dir)
	big = rasterise(MASTER, SIZE[0] * SCALE, SIZE[1] * SCALE)
	small = big.resize(SIZE, Image.BOX)
	if any(colour == KEY for _, colour in small.getcolors(SIZE[0] * SIZE[1])):
		sys.exit("render.py: the preview contains #ff00ff, which the Appearance page would key out")
	with open(os.path.join(out_dir, "afterglow-preview.bmp"), "wb") as f:
		f.write(bmp24(small))
	small.resize((SIZE[0] * 2, SIZE[1] * 2), Image.NEAREST).save(os.path.join(out_dir, "afterglow-preview-2x.png"), optimize=False)
	small.resize((SIZE[0] * 4, SIZE[1] * 4), Image.NEAREST).save(os.path.join(out_dir, "afterglow-preview-4x.png"), optimize=False)
	write_palettes(out_dir)
	write_gallery(out_dir)
	pad = 12
	sheet = Image.new("RGB", (pad * 3 + SIZE[0] * 3, pad * 2 + SIZE[1] * 2), FACE)
	sheet.paste(small, (pad, pad))
	sheet.paste(small.resize((SIZE[0] * 2, SIZE[1] * 2), Image.NEAREST), (pad * 2 + SIZE[0], pad))
	sheet.save(os.path.join(out_dir, "afterglow-appearance-preview.png"), optimize=False)


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	render(sys.argv[1])
