#!/usr/bin/env python3
# Afterglow icons, icon sweep, wave D: shell32, part one. Folder states and operations, file types and the tool and settings pictures.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. About 55 of shell32's slots
# are the same object as a master set E already draws (the second Recycle Bin, the fourth Control Panel, the floppy drives, the DVD drive), and
# are one more `also` row in map.json. The rest is one metaphor each: the object the slot is about, with the badge that says what happens to
# it. A badged icon is built from its base master (the folder is always the M1 folder, a document the set's document), so a pair cannot drift.
# Deterministic: no randomness, no clock, no environment input.
import importlib.util
import math
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()
PACK.new_groups.append(("File operations", "File types"))
OPS = "File operations"
B = K.badge_over

# ---- badged icons: a base master and the mark that says what happens to it ------------------------------------------------------------------------
PACK.composed("filecheck", "File, checked", "File types", "doc", B("check"))
PACK.composed("folder-wait", "Folder, working", "Drives and folders", "folder", B("clock", 35, 35, 8))
PACK.composed("folder-dialup", "Dial-up connections", "Drives and folders", "folder", B("phone", 35, 35, 8))
PACK.composed("folder-settings", "Settings folder", "Drives and folders", "folder", B("gear", 35, 35, 8))
PACK.composed("folder-web", "Web folder", "Drives and folders", "folder", B("globe", 35, 35, 8))
PACK.composed("folder-pointer", "Folder, go to", "Drives and folders", "folder", B("right", 35, 35, 8))
PACK.composed("network-newfolder", "New network place", "Drives and folders", "network", B("plus", 35, 35, 8))
PACK.composed("computer-locked", "Computer, locked", "Dialog pictures", "monitor", B("lock", 36, 33, 8.5))
PACK.composed("screencolors", "Screen colours", "Dialog pictures", "display", B("palette", 35, 35, 8.5))
PACK.composed("computertext", "Computer name", "Dialog pictures", "mycomputer", B("text", 35, 36, 8.5))

PACK.composed("copy-delete", "Copy, then delete", OPS, "copyclip", B("cross", 35, 35, 8, "rose"))
PACK.composed("folder-move", "Move folder", OPS, "folder", B("right", 35, 35, 8))
PACK.composed("folder-rename", "Rename folder", OPS, "folder", B("caret", 35, 35, 8))
PACK.composed("file-move", "Move file", OPS, "doc", B("right", 35, 35, 8))
PACK.composed("file-rename", "Rename file", OPS, "doc", B("caret", 35, 35, 8))
PACK.composed("openwith", "Open with", OPS, "doc", B("lens", 35, 35, 8))
PACK.composed("findcomputer", "Find a computer", OPS, "mycomputer", B("lens", 36, 36, 8))
PACK.composed("extprops", "Extended properties", OPS, "properties", B("plus", 36, 36, 8))
PACK.composed("viewsettings", "View settings", OPS, "views", B("gear", 36, 36, 8))
PACK.composed("backup", "Back up", OPS, "hdd", B("up", 36, 33, 8))
PACK.composed("chkdsk", "Check disk", OPS, "hdd", B("check", 36, 33, 8))
PACK.composed("defrag", "Defragment", OPS, "hdd", B("blocks", 36, 33, 8))


# ---- drawn here ---------------------------------------------------------------------------------------------------------------------------------
def wedge(cx, cy, r, a0, a1):
	"""A pie slice from angle a0 to a1 (degrees, clockwise from the top)."""
	def pt(a):
		return cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a))
	(x0, y0), (x1, y1) = pt(a0), pt(a1)
	return "M%s %s L%s %s A%s %s 0 %d 1 %s %s Z" % (K._n(cx), K._n(cy), K._n(x0), K._n(y0), K._n(r), K._n(r), 1 if a1 - a0 > 180 else 0, K._n(x1), K._n(y1))


@PACK.icon("chart", "Chart", "File types", "bare", "body", keyline=True)
def draw_chart(p):
	K.page(p)
	for x, h, m in ((13.5, 9, "gold"), (21, 16, "violet"), (28.5, 12, "gold")):
		p.face(K.RR(x, 37 - h, 6, h, 1.2), K.G[m], band=False)
	p.fill(K.RR(12, 37, 24, 1.6, 0.8), K.LINE)
	p.fill(K.RR(13.5, 11, 14, 2.4, 1.2), K.LINE)


@PACK.icon("piechart", "Pie chart", "File types", "bare", "body")
def draw_piechart(p):
	p.shadow(7, 41, 42, K.SHADOW["body"])
	p.face(K.circ(24, 23, 17.5), K.G["violet"])
	p.face(wedge(24, 23, 17.5, 0, 205), K.G["gold"])
	p.face(wedge(24, 23, 17.5, 205, 285), K.G["rose"])


@PACK.icon("contrast", "Light and dark", "Dialog pictures", "bare", "body")
def draw_contrast(p):
	p.shadow(7, 41, 41, K.SHADOW["body"])
	p.face(K.RR(8, 8, 32, 32, 5), K.G["front"])
	p.raw('<g clip-path="url(#%s)">' % p.clip(K.RR(8, 8, 32, 32, 5)))
	p.fill("M40 8 V40 H8 Z", K.DARK)
	p.raw("</g>")


@PACK.icon("tree", "Tree", "Dialog pictures", "bare", "body")
def draw_tree(p):
	p.shadow(6, 42, 42, K.SHADOW["body"])
	p.line("M24 15 V24 M13 33 V24 H35 V33", K.INDIGO[400], 2.4)
	p.face(K.RR(16, 6, 16, 10, 2.2), K.G["gold"])
	p.face(K.RR(6, 32, 14, 10, 2.2), K.G["front"])
	p.face(K.RR(28, 32, 14, 10, 2.2), K.G["front"])


@PACK.icon("ovl-share", "Overlay, shared", "Devices", "bare", "flat")
def draw_ovl_share(p):
	K.with_badge(p, "net", 35, 35, 9)


def register(gen):
	"""Add wave D's icons to gen_e.py's inventory."""
	PACK.register(gen)
