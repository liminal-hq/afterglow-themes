#!/usr/bin/env python3
# Render the Afterglow Setup art masters to the exact bitmaps ReactOS loads, plus PNG previews and the contact sheet for the docs.
# Usage: render.py OUT_DIR
#
# Each master is drawn by rsvg-convert at four times its bitmap and a box filter averages every 4 x 4 block into one pixel, as the logon
# banner is. Every bitmap is an uncompressed BI_RGB BMP, bottom-up, with a zeroed pixel density and no colour profile, so the same masters
# give the same bytes:
#
#   setup-watermark.bmp       164 x 400, 24-bit (196,854 bytes): syssetup.dll and reactos.exe bitmap 100, written into a new section
#   setup-watermark-8bit.bmp  164 x 400, 8-bit, 256 entries (66,678 bytes): the fallback if a display depth problem shows; maximum-coverage
#                             quantised without dithering, with pixel (0,0) kept exactly the desktop colour
#   setup-header.bmp          49 x 49, 24-bit (7,306 bytes): syssetup.dll and reactos.exe bitmap 101
#   live-logo.bmp             320 x 159, 24-bit (152,694 bytes): userinit.exe bitmap 100, the UN-premultiplied colour, 0, 0, 0 where the alpha is 0
#   live-logo-mask.bmp        320 x 159, 8-bit, an exact grey ramp palette (entry i is i, i, i), each pixel the alpha: userinit.exe bitmap 101
#
# userinit.exe's InitLogo reads the red byte of each mask pixel as the alpha and premultiplies the colour by it, so the two live bitmaps
# are the colour and the alpha of one RGBA render. afterglow-setup-preview.png (the contact sheet, with no text) shows every bitmap at 1x
# and 2x, the watermark with its 96 DPI cut line at row 314 and the live logo composed the way InitLogo does on the dialog face and on
# classic grey. Needs rsvg-convert and Pillow.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import io
import os
import struct
import subprocess
import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 4
# name, master, bitmap width and height
WATERMARK = ("setup-watermark", "setup-watermark.svg", 164, 400)
HEADER = ("setup-header", "setup-header.svg", 49, 49)
LIVE = ("live-logo", "live-logo.svg", 320, 159)
CUT_ROW = 314  # the page is 317 x 193 dialog units, which is 314 rows of the watermark at 96 DPI
CREAM, GREY = (212, 208, 200), (192, 192, 192)


def rasterise(master, width, height, rgba=False, without_text=False):
	"""The master at its own size as 8-bit RGB (or RGBA). An RGB render fails when any pixel is see-through: a BMP has nothing to blend it
	with. without_text draws the master with its "text" group left out, for the tests."""
	with open(os.path.join(HERE, master), "rb") as f:
		source = f.read()
	if without_text:
		start = source.index(b'<g id="text">')
		end = source.index(b"</g>", start) + len(b"</g>")
		source = source[:start] + source[end:]
	try:
		result = subprocess.run(
			["rsvg-convert", "--format", "png", "--width", str(width), "--height", str(height)],
			check=True,
			input=source,
			stdout=subprocess.PIPE,
		)
	except FileNotFoundError:
		sys.exit("render.py: rsvg-convert is required (the librsvg2-bin package)")
	image = Image.open(io.BytesIO(result.stdout)).convert("RGBA")
	if rgba:
		return image
	if image.getchannel("A").getextrema() != (255, 255):
		sys.exit(f"render.py: {master} has transparent pixels, and this bitmap cannot")
	return image.convert("RGB")


def downsample(master, width, height, rgba=False, without_text=False):
	"""The master box-filtered from 4x to the bitmap's size. An RGBA image is averaged premultiplied, so the colour of a see-through pixel
	never bleeds into its neighbours."""
	big = rasterise(master, width * SCALE, height * SCALE, rgba, without_text)
	return big, big.resize((width, height), Image.BOX)


def bmp_headers(width, height, bits, palette_bytes, data_length):
	offset = 14 + 40 + palette_bytes
	header = struct.pack("<2sIHHI", b"BM", offset + data_length, 0, 0, offset)
	info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, bits, 0, data_length, 0, 0, palette_bytes // 4 if bits == 8 else 0, 0)
	return header + info


def bmp24(image):
	"""A 24-bit BI_RGB BMP, rows bottom-up and padded to four bytes, with a zeroed pixel density and no colour table."""
	width, height = image.size
	pad = b"\0" * (-width * 3 % 4)
	pixels = image.convert("RGB").tobytes()
	rows = []
	for y in range(height - 1, -1, -1):
		row = pixels[y * width * 3 : (y + 1) * width * 3]
		rows.append(b"".join(row[x : x + 3][::-1] for x in range(0, len(row), 3)) + pad)
	data = b"".join(rows)
	return bmp_headers(width, height, 24, 0, len(data)) + data


