#!/usr/bin/env python3
# Check the Setup art bitmaps against the briefs: exact sizes and depths, reproducible bytes, the watermark's safe area, the header's white
# margin, the live logo's colour and mask pairing, and the contrast of every text colour on its ground, all from the rendered pixels.
# Usage: test_setup.py   (needs rsvg-convert and Pillow; standard library unittest)
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import os
import struct
import sys
import tempfile
import unittest

from PIL import Image

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render  # noqa: E402

DESKTOP_COLOUR = (9, 14, 42)
WHITE, GOLD_LIGHT, TEXT2 = (255, 255, 255), (255, 208, 142), (180, 191, 206)


def read_bmp(data):
	"""(width, height, bits, compression, density, colours, palette, top-down pixel rows as tuples or indices)."""
	assert data[:2] == b"BM"
	offset = struct.unpack_from("<I", data, 10)[0]
	size, width, height, planes, bits, compression, _image, xppm, yppm, colours, important = struct.unpack_from("<IiiHHIIiiII", data, 14)
	assert size == 40 and planes == 1 and height > 0
	palette = [tuple(data[54 + 4 * i : 54 + 4 * i + 3][::-1]) for i in range(colours)] if bits == 8 else []
	stride = (width * bits // 8 + 3) // 4 * 4
	rows = []
	for y in range(height - 1, -1, -1):
		row = data[offset + y * stride : offset + y * stride + width * bits // 8]
		if bits == 24:
			rows.append([tuple(row[x * 3 : x * 3 + 3][::-1]) for x in range(width)])
		else:
			rows.append(list(row))
	return {"width": width, "height": height, "bits": bits, "compression": compression, "density": (xppm, yppm), "colours": colours,
		"important": important, "palette": palette, "rows": rows, "offset": offset, "length": len(data)}


def channel(value):
	value /= 255
	return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def luminance(colour):
	return 0.2126 * channel(colour[0]) + 0.7152 * channel(colour[1]) + 0.0722 * channel(colour[2])


def contrast(one, other):
	high, low = sorted((luminance(one), luminance(other)), reverse=True)
	return (high + 0.05) / (low + 0.05)


def text_pixels(with_text, without_text, rows, columns):
	"""The text pixels in a band: every pixel the text layer changed, and the ground each one sits on."""
	pairs = []
	for y in rows:
		for x in columns:
			if with_text.getpixel((x, y)) != without_text.getpixel((x, y)):
				pairs.append(without_text.getpixel((x, y)))
	return pairs


class SetupArt(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
			cls.files = render.render(first)
			cls.again = render.render(second)
		cls.watermark = read_bmp(cls.files["setup-watermark.bmp"])
		cls.watermark8 = read_bmp(cls.files["setup-watermark-8bit.bmp"])
		cls.header = read_bmp(cls.files["setup-header.bmp"])
		cls.logo = read_bmp(cls.files["live-logo.bmp"])
		cls.mask = read_bmp(cls.files["live-logo-mask.bmp"])

	def test_two_renders_are_byte_identical(self):
		self.assertEqual(self.files, self.again)

	def test_sizes_and_depths(self):
		for name, width, height, bits, length in (
			("setup-watermark.bmp", 164, 400, 24, 196854),
			("setup-watermark-8bit.bmp", 164, 400, 8, 66678),
			("setup-header.bmp", 49, 49, 24, 7306),
			("live-logo.bmp", 320, 159, 24, 152694),
			("live-logo-mask.bmp", 320, 159, 8, 51958),
		):
			bmp = read_bmp(self.files[name])
			self.assertEqual((bmp["width"], bmp["height"], bmp["bits"], bmp["length"]), (width, height, bits, length), name)
			self.assertEqual((bmp["compression"], bmp["density"], bmp["important"]), (0, (0, 0), 0), name)
		# as resources, without the 14-byte file header: the stock slot sizes of userinit.exe 100 and 101
		self.assertEqual((len(self.files["live-logo.bmp"]) - 14, len(self.files["live-logo-mask.bmp"]) - 14), (152680, 51944))

	def test_watermark_corner_is_the_desktop_colour(self):
		self.assertEqual(self.watermark["rows"][0][0], DESKTOP_COLOUR)
		self.assertEqual(self.watermark8["palette"][self.watermark8["rows"][0][0]], DESKTOP_COLOUR)

	def test_watermark_8bit_is_close_to_the_24bit(self):
		worst = 0
		for row24, row8 in zip(self.watermark["rows"], self.watermark8["rows"]):
			for colour, index in zip(row24, row8):
				worst = max(worst, max(abs(a - b) for a, b in zip(colour, self.watermark8["palette"][index])))
		self.assertLessEqual(worst, 12)

	def test_watermark_text_stays_in_the_safe_area(self):
		with_text = render.downsample("setup-watermark.svg", 164, 400)[1]
		without_text = render.downsample("setup-watermark.svg", 164, 400, without_text=True)[1]
		difference = Image.new("L", with_text.size)
		pixels = difference.load()
		for y in range(400):
			for x in range(164):
				if with_text.getpixel((x, y)) != without_text.getpixel((x, y)):
					pixels[x, y] = 255
		left, top, right, bottom = difference.getbbox()
		self.assertGreaterEqual(top, 30)
		self.assertLessEqual(bottom, 90)
		self.assertGreaterEqual(left, 12)
		self.assertLessEqual(right, 152)

	def test_watermark_scene_is_above_the_cut_and_land_is_plain_below_row_300(self):
		without_text = render.downsample("setup-watermark.svg", 164, 400, without_text=True)[1]
		# the sun, the halo's last visible reach and the horizon are in rows 170 to 300
		sun_rows = [y for y in range(400) if any(without_text.getpixel((x, y))[0] > 200 and without_text.getpixel((x, y))[2] < 120 for x in range(164))]
		self.assertGreaterEqual(min(sun_rows), 170)
		self.assertLessEqual(max(sun_rows), 300)
		# below row 300 only the land gradient remains: every row is one flat colour across the panel
		for y in range(300, 400):
			self.assertEqual(len({without_text.getpixel((x, y)) for x in range(164)}), 1, y)

	def test_watermark_text_contrast(self):
		with_text = render.downsample("setup-watermark.svg", 164, 400)[1]
		without_text = render.downsample("setup-watermark.svg", 164, 400, without_text=True)[1]
		for colour, rows, columns in ((WHITE, range(30, 60), range(12, 153)), (GOLD_LIGHT, range(62, 73), range(12, 153)), (TEXT2, range(75, 90), range(12, 153))):
			grounds = text_pixels(with_text, without_text, rows, columns)
			self.assertTrue(grounds)
			self.assertGreaterEqual(min(contrast(colour, ground) for ground in grounds), 4.5, colour)

	def test_header_has_a_white_margin(self):
		rows = self.header["rows"]
		for y in range(49):
			for x in range(49):
				if x < 2 or y < 2 or x > 46 or y > 46:
					self.assertEqual(rows[y][x], WHITE, (x, y))
		self.assertNotEqual(rows[24][24], WHITE)

	def test_live_logo_pairs_with_its_mask(self):
		self.assertEqual(self.mask["palette"], [(i, i, i) for i in range(256)])
		self.assertEqual(self.mask["colours"], 256)
		rgba = render.downsample("live-logo.svg", 320, 159, rgba=True)[1]
		premultiplied = rgba.convert("RGBa")
		for y in range(159):
			for x in range(320):
				alpha = self.mask["rows"][y][x]
				colour = self.logo["rows"][y][x]
				self.assertEqual(alpha, rgba.getpixel((x, y))[3])
				if alpha == 0:
					self.assertEqual(colour, (0, 0, 0))
				reference = premultiplied.getpixel((x, y))
				for c in range(3):
					self.assertLessEqual(abs((colour[c] * alpha + 127) // 255 - reference[c]), 1, (x, y))

	def test_live_logo_is_opaque_only_on_the_plate(self):
		x0, y0, width, height, _radius = 8, 4, 304, 144, 10
		for y in range(159):
			for x in range(320):
				alpha = self.mask["rows"][y][x]
				if alpha == 255:
					self.assertTrue(x0 <= x < x0 + width and y0 <= y < y0 + height, (x, y))
				if not (x0 <= x < x0 + width and y0 <= y < y0 + height):
					self.assertLessEqual(alpha, 120, (x, y))
					self.assertEqual(self.logo["rows"][y][x], (0, 0, 0), (x, y))
				if y > 155:
					self.assertEqual(alpha, 0, (x, y))
		# the middle of the plate is solid and the corners are rounded away
		self.assertEqual(self.mask["rows"][80][160], 255)
		self.assertLess(self.mask["rows"][y0][x0], 128)

	def test_live_logo_text_contrast_and_sits_on_the_plate(self):
		rgba = render.downsample("live-logo.svg", 320, 159, rgba=True)[1].convert("RGB")
		bare = render.downsample("live-logo.svg", 320, 159, rgba=True, without_text=True)[1].convert("RGB")
		for colour, rows in ((WHITE, range(36, 84)), (GOLD_LIGHT, range(84, 96)), (TEXT2, range(124, 140))):
			grounds = text_pixels(rgba, bare, rows, range(10, 310))
			self.assertTrue(grounds)
			self.assertGreaterEqual(min(contrast(colour, ground) for ground in grounds), 4.5, colour)
		changed = [(x, y) for y in range(159) for x in range(320) if rgba.getpixel((x, y)) != bare.getpixel((x, y))]
		self.assertTrue(all(18 <= x < 302 and 30 <= y < 142 for x, y in changed))


if __name__ == "__main__":
	unittest.main()
