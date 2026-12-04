#!/usr/bin/env python3
# Render the twenty Afterglow wallpapers to the 1024 x 768 24-bit BMPs ReactOS and other 4:3 desktops load.
# Usage: render.py OUT_DIR [SCENE ...]
#
# The same pipeline as scripts/render-wallpapers.mjs makes for the BMPs, and the same bytes, with no ImageMagick and no Node: rsvg-convert
# draws each assets/wallpapers/afterglow-<palette>-<mode>-<style>.svg at its full size (3840 x 2160), the centre 4:3 crop (x 480 to 3360) is
# scaled to 1024 x 768 with ImageMagick's Lanczos filter (support 3, weights computed as it computes them and rounded to the nearest 8-bit
# level), a triangular dither of +-1 level is added to the smooth scenes (they band at 8 bits otherwise; the stepped ones are flat bands on
# purpose and are not dithered), and the result is written as a 24-bit uncompressed bottom-up BMP with no dates, resolution or colour
# profile. The dither's noise is mulberry32 seeded from the FNV-1a hash of "afterglow-<scene>-bmp" xor 2026, as the Node script seeds it
# ("afterglow-dusk-dark-smooth-bmp" for the Dusk dark smooth scene), so each picture is the same every time.
# The scenes are the five palettes (Dusk, Ember, Aurora, Graphite, Indigo) in dark and light, smooth and stepped. Each file is named as
# a person sees it in Display Properties: the palette, then "Light" for the light mode and "Stepped" for the stepped style, so
# "Dusk.bmp", "Dusk Light.bmp", "Dusk Stepped.bmp" and "Dusk Light Stepped.bmp". Name SCENEs (such as dusk-dark-smooth) to write only
# those. Needs rsvg-convert, Pillow and numpy.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import functools
import io
import math
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MASTERS = os.path.join(HERE, "..", "..", "assets", "wallpapers")
PALETTES = ("dusk", "ember", "aurora", "graphite", "indigo")
SCENES = tuple(f"{palette}-{mode}-{style}" for palette in PALETTES for mode in ("dark", "light") for style in ("smooth", "stepped"))
FULL = (3840, 2160)
BMP = (1024, 768)
CROP_X, CROP_WIDTH = 480, 2880  # the centre 4:3 of the canvas
DITHER = 1  # levels either way
SEED = 2026
SUPPORT = 3.0  # Lanczos


def friendly_name(scene):
	"""The name in Display Properties: `dusk-dark-smooth` is "Dusk", `dusk-light-smooth` "Dusk Light", `dusk-dark-stepped` "Dusk Stepped"
	and `dusk-light-stepped` "Dusk Light Stepped"."""
	palette, mode, style = scene.split("-")
	parts = [palette.capitalize()]
	if mode == "light":
		parts.append("Light")
	if style == "stepped":
		parts.append("Stepped")
	return " ".join(parts)


def rasterise(scene):
	"""The scene's master at full size as 8-bit RGB. Fails when any pixel is see-through: a BMP has nothing to blend it with."""
	try:
		result = subprocess.run(
			["rsvg-convert", "--format", "png", "--width", str(FULL[0]), "--height", str(FULL[1]), os.path.join(MASTERS, f"afterglow-{scene}.svg")], check=True, stdout=subprocess.PIPE
		)
	except FileNotFoundError:
		sys.exit("render.py: rsvg-convert is required (the librsvg2-bin package)")
	image = Image.open(io.BytesIO(result.stdout)).convert("RGBA")
	if image.getchannel("A").getextrema() != (255, 255):
		sys.exit(f"render.py: the {scene} master has transparent pixels, and a BMP cannot")
	return image.convert("RGB")


def sinc(x):
	out = np.ones_like(x)
	nonzero = x != 0
	out[nonzero] = np.sin(math.pi * x[nonzero]) / (math.pi * x[nonzero])
	return out


