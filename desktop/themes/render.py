#!/usr/bin/env python3
# Write the ten Afterglow .theme files to a folder: the entry point the ReactOS fork's art sync runs (python3 -I render.py OUT_DIR).
# Usage: render.py OUT_DIR
#
# dusk.theme, dusk-light.theme, ember.theme, ember-light.theme, aurora.theme, aurora-light.theme, graphite.theme, graphite-light.theme,
# indigo.theme and indigo-light.theme, from gen_themes.py. Needs Python 3 with numpy.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_themes  # noqa: E402

if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	for name in gen_themes.write_all(sys.argv[1]):
		print(name)
