#!/usr/bin/env python3
# Afterglow icons, icon sweep, wave E: shell32, part two. Printers and fax, optical discs, storage and media devices, and the network and web pictures.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Not run on its own: gen_e.py loads every gen_sweep_*.py beside it and calls register() with its own namespace. One printer body serves the whole
# printer family and one disc the whole optical family, each with the badge that says what is different (a gold plus to add, a violet network
# mark, a paper page for a file, a rose record dot for a recordable disc); the devices people plug in or hold (player, camera, phone, memory
# cards, scanner, camcorder, server) are drawn once each in set E's materials. The printer has a hand-placed 16 px base, so its variants get
# a pixel badge over it as the hard disk's do. Deterministic: no randomness, no clock, no environment input.
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sweep_kit", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
PACK = K.Pack()
PACK.new_groups.append(("Printers and fax", "Devices"))
PACK.new_groups.append(("Discs and media", "Printers and fax"))
PACK.new_groups.append(("Network and web", "Discs and media"))
PRN, DISC, NET, DEV = "Printers and fax", "Discs and media", "Network and web", "Devices"
B = K.badge_over

# ---- the printer's 16 px base, hand placed: the paper standing in the feed, the body with its slot and gold light, the page coming out ------------
PACK.bases16["printer"] = K.compose([K.rect16(4, 1, 11, 5, "p"), K.rect16(1, 5, 14, 10, "n", True), K.flat(K.blk(3, 8, ["88888888"])), K.flat(K.blk(12, 7, ["2"])),
	K.rect16(4, 9, 11, 14, "p"), K.flat(K.blk(5, 11, ["1111"])), K.flat(K.blk(5, 13, ["11"]))])

# ---- the printer family ------------------------------------------------------------------------------------------------------------------------
PACK.composed("printer-add", "Add printer", PRN, "printer", B("plus", 36, 36, 8))
PACK.composed("printer-net", "Network printer", PRN, "printer", B("net", 36, 36, 8))
PACK.composed("printer-file", "Print to file", PRN, "printer", B("text", 36, 36, 8))
PACK.composed("printer-ok", "Printer, ready", PRN, "printer", B("check", 36, 36, 8))
PACK.composed("printer-pause", "Printer, paused", PRN, "printer", B("pause", 36, 36, 8))
PACK.composed("printer-play", "Printer, resumed", PRN, "printer", B("play", 36, 36, 8))
PACK.composed("printer-web", "Web printer", PRN, "printer", B("globe", 36, 36, 8))
PACK.composed("print-pictures", "Print pictures", PRN, "printer", B("palette", 36, 36, 8.5))
PACK.composed("fax", "Fax", PRN, "printer", B("phone", 36, 36, 8))
PACK.composed("fax-net", "Network fax", PRN, "fax", B("net", 38, 12, 7.5))

# ---- the optical family: one disc, the badge that says what happens to it ----------------------------------------------------------------------
PACK.composed("cd-audio", "Audio CD", DISC, "cd-disc", B("note", 35, 35, 8))
PACK.composed("cd-addmusic", "Add music to a CD", DISC, "cd-disc", B("plus", 35, 35, 8))
PACK.composed("cd-edit", "Edit a CD", DISC, "cd-disc", B("caret", 35, 35, 8))
PACK.composed("cd-erase", "Erase a CD", DISC, "cd-disc", B("minus", 35, 35, 8))
PACK.composed("cd-delete", "Delete from a CD", DISC, "cd-disc", B("cross", 35, 35, 8))
PACK.composed("cd-go", "Go to the CD", DISC, "cd-disc", B("right", 35, 35, 8))
PACK.composed("cd-r", "CD-R", DISC, "cd-disc", B("record", 35, 35, 8))
PACK.composed("cd-rw", "CD-RW", DISC, "cd-disc", B("cycle", 35, 35, 8))
PACK.composed("dvd-ram", "DVD-RAM", DISC, "cd-disc", B("blocks", 35, 35, 8, "violet"))
PACK.composed("dvd-r", "DVD-R", DISC, "cd-disc", B("record", 35, 35, 8, "violet"))
PACK.composed("dvd-rw", "DVD-RW", DISC, "cd-disc", B("cycle", 35, 35, 8, "violet"))
PACK.composed("drive-none", "No drive", DISC, "hdd", B("minus", 36, 33, 8, "rose"))