def bmp8(indices, size, palette):
	"""An 8-bit BI_RGB BMP with a 256-entry palette (B, G, R, 0 each), rows bottom-up and padded to four bytes."""
	width, height = size
	pad = b"\0" * (-width % 4)
	rows = [indices[y * width : (y + 1) * width] + pad for y in range(height - 1, -1, -1)]
	data = b"".join(rows)
	table = b"".join(bytes((b, g, r, 0)) for r, g, b in palette)
	return bmp_headers(width, height, 8, len(table), len(data)) + table + data


def quantise(image):
	"""256 colours by maximum coverage with no dithering; the palette entry of pixel (0,0) is set to that pixel's exact colour, so the wizard's
	fill beyond row 400 (the colour of pixel (0,0)) is the desktop colour."""
	quantised = image.quantize(colors=256, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE)
	flat = quantised.getpalette()[:768]
	palette = [tuple(flat[i : i + 3]) for i in range(0, 768, 3)]
	palette += [(0, 0, 0)] * (256 - len(palette))
	indices = bytearray(quantised.tobytes())
	palette[indices[0]] = image.getpixel((0, 0))
	return bytes(indices), palette


def compose(colour, alpha, ground):
	"""What InitLogo draws: the colour premultiplied by the mask's red byte, then source-over onto a ground of one colour."""
	width, height = colour.size
	out = Image.new("RGB", colour.size)
	colour_pixels, alpha_pixels, out_pixels = colour.load(), alpha.load(), out.load()
	for y in range(height):
		for x in range(width):
			a = alpha_pixels[x, y]
			out_pixels[x, y] = tuple((colour_pixels[x, y][c] * a + 127) // 255 + (ground[c] * (255 - a) + 127) // 255 for c in range(3))
	return out


def split_live(rgba):
	"""The un-premultiplied colour (0, 0, 0 where the alpha is 0, so the bytes are fixed) and the alpha as an L image."""
	alpha = rgba.getchannel("A")
	colour = Image.merge("RGB", rgba.split()[:3])
	black = Image.new("RGB", colour.size, (0, 0, 0))
	colour = Image.composite(colour, black, alpha.point(lambda value: 255 if value else 0))
	return colour, alpha


def contact_sheet(watermark, header, colour, alpha):
	"""Every bitmap at 1x and 2x on mid grey, with no text so the sheet depends only on the masters. The watermark carries its 96 DPI cut
	line, the header sits on white and the live logo is composed on the dialog face and on classic grey."""
	sheet = Image.new("RGB", (1526, 832), (128, 128, 128))
	draw = ImageDraw.Draw(sheet)
	for image, left in ((watermark.resize((watermark.width * 2, watermark.height * 2), Image.NEAREST), 16), (watermark, 360)):
		sheet.paste(image, (left, 16))
		line_y = 16 + CUT_ROW * (image.width // watermark.width)
		draw.line([(left, line_y), (left + image.width - 1, line_y)], fill=(255, 0, 255), width=1)
	sheet.paste(Image.new("RGB", (170, 118), (255, 255, 255)), (540, 16))
	sheet.paste(header, (546, 22))
	sheet.paste(header.resize((98, 98), Image.NEAREST), (604, 22))
	for index, face in enumerate((CREAM, GREY)):
		composed = compose(colour, alpha, face)
		top = 150 + index * 336
		sheet.paste(composed.resize((composed.width * 2, composed.height * 2), Image.NEAREST), (540, top))
		sheet.paste(composed, (1190, top))
	return sheet


def render(out_dir):
	os.makedirs(out_dir, exist_ok=True)
	written = {}

	def save(name, data):
		with open(os.path.join(out_dir, name), "wb") as f:
			f.write(data)
		written[name] = data

	name, master, width, height = WATERMARK
	big, small = downsample(master, width, height)
	save(f"{name}.bmp", bmp24(small))
	indices, palette = quantise(small)
	save(f"{name}-8bit.bmp", bmp8(indices, (width, height), palette))
	small.resize((width * 2, height * 2), Image.NEAREST).save(os.path.join(out_dir, f"{name}-2x.png"), optimize=False)
	watermark = small

	name, master, width, height = HEADER
	big, header = downsample(master, width, height)
	save(f"{name}.bmp", bmp24(header))
	header.resize((width * 4, height * 4), Image.NEAREST).save(os.path.join(out_dir, f"{name}-4x.png"), optimize=False)

	name, master, width, height = LIVE
	big, rgba = downsample(master, width, height, rgba=True)
	colour, alpha = split_live(rgba)
	save(f"{name}.bmp", bmp24(colour))
	grey_palette = [(index, index, index) for index in range(256)]
	save(f"{name}-mask.bmp", bmp8(alpha.tobytes(), (width, height), grey_palette))
	for ground_name, face in (("cream", CREAM), ("grey", GREY)):
		compose(colour, alpha, face).resize((width * 2, height * 2), Image.NEAREST).save(os.path.join(out_dir, f"{name}-{ground_name}-2x.png"), optimize=False)

	contact_sheet(watermark, header, colour, alpha).save(os.path.join(out_dir, "afterglow-setup-preview.png"), optimize=False)
	return written


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	render(sys.argv[1])
