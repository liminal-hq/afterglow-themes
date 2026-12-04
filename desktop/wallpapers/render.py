#!/usr/bin/env python3
# Render the Afterglow Dusk dark smooth wallpaper to the 1024 x 768 24-bit BMP ReactOS and other 4:3 desktops load.
# Usage: render.py OUT_DIR
#
# The same pipeline as scripts/render-wallpapers.mjs makes for the BMPs, and the same bytes, with no ImageMagick and no Node: rsvg-convert
# draws assets/wallpapers/afterglow-dusk-dark-smooth.svg at its full size (3840 x 2160), the centre 4:3 crop (x 480 to 3360) is scaled to
# 1024 x 768 with ImageMagick's Lanczos filter (support 3, weights computed as it computes them and rounded to the nearest 8-bit level), a
# triangular dither of +-1 level is added (the smooth wallpapers band at 8 bits otherwise), and the result is written as a 24-bit
# uncompressed bottom-up BMP with no dates, resolution or colour profile. The dither's noise is mulberry32 seeded from the FNV-1a hash of
# "afterglow-dusk-dark-smooth-bmp" xor 2026, as the Node script seeds it, so the picture is the same every time.
# It writes afterglow-dusk-dark-smooth-1024x768.bmp. Needs rsvg-convert, Pillow and numpy.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import io
import math
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.join(HERE, "..", "..", "assets", "wallpapers", "afterglow-dusk-dark-smooth.svg")
NAME = "afterglow-dusk-dark-smooth-1024x768.bmp"
FULL = (3840, 2160)
BMP = (1024, 768)
CROP_X, CROP_WIDTH = 480, 2880  # the centre 4:3 of the canvas
DITHER = 1  # levels either way
SEED = 2026
KEY = "afterglow-dusk-dark-smooth-bmp"
SUPPORT = 3.0  # Lanczos


def rasterise():
	"""The master at full size as 8-bit RGB. Fails when any pixel is see-through: a BMP has nothing to blend it with."""
	try:
		result = subprocess.run(
			["rsvg-convert", "--format", "png", "--width", str(FULL[0]), "--height", str(FULL[1]), MASTER], check=True, stdout=subprocess.PIPE
		)
	except FileNotFoundError:
		sys.exit("render.py: rsvg-convert is required (the librsvg2-bin package)")
	image = Image.open(io.BytesIO(result.stdout)).convert("RGBA")
	if image.getchannel("A").getextrema() != (255, 255):
		sys.exit("render.py: the wallpaper master has transparent pixels, and a BMP cannot")
	return image.convert("RGB")


def sinc(x):
	out = np.ones_like(x)
	nonzero = x != 0
	out[nonzero] = np.sin(math.pi * x[nonzero]) / (math.pi * x[nonzero])
	return out


def weights(count_in, count_out):
	"""The resize matrix for one axis: each output sample is a Lanczos-weighted sum of the input samples, the weights adding to one."""
	factor = count_out / count_in
	scale = max(1 / factor, 1.0)
	reach = scale * SUPPORT
	matrix = np.zeros((count_out, count_in))
	for x in range(count_out):
		centre = (x + 0.5) / factor
		start = int(max(centre - reach + 0.5, 0))
		stop = int(min(centre + reach + 0.5, count_in))
		distance = np.abs((np.arange(start, stop) - centre + 0.5) / scale)
		weight = np.where(distance < SUPPORT, sinc(distance) * sinc(distance / SUPPORT), 0.0)
		matrix[x, start:stop] = weight / weight.sum()
	return matrix


def resize(pixels):
	"""Scale the cropped float image to 1024 x 768, across and then down, and round to 8-bit levels."""
	across = np.tensordot(weights(pixels.shape[1], BMP[0]), pixels, axes=([1], [1])).transpose(1, 0, 2)
	down = np.tensordot(weights(pixels.shape[0], BMP[1]), across, axes=([1], [0]))
	return np.clip(np.floor(down + 0.5), 0, 255).astype(np.uint8)


def fnv(text):
	"""The 32-bit FNV-1a hash of the text's UTF-16 code units, as a signed 32-bit number like JavaScript's."""
	h = 2166136261
	for unit in text.encode("utf-16-le")[::2]:
		h = ((h ^ unit) * 16777619) & 0xFFFFFFFF
	return h


def noise(count):
	"""`count` pairs of mulberry32 draws, summed: the n-th draw has state seed + n * 0x6d2b79f5, so the whole sequence is one array."""
	step = np.uint64(0x6D2B79F5)
	start = np.uint64((fnv(KEY) ^ SEED) & 0xFFFFFFFF)
	n = np.arange(1, 2 * count + 1, dtype=np.uint64)
	a = ((start + n * step) & np.uint64(0xFFFFFFFF)).astype(np.uint32)
	with np.errstate(over="ignore"):
		t = (a ^ (a >> np.uint32(15))) * (a | np.uint32(1))
		t = (t + (t ^ (t >> np.uint32(7))) * (t | np.uint32(61))) ^ t
		t = t ^ (t >> np.uint32(14))
	draws = t.astype(np.float64) / 4294967296
	return draws[0::2] + draws[1::2] - 1


def dither(rgb):
	flat = rgb.reshape(-1).astype(np.float64)
	return np.clip(np.floor(flat + noise(flat.size) * DITHER + 0.5), 0, 255).astype(np.uint8).reshape(rgb.shape)


def bmp24(rgb):
	"""A 24-bit BI_RGB BMP, rows bottom-up and padded to four bytes, with a zeroed pixel density and no colour table."""
	height, width, _ = rgb.shape
	rows = rgb[::-1, :, ::-1].reshape(height, width * 3)
	pad = np.zeros((height, -width * 3 % 4), dtype=np.uint8)
	data = np.concatenate([rows, pad], axis=1).tobytes()
	header = struct.pack("<2sIHHI", b"BM", 14 + 40 + len(data), 0, 0, 14 + 40)
	info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, len(data), 0, 0, 0, 0)
	return header + info + data


def render(out_dir):
	os.makedirs(out_dir, exist_ok=True)
	full = rasterise()
	cropped = np.asarray(full.crop((CROP_X, 0, CROP_X + CROP_WIDTH, FULL[1]))).astype(np.float64)
	picture = dither(resize(cropped))
	with open(os.path.join(out_dir, NAME), "wb") as f:
		f.write(bmp24(picture))


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	render(sys.argv[1])