# ---- the network and web pictures --------------------------------------------------------------------------------------------------------------
PACK.composed("server-ok", "Server, ready", NET, "server", B("check", 36, 36, 8))
PACK.composed("computer-sync", "Synchronize the computer", NET, "mycomputer", B("cycle", 36, 36, 8))
PACK.composed("internet-move", "Move to the Internet", NET, "browser", B("up", 36, 36, 8))
PACK.composed("internet-ok", "Internet status", NET, "browser", B("check", 36, 36, 8))
PACK.composed("internet-date", "Internet date", NET, "browser", B("clock", 36, 36, 8))
PACK.composed("music-web", "Music on the web", NET, "audio", B("globe", 35, 35, 8))
PACK.composed("slideshow", "Slide show", NET, "image", B("play", 35, 35, 8))
PACK.composed("pictures-web", "Pictures on the web", NET, "image", B("globe", 35, 35, 8))


# ---- the devices: drawn once each ---------------------------------------------------------------------------------------------------------------
@PACK.icon("server", "Server", DEV, "bare", "body")
def draw_server(p):
	p.shadow(9, 39, 43, K.SHADOW["body"])
	p.face(K.RR(10, 5, 28, 38, 3), K.G["back"])
	for y in (10, 18, 26):
		p.fill(K.RR(14, y, 20, 5, 1.5), K.VOIDN[400])
	p.face(K.RR(14, 34, 6, 3.4, 1.2), K.G["gold"], band=False)
	p.fill(K.circ(31, 36, 1.8), K.ORANGE[200])


@PACK.icon("mp3player", "Music player", DEV, "bare", "body")
def draw_mp3(p):
	p.shadow(11, 37, 43, K.SHADOW["body"])
	p.face(K.RR(12, 5, 24, 38, 5), K.G["front"])
	p.sky(K.RR(16, 9, 16, 11, 1.5))
	p.fill("M20 18.5 a4 4 0 0 1 8 0 Z", K.ORANGE[200])
	p.face(K.circ(24, 30.5, 7), K.G["back"])
	p.face(K.circ(24, 30.5, 2.6), K.G["gold"], band=False)


@PACK.icon("camera", "Camera", DEV, "bare", "body")
def draw_camera(p):
	p.shadow(5, 43, 40, K.SHADOW["body"])
	p.face(K.RR(15, 9, 12, 8, 2), K.G["back"])
	p.face(K.RR(5, 14, 38, 26, 4), K.G["front"])
	p.face(K.circ(24, 27, 9.5), K.G["back"])
	p.fill(K.circ(24, 27, 6), K.SKY1)
	p.fill(K.circ(21.8, 24.8, 1.8), K.PALE)
	p.face(K.RR(33, 17.5, 6, 3.6, 1.2), K.G["gold"], band=False)


@PACK.icon("phone", "Mobile phone", DEV, "bare", "body")
def draw_phone(p):
	p.shadow(14, 34, 43, K.SHADOW["body"])
	p.face(K.RR(15, 4, 18, 39, 4), K.G["back"])
	p.sky(K.RR(18, 8, 12, 11, 1.5))
	for j in range(3):
		for i in range(3):
			p.fill(K.RR(18.5 + i * 4.2, 23 + j * 4.6, 3, 3, 1), K.INDIGO[200])


@PACK.icon("pda", "Handheld", DEV, "bare", "body")
def draw_pda(p):
	p.shadow(11, 37, 43, K.SHADOW["body"])
	p.face(K.RR(11, 4, 26, 39, 4), K.G["front"])
	p.sky(K.RR(15, 8, 18, 18, 1.5))
	p.fill("M19.5 23 a4.5 4.5 0 0 1 9 0 Z", K.ORANGE[200])
	p.face(K.circ(24, 34, 3.4), K.G["back"], band=False)
	for x in (16, 29):
		p.face(K.RR(x, 32, 3.4, 3.4, 1), K.G["gold"], band=False)


