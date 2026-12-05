#!/usr/bin/env python3
# Write the review contact sheet of an icon sweep wave: each new icon at 48, 32 and 16 px on Dusk and on cream, the 16 px frame at 4x, and the
# stock icon it replaces at its best 32 px frame, read from a ReactOS checkout at run time (nothing stock is kept in this repository).
# Usage: sweep-sheet.py --render RENDER_DIR --batch BATCH.json [--reactos CHECKOUT] [--title TEXT] OUT.png
#
# RENDER_DIR is render.py's output folder (it holds png/ID-SIZE.png). BATCH.json is a list of rows, each {"id": "setup", "label": "Setup",
# "slot": "reactos.exe 3000", "stock": "base/setup/reactos/res/setup.ico", "note": "new" | "reuse"}: `stock` is the file in the checkout (omit it
# for art with no stock picture), `note` marks the art as drawn for this wave ("new", the default) or as an existing master mapped to more
# slots ("reuse"). Needs Pillow and DejaVu Sans.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BG, CELL = (12, 12, 16, 255), (20, 22, 29, 255)
DUSK, CREAM = (9, 14, 42, 255), (212, 208, 200, 255)
TEXT, GOLD, SUB = (224, 224, 224, 255), (255, 208, 142, 255), (180, 191, 206, 255)
FONTS = ["/usr/share/fonts/TTF/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
CARD_W, CARD_H, COLUMNS = 590, 92, 3


def font(size):
	for path in FONTS:
		if os.path.exists(path):
			return ImageFont.truetype(path, size)
	return ImageFont.load_default()


def stock_frame(root, path, size=32):
	"""The stock file's best frame at `size`, or None when the file is not there or will not open."""
	try:
		image = Image.open(os.path.join(root, path))
		entries = getattr(image, "ico", None)
		if entries is None:
			return image.convert("RGBA").resize((size, size))
		wanted = [e for e in entries.entry if e.width == size]
		best = max(wanted or entries.entry, key=lambda e: (e.width == size, e.bpp, e.width))
		frame = entries.getimage((best.width, best.height), best.bpp).convert("RGBA")
		if frame.width < size:  # a 16 px only icon is shown as it is, centred
			canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
			canvas.alpha_composite(frame, ((size - frame.width) // 2, (size - frame.height) // 2))
			return canvas
		return frame if frame.size == (size, size) else frame.resize((size, size), Image.LANCZOS)
	except (OSError, ValueError, KeyError):
		return None


def wrap(draw, text, face, width):
	lines, line = [], ""
	for word in text.split():
		trial = (line + " " + word).strip()
		if draw.textlength(trial, font=face) > width and line:
			lines.append(line)
			line = word
		else:
			line = trial
	return lines + ([line] if line else [])


def frame(render, icon, size):
	return Image.open(os.path.join(render, "png", "%s-%d.png" % (icon, size))).convert("RGBA")


def card(sheet, draw, x, y, row, render, reactos, small, tiny):
	draw.rounded_rectangle((x, y, x + CARD_W - 12, y + CARD_H - 8), 6, fill=CELL)
	reuse = row.get("note") == "reuse"
	draw.text((x + 8, y + 6), row["label"], font=small, fill=SUB if reuse else GOLD)
	draw.text((x + 8, y + 24), ("reuses " if reuse else "") + row["id"], font=tiny, fill=SUB)
	for line, text in enumerate(wrap(draw, row.get("slot", ""), tiny, 170)[:3]):
		draw.text((x + 8, y + 40 + line * 12), text, font=tiny, fill=SUB)
	left = x + 190
	draw.rectangle((left, y + 8, left + 44, y + 52), fill=CREAM)
	if row.get("stock") and reactos:
		image = stock_frame(reactos, row["stock"])
		if image is not None:
			sheet.alpha_composite(image, (left + 6, y + 14))
		else:
			draw.text((left + 6, y + 20), "n/a", font=tiny, fill=(120, 40, 60, 255))
	else:
		draw.text((left + 5, y + 20), "none", font=tiny, fill=(90, 90, 90, 255))
	draw.text((left, y + 56), "stock", font=tiny, fill=SUB)
	left += 52
	for ground in (DUSK, CREAM):
		draw.rectangle((left, y + 8, left + 110, y + 62), fill=ground)
		px = left + 4
		for size in (48, 32, 16):
			sheet.alpha_composite(frame(render, row["id"], size), (px, y + 12 + 48 - size))
			px += size + 4
		left += 116
	sixteen = frame(render, row["id"], 16).resize((64, 64), Image.NEAREST)
	draw.rectangle((left, y + 4, left + 68, y + 72), fill=CREAM)
	sheet.alpha_composite(sixteen, (left + 2, y + 6))


def main():
	parser = argparse.ArgumentParser(description="Write the review contact sheet of an icon sweep wave")
	parser.add_argument("--render", required=True, help="render.py's output folder")
	parser.add_argument("--batch", required=True, help="the JSON list of rows")
	parser.add_argument("--reactos", help="a ReactOS checkout, for the stock pictures")
	parser.add_argument("--title", default="Icon sweep")
	parser.add_argument("out")
	args = parser.parse_args()
	rows = json.load(open(args.batch))
	big, small, tiny = font(18), font(12), font(10)
	rows_needed = -(-len(rows) // COLUMNS)
	width, height = 24 + COLUMNS * CARD_W, 84 + rows_needed * CARD_H + 16
	sheet = Image.new("RGBA", (width, height), BG)
	draw = ImageDraw.Draw(sheet)
	new = sum(1 for r in rows if r.get("note") != "reuse")
	draw.text((16, 12), "%s: %d icons, %d drawn, %d reuse a master" % (args.title, len(rows), new, len(rows) - new), font=big, fill=GOLD)
	draw.text((16, 40), "Each card: stock at its best 32 px frame on cream, then the Afterglow icon at 48, 32 and 16 px on Dusk and on cream, then the 16 px frame at 4x.",
		font=small, fill=SUB)
	draw.text((16, 58), "Gold titles are new drawings, grey titles are existing masters mapped to more slots.", font=small, fill=SUB)
	for index, row in enumerate(rows):
		card(sheet, draw, 12 + (index % COLUMNS) * CARD_W, 84 + (index // COLUMNS) * CARD_H, row, args.render, args.reactos, small, tiny)
	sheet.convert("RGB").save(args.out)
	print("wrote", args.out, sheet.size)


if __name__ == "__main__":
	sys.exit(main())
