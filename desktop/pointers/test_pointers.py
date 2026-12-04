# Check that the three pointer sets are one drawing in three forms: same shapes, hot spots and alpha masks, only the colours differ.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Afterglow Outline must be Afterglow's pointers recoloured (white with a black edge) and nothing else, so every pointer's alpha channel
# and hot spot are asserted equal between the two, frame by frame for the animated ones. Afterglow Large is the same drawing at 1.5 times
# the size: its canvas is 48 x 48, each hot spot is the standard one scaled and rounded, and its silhouette is 1.5 times as large.
# Run with: python3 -m unittest discover -s desktop/pointers -p 'test_pointers.py'
import importlib.util
import math
import os
import sys
import unittest

import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("gen_cursors", os.path.join(HERE, "gen-cursors.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

STANDARD = {"arrow", "busy", "cross", "hand", "help", "ibeam", "move", "no", "size-nesw", "size-ns", "size-nwse", "size-we", "up", "working"}
OTHER = {
	"pen", "icon", "autostart", "drag-move", "drag-copy", "drag-link", "move-button", "divider", "divider-open", "arrow-reverse",
	"paint-pencil", "paint-airbrush", "paint-fill", "paint-picker", "zoom", "grab",
}
SETS = {name: gen.draw_set(name) for name in ("afterglow", "outline", "large")}


def box(alpha):
	"""The bounding box (left, top, right, bottom) of the non-transparent pixels."""
	ys, xs = np.nonzero(alpha)
	return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


class PointerSets(unittest.TestCase):
	def test_every_set_has_every_pointer(self):
		for name, (images, animated) in SETS.items():
			self.assertEqual(set(images), STANDARD | OTHER, name)
			self.assertEqual(set(animated), {"busy", "working"}, name)
			for frames, _ in animated.values():
				self.assertEqual(len(frames), 8)

	def test_outline_has_the_alpha_masks_and_hot_spots_of_afterglow(self):
		afterglow, outline = SETS["afterglow"][0], SETS["outline"][0]
		for name in afterglow:
			a, a_hot = afterglow[name]
			o, o_hot = outline[name]
			self.assertEqual(a.shape, (32, 32, 4), name)
			self.assertEqual(o.shape, a.shape, name)
			self.assertEqual(a_hot, o_hot, f"{name}: hot spot")
			self.assertTrue(np.array_equal(a[..., 3], o[..., 3]), f"{name}: alpha mask")

	def test_outline_frames_of_the_animated_pointers_match_too(self):
		for name in ("busy", "working"):
			a_frames, a_hot = SETS["afterglow"][1][name]
			o_frames, o_hot = SETS["outline"][1][name]
			self.assertEqual(a_hot, o_hot)
			for index, (a, o) in enumerate(zip(a_frames, o_frames)):
				self.assertTrue(np.array_equal(a[..., 3], o[..., 3]), f"{name} frame {index}: alpha mask")

	def test_outline_has_no_colour_and_differs_from_afterglow(self):
		afterglow, outline = SETS["afterglow"][0], SETS["outline"][0]
		for name, (pixels, _) in outline.items():
			seen = pixels[pixels[..., 3] > 0][:, :3].astype(int)
			self.assertTrue((seen[:, 0] == seen[:, 1]).all() and (seen[:, 1] == seen[:, 2]).all(), f"{name}: a coloured pixel")
			self.assertFalse(np.array_equal(pixels, afterglow[name][0]), f"{name}: not recoloured")
			# white fill and a dark edge: the lightest and the darkest pixels of the body
			self.assertGreaterEqual(seen.max(), 250, name)
			self.assertLessEqual(seen.min(), 40, name)

	def test_large_is_the_same_drawing_one_and_a_half_times_the_size(self):
		afterglow, large = SETS["afterglow"][0], SETS["large"][0]
		for name in afterglow:
			a, a_hot = afterglow[name]
			big, big_hot = large[name]
			self.assertEqual(big.shape, (48, 48, 4), name)
			self.assertEqual(big_hot, tuple(int(math.floor(v * 1.5 + 0.5)) for v in a_hot), f"{name}: hot spot")
			a_box, big_box = box(a[..., 3]), box(big[..., 3])
			for small, large_edge in zip(a_box, big_box):
				self.assertLessEqual(abs(small * 1.5 - large_edge), 2.0, f"{name}: silhouette {a_box} against {big_box}")

	def test_the_standard_pointers_keep_their_recorded_bytes(self):
		# the 14 standard pointers are what SHA256SUMS recorded before the other sets existed: drawing the other sets leaves them alone
		import hashlib

		sums = {}
		with open(os.path.join(HERE, "SHA256SUMS"), encoding="utf-8") as handle:
			for line in handle:
				digest, name = line.split(None, 1)
				sums[name.strip()] = digest
		images, _ = SETS["afterglow"]
		gen.use_variant("afterglow")
		for name in STANDARD - {"busy", "working"}:
			pixels, hotspot = images[name]
			self.assertEqual(hashlib.sha256(gen.cur_file(pixels, hotspot)).hexdigest(), sums[f"afterglow-{name}.cur"], name)


if __name__ == "__main__":
	unittest.main()