@PACK.icon("scanner", "Scanner", DEV, "bare", "body")
def draw_scanner(p):
	p.shadow(4, 44, 41, K.SHADOW["body"])
	p.face(K.RR(10, 7, 26, 16, 2), K.G["paper"], band=False)
	p.face(K.RR(4, 19, 40, 13, 3.5), K.G["front"])
	p.face(K.RR(5, 29, 38, 11, 3), K.G["back"])
	p.fill(K.RR(9, 22, 30, 3, 1.5), K.SKY1)
	p.face(K.RR(10, 33, 9, 3.2, 1.2), K.G["gold"], band=False)


@PACK.icon("camcorder", "Camcorder", DEV, "bare", "body")
def draw_camcorder(p):
	p.shadow(4, 44, 41, K.SHADOW["body"])
	p.face(K.RR(8, 8, 18, 10, 2.5), K.G["front"])
	p.face(K.RR(5, 15, 30, 24, 4), K.G["back"])
	p.face(K.RR(31, 19, 12, 16, 3), K.G["front"])
	p.fill(K.circ(37, 27, 3.8), K.SKY1)
	p.fill(K.circ(11, 21.5, 2), K.RED[200])


@PACK.icon("zipdrive", "Zip drive", DEV, "bare", "body")
def draw_zipdrive(p):
	p.shadow(5, 43, 40, K.SHADOW["body"])
	p.face(K.RR(13, 5, 22, 19, 2), K.G["violet"])
	p.face(K.RR(5, 17, 38, 21, 3.5), K.G["front"])
	p.fill(K.RR(9, 21, 30, 3.2, 1.6), K.DARK)
	p.fill(K.RR(9, 30, 8, 2.2, 1.1), K.VOIDN[400])
	p.face(K.RR(34, 29.5, 5, 3.4, 1.2), K.G["gold"], band=False)


def memory_card(p, body, contacts, label=None, clipped=False):
	p.shadow(9, 39, 43, K.SHADOW["body"])
	if clipped:
		p.face(K.poly([(11, 5, 2), (28, 5, 1), (37, 14, 1.5), (37, 40, 3), (11, 40, 3)]), body)
	else:
		p.face(K.RR(10, 5, 28, 36, 3), body)
	contacts(p)
	if label:
		label(p)


@PACK.icon("card-cf", "CompactFlash card", DEV, "bare", "body")
def draw_card_cf(p):
	def contacts(pen):
		for i in range(8):
			pen.fill(K.circ(13.5 + i * 3, 9, 0.9), K.INDIGO[600])
	memory_card(p, K.G["front"], contacts, lambda pen: pen.face(K.RR(15, 18, 18, 16, 2), K.G["gold"], band=False))


@PACK.icon("card-sd", "SD card", DEV, "bare", "body")
def draw_card_sd(p):
	def contacts(pen):
		for i in range(5):
			pen.fill(K.RR(14.5 + i * 4, 33, 2.4, 5, 0.8), K.ORANGE[200])
	memory_card(p, K.G["dusk"], contacts, lambda pen: pen.face(K.RR(15, 12, 17, 12, 2), K.G["paper"], band=False), True)


@PACK.icon("card-sm", "SmartMedia card", DEV, "bare", "body")
def draw_card_sm(p):
	p.shadow(7, 41, 38, K.SHADOW["body"])
	p.face(K.RR(7, 13, 34, 22, 3), K.G["back"])
	p.face(K.RR(9, 16, 12, 16, 2), K.G["gold"], band=False)
	p.face(K.RR(24, 18, 14, 8, 1.5), K.G["paper"], band=False)


def register(gen):
	"""Add wave E's icons to gen_e.py's inventory."""
	PACK.register(gen)
