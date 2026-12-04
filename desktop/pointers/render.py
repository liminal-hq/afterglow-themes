#!/usr/bin/env python3
# Write the Afterglow pointer sets to a folder: the entry point the ReactOS fork's art sync runs (python3 -I render.py OUT_DIR).
# Usage: render.py OUT_DIR
#
# The pointers are drawn procedurally by gen-cursors.py (`--variant all`), so the files are the ones SHA256SUMS records, in three sets:
#
#   OUT_DIR/afterglow-NAME.cur          the Afterglow set: navy, gold and rose, 32 x 32 (the default, built into the user32 resources)
#   OUT_DIR/outline/afterglow-outline-NAME.cur   the same shapes, hot spots and alpha masks in white with a black edge, and no colour
#   OUT_DIR/large/afterglow-large-NAME.cur       the same drawing at 1.5 times the size on a 48 x 48 canvas (the accessibility set)
#
# Each set has 30 .cur files and two 8-frame .ani files (busy and working). The 14 pointers of the standard slots are arrow, busy, cross,
# hand, help, ibeam, move, no, size-nesw, size-ns, size-nwse, size-we, up and working. The 16 more are for the slots ReactOS still draws
# from its own files: pen, icon, autostart, drag-move, drag-copy, drag-link, move-button, divider, divider-open, arrow-reverse,
# paint-pencil, paint-airbrush, paint-fill, paint-picker, zoom and grab. Each file is a whole cursor, so a tool that copies it over a
# ReactOS cursor resource names it as it likes. The slots, and the files that take them:
#
#   user32      ocr_normal.cur  arrow          ocr_sizeall.cur  move           ocr_ibeam.cur   ibeam        ocr_no.cur       no
#               ocr_wait.cur    busy           ocr_appstarting  working        ocr_cross.cur   cross        ocr_help.cur     help
#               ocr_up.cur      up             ocr_hand.cur     hand           ocr_sizenwse    size-nwse    ocr_sizenesw     size-nesw
#               ocr_sizewe.cur  size-we        ocr_sizens.cur   size-ns        ocr_pen.cur     pen          ocr_icon.cur     icon
#               ocr_size.cur    move           ocr_cdautostart  autostart      (ocr_dragobject.cur is in no resource file)
#   ole32       drag_move.cur   drag-move      drag_copy.cur    drag-copy      drag_link.cur   drag-link    nodrop.cur       no
#   comctl32    idc_copy.cur    drag-copy      idc_movebutton   move-button    idc_divider     divider      idc_divideropen  divider-open
#   riched20    ocr_reverse.cur arrow-reverse
#   mspaint     pen.cur         paint-pencil   airbrush.cur     paint-airbrush fill.cur        paint-fill   color.cur        paint-picker
#               zoom.cur        zoom           handdrag.cur     grab
#   wordpad     zoom.cur        zoom           shimgvw          handdrag.cur   grab
#
# The .cur slots take the static busy and working pointers; the .ani files are for systems that play animated pointers. Needs Python 3
# with numpy and Pillow (13.0.0 for the recorded hashes).
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def render(out_dir):
	"""gen-cursors.py has a hyphen in its name, so it is loaded by path, and run as its own command line would."""
	spec = importlib.util.spec_from_file_location("gen_cursors", os.path.join(HERE, "gen-cursors.py"))
	generator = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(generator)
	sys.argv = ["gen-cursors.py", out_dir, "--variant", "all"]
	generator.main()


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	render(sys.argv[1])