@functools.lru_cache(maxsize=None)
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
	"""Scale the cropped image to 1024 x 768 and round to 8-bit levels, step for step as ImageMagick's Q16 build does it. The image is held as
	single-precision floats on the 16-bit scale (levels x 257), each pass is summed in double precision and stored back as a single, and,
	because the two axes cost the same, the vertical pass runs first. Rounding in the same places keeps the result equal to the Node script's
	for every scene, not only for the ones whose values never fall near a half level."""
	single = np.float32
	start = (pixels * 257.0).astype(single)
	down = np.tensordot(weights(pixels.shape[0], BMP[1]), start.astype(np.float64), axes=([1], [0])).astype(single)
	across = np.tensordot(weights(pixels.shape[1], BMP[0]), down.astype(np.float64), axes=([1], [1])).transpose(1, 0, 2).astype(single)
	return np.clip(np.floor(across.astype(np.float64) / 257.0 + 0.5), 0, 255).astype(np.uint8)


def fnv(text):
	"""The 32-bit FNV-1a hash of the text's UTF-16 code units, as a signed 32-bit number like JavaScript's."""
	h = 2166136261
	for unit in text.encode("utf-16-le")[::2]:
		h = ((h ^ unit) * 16777619) & 0xFFFFFFFF
	return h


def noise(count, key):
	"""`count` pairs of mulberry32 draws, summed: the n-th draw has state seed + n * 0x6d2b79f5, so the whole sequence is one array."""
	step = np.uint64(0x6D2B79F5)
	start = np.uint64((fnv(key) ^ SEED) & 0xFFFFFFFF)
	n = np.arange(1, 2 * count + 1, dtype=np.uint64)
	a = ((start + n * step) & np.uint64(0xFFFFFFFF)).astype(np.uint32)
	with np.errstate(over="ignore"):
		t = (a ^ (a >> np.uint32(15))) * (a | np.uint32(1))
		t = (t + (t ^ (t >> np.uint32(7))) * (t | np.uint32(61))) ^ t
		t = t ^ (t >> np.uint32(14))
	draws = t.astype(np.float64) / 4294967296
	return draws[0::2] + draws[1::2] - 1


def dither(rgb, key):
	flat = rgb.reshape(-1).astype(np.float64)
	return np.clip(np.floor(flat + noise(flat.size, key) * DITHER + 0.5), 0, 255).astype(np.uint8).reshape(rgb.shape)


def bmp24(rgb):
	"""A 24-bit BI_RGB BMP, rows bottom-up and padded to four bytes, with a zeroed pixel density and no colour table."""
	height, width, _ = rgb.shape
	rows = rgb[::-1, :, ::-1].reshape(height, width * 3)
	pad = np.zeros((height, -width * 3 % 4), dtype=np.uint8)
	data = np.concatenate([rows, pad], axis=1).tobytes()
	header = struct.pack("<2sIHHI", b"BM", 14 + 40 + len(data), 0, 0, 14 + 40)
	info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, len(data), 0, 0, 0, 0)
	return header + info + data


def render_scene(out_dir, scene):
	full = rasterise(scene)
	cropped = np.asarray(full.crop((CROP_X, 0, CROP_X + CROP_WIDTH, FULL[1]))).astype(np.float64)
	picture = resize(cropped)
	if scene.endswith("-smooth"):
		picture = dither(picture, f"afterglow-{scene}-bmp")
	with open(os.path.join(out_dir, friendly_name(scene) + ".bmp"), "wb") as f:
		f.write(bmp24(picture))


def render(out_dir, scenes=SCENES):
	os.makedirs(out_dir, exist_ok=True)
	for scene in scenes:
		render_scene(out_dir, scene)


if __name__ == "__main__":
	if len(sys.argv) < 2:
		sys.exit("usage: render.py OUT_DIR [SCENE ...]")
	chosen = tuple(sys.argv[2:]) or SCENES
	unknown = [scene for scene in chosen if scene not in SCENES]
	if unknown:
		sys.exit(f"render.py: unknown scene {unknown[0]}; the scenes are {', '.join(SCENES)}")
	render(sys.argv[1], chosen)
