#!/usr/bin/env python3
# Afterglow icons, icon sweep, wave C: Setup, the system pictures and the small leftovers (Explorer's tray and mail, the Add or Remove Programs
# and network pictures, the DOS mark).
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. Most slots of this wave show an
# object set E already draws (a hard disk, a date, the error disc), and are one more `also` row in map.json; only what has no master is drawn here.
# An icon that is an existing master plus a badge (the printer with a problem, the network connection with an error) is built from that
# master, so the pair cannot drift. Deterministic: no randomness, no clock, no environment input.
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()
PACK.new_groups.append(("Setup and system", "Programs"))
SETUP = "Setup and system"


@PACK.icon("othersystem", "Other operating system", SETUP, "bare", "body")
def draw_othersystem(p):
	"""Setup's boot menu entry for another system: a monitor showing a plain window, with no flag and no mark."""
	p.shadow(12, 36, 41.5, K.SHADOW["body"])
	p.face(K.RR(19.5, 31, 9, 7, 1.5), K.G["back"], band=False)
	p.face(K.RR(12, 37, 24, 4.5, 2.2), K.G["back"])
	p.face(K.RR(6, 6, 36, 27, 3.5), K.G["front"])
	p.fill(K.RR(10, 10, 28, 19, 1.5), K.PAPER[900])
	p.fill(K.poly([(10, 10, 1.5), (38, 10, 1.5), (38, 15.5, 0.01), (10, 15.5, 0.01)]), K.SKY4)
	K.bars(p, 13, 19.5, [16, 12], 4.2, 2)


@PACK.icon("partition", "Disk partition", SETUP, "bare", "body")
def draw_partition(p):
	"""Setup's partition picture: the disk as a platter, one slice of it set apart in gold."""
	p.shadow(8, 40, 42, K.SHADOW["body"])
	p.face(K.circ(24, 23, 17.5), K.G["back"])
	p.face("M24 23 L24 5.5 A17.5 17.5 0 0 1 41.5 23 Z", K.G["gold"])
	p.fill(K.circ(24, 23, 3.6), K.SKY1)
	p.fill(K.circ(24, 23, 1.4), K.VOIDN[400])


@PACK.icon("ownercard", "Name and organization", SETUP, "bare", "body")
def draw_ownercard(p):
	"""Setup's name and organization page: a card with a portrait and two lines."""
	p.shadow(6, 42, 38, K.SHADOW["body"])
	p.face(K.RR(5, 10, 38, 27, 3.5), K.G["paper"])
	p.face(K.circ(15.5, 20, 4.2), K.G["gold"], band=False)
	p.face("M8.5 32.5 C8.5 26.5 22.5 26.5 22.5 32.5 V33.5 H8.5 Z", K.G["gold"], band=False)
	K.bars(p, 26, 16, [12, 9], 5.5, 2.6)
	K.bars(p, 26, 27.5, [11], 5, 2.4, K.LINE)


@PACK.icon("computername", "Computer name", SETUP, "bare", "body")
def draw_computername(p):
	"""Setup's computer name page: the computer, and a name tag hanging on it."""
	p.shadow(6, 42, 41, K.SHADOW["body"])
	p.face(K.RR(26, 7, 13, 30, 2.8), K.G["back"])
	p.fill(K.RR(28.5, 12, 8, 2, 1), K.VOIDN[400])
	p.face(K.RR(5, 9, 24, 21, 3), K.G["front"])
	p.sky(K.RR(8, 12, 18, 15, 1.5))
	p.fill("M11 27 a6 6 0 0 1 12 0 Z", K.ORANGE[200])
	p.face(K.RR(4, 34, 38, 9, 3), K.G["paper"])
	K.bars(p, 8, 37.4, [20], 5, 2.2)
	p.face(K.circ(37, 38.5, 2.4), K.G["gold"], band=False)


PACK.composed("printer-problem", "Printer with a problem", "Devices", "printer", K.badge_over("bang", 36, 36, 8, "rose"))
PACK.composed("lanerror", "Network connection (error)", "Dialog pictures", "lan", K.badge_over("bang", 36.5, 35.5, 7.5, "rose"))
PACK.composed("brokenimage", "Picture that cannot be shown", "File types", "image", K.badge_over("cross", 33, 33, 8, "rose"))


