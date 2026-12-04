#!/usr/bin/env python3
# Write the Afterglow pointer set to a folder: the entry point the ReactOS fork's art sync runs (python3 -I render.py OUT_DIR).
# Usage: render.py OUT_DIR
#
# The pointers are drawn procedurally by gen-cursors.py, which this runs with the same output folder, so the 16 files are the ones
# SHA256SUMS records: fourteen 32 x 32 ARGB .cur files (afterglow-arrow, -busy, -cross, -hand, -help, -ibeam, -move, -no, -size-nesw,
# -size-ns, -size-nwse, -size-we, -up and -working) and the two 8-frame .ani files (afterglow-busy.ani and afterglow-working.ani).
# Each file is a whole cursor, so a tool that copies it over a ReactOS cursor resource names it as it likes. The user32 resources are:
#
#   ocr_normal.cur       afterglow-arrow.cur       ocr_sizeall.cur      afterglow-move.cur
#   ocr_ibeam.cur        afterglow-ibeam.cur       ocr_no.cur           afterglow-no.cur
#   ocr_wait.cur         afterglow-busy.cur        ocr_appstarting.cur  afterglow-working.cur
#   ocr_cross.cur        afterglow-cross.cur       ocr_help.cur         afterglow-help.cur
#   ocr_up.cur           afterglow-up.cur          ocr_hand.cur         afterglow-hand.cur
#   ocr_sizenwse.cur     afterglow-size-nwse.cur   ocr_sizenesw.cur     afterglow-size-nesw.cur
#   ocr_sizewe.cur       afterglow-size-we.cur     ocr_sizens.cur       afterglow-size-ns.cur
#
# ocr_pen.cur, ocr_icon.cur, ocr_size.cur, ocr_cdautostart.cur and ocr_dragobject.cur have no Afterglow pointer. The .cur slots take
# the static busy and working pointers; the .ani files are for systems that play animated pointers. Needs Python 3 with numpy and
# Pillow (13.0.0 for the recorded hashes).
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
	sys.argv = ["gen-cursors.py", out_dir]
	generator.main()


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	render(sys.argv[1])