def gear_badge(p):
	K.badge(p, 36, 35.5, 7.8, "gold")
	K.gear(p, 36, 35.5, 5.2, 3.9, 1.7, "paper")


PACK.composed("netsetup", "Network setup", "Dialog pictures", "lan", gear_badge)


def subvolume_mark(p):
	K.badge(p, 35.5, 36, 8, "violet")
	for size, tone in ((5.4, K.GLYPH), (2.8, K.GLYPH)):
		p.line("M%s %s h%s v%s h%s Z" % (K._n(35.5 - size), K._n(36 - size), K._n(2 * size), K._n(2 * size), K._n(-2 * size)), tone, 1.1)


PACK.composed("subvolume", "Subvolume", "Drives and folders", "folder", subvolume_mark)


@PACK.icon("chevron-left", "Show fewer tray icons", "Toolbar glyphs", "bare", "lift")
def draw_chevron_left(p):
	p.line("M31 10 L16 24 L31 38", K.PAPER[900], 6, K.G["front"])


@PACK.icon("chevron-right", "Show more tray icons", "Toolbar glyphs", "bare", "lift")
def draw_chevron_right(p):
	p.line("M17 10 L32 24 L17 38", K.PAPER[900], 6, K.G["front"])


@PACK.icon("mail", "Mail", "Desktop and shell", "bare", "body")
def draw_mail(p):
	p.shadow(5, 43, 38, K.SHADOW["body"])
	p.face(K.RR(5, 11, 38, 26, 3.5), K.G["paper"])
	p.line("M8 15 L24 27.5 L40 15", K.INDIGO[400], 2.6)
	p.face(K.circ(24, 27.5, 3.2), K.G["gold"], band=False)


@PACK.icon("download", "Download", "Toolbar glyphs", "bare", "lift")
def draw_download(p):
	p.shadow(6, 42, 43, K.SHADOW["lift"])
	p.face(K.poly([(19, 5, 2), (29, 5, 2), (29, 19, 0.6), (37, 19, 1.4), (24, 33, 1.6), (11, 19, 1.4), (19, 19, 0.6)]), K.G["gold"])
	p.face(K.RR(7, 36, 34, 6, 3), K.G["front"])


@PACK.icon("dragarrow", "Drag target", "Toolbar glyphs", "bare", "lift")
def draw_dragarrow(p):
	p.shadow(6, 42, 38, K.SHADOW["lift"])
	p.face(K.poly([(6, 18, 1.6), (26, 18, 0.6), (26, 8, 1.6), (43, 24, 2), (26, 40, 1.6), (26, 30, 0.6), (6, 30, 1.6)]), K.G["gold"])


@PACK.icon("dos-mark", "MS-DOS prompt", "Programs", "tile", "tile")
def draw_dosmark(p):
	"""The mark for the DOS windows and the DOS program list: a console with a gold prompt and a block cursor, no logo."""
	p.face(K.RR(8, 11, 32, 26, 3), K.G["front"])
	p.fill(K.RR(10.5, 15.5, 27, 19, 1.5), K.DARK)
	p.line("M14 20 L19 23.5 L14 27", K.ORANGE[200], 2.6)
	p.fill(K.RR(22, 25.8, 6.5, 2.8, 0.6), K.ORANGE[200])
	p.fill(K.RR(25.5, 19.5, 8, 1.8, 0.9), K.PAPER[900])


# 16 px, hand placed: the DOS mark's console on the plate, a gold prompt, a block cursor and one line of text
_dos = K.compose([K.rect16(2, 3, 13, 12, "m", True), K.flat(K.rect16(3, 5, 12, 11, "8")), K.flat(K.blk(4, 6, ["2.", ".2", "2."])), K.flat(K.blk(7, 9, ["222"])),
	K.flat(K.blk(7, 6, ["444"]))], K.plate16())
PACK.frame16("dos-mark", _dos)


def register(gen):
	"""Add wave C's icons to gen_e.py's inventory."""
	PACK.register(gen)
