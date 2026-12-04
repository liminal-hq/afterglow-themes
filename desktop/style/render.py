#!/usr/bin/env python3
# Build the Afterglow ReactOS visual style and write the built files, for tools that render art by folder.
# Usage: render.py OUT_DIR
#
# Writes OUT_DIR/afterglow.msstyles (the default build, with classic scroll bars) and OUT_DIR/afterglow-scrollbars.msstyles (the build with
# Afterglow's scroll bars). Each is what build.sh makes: gen.py draws the bitmaps and writes the INI and resource script into a scratch folder,
# llvm-rc compiles them and lld-link writes a resource-only x86 DLL with /Brepro (no timestamp, so the same sources give the same bytes).
# SHA256SUMS records both, SHA256SUMS.masters the sources, and a tool that renders by folder checks the output against the first.
#
# Unlike build.sh it runs gen.py with the same Python that runs this script, so a virtual environment that holds numpy and Pillow is enough
# and PATH needs only llvm-rc, lld-link and clang (llvm-rc runs clang as its preprocessor). It touches nothing outside OUT_DIR and the
# scratch folder and does not refresh desktop/schemes or desktop/install; build.sh --schemes does that.
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
# output name, extra gen.py arguments
BUILDS = (
	("afterglow.msstyles", []),
	("afterglow-scrollbars.msstyles", ["--scrollbars"]),
)


def run(command, cwd, what):
	try:
		done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
	except FileNotFoundError:
		sys.exit(f"render.py: {command[0]} is required ({what})")
	if done.returncode != 0:
		sys.exit(f"render.py: {' '.join(command[:2])} failed: {(done.stderr or done.stdout).strip()[-600:]}")


def build(scratch, name, arguments, out_dir):
	work = os.path.join(scratch, name)
	os.makedirs(work)
	run([sys.executable, "-I", "-B", os.path.join(HERE, "gen.py"), work, *arguments], scratch, "python3 with numpy and Pillow")
	run(["llvm-rc", "/FO", "afterglow.res", "afterglow.rc"], work, "the llvm package, and clang for its preprocessor")
	run(["lld-link", "/dll", "/noentry", "/machine:x86", "/nodefaultlib", "/Brepro", "/out:afterglow.msstyles", "afterglow.res"], work, "the lld package")
	target = os.path.join(out_dir, name)
	shutil.copyfile(os.path.join(work, "afterglow.msstyles"), target)
	with open(target, "rb") as f:
		return hashlib.sha256(f.read()).hexdigest()


def render(out_dir):
	os.makedirs(out_dir, exist_ok=True)
	with tempfile.TemporaryDirectory(prefix="afterglow-style-") as scratch:
		return {name: build(scratch, name, arguments, out_dir) for name, arguments in BUILDS}


if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("usage: render.py OUT_DIR")
	for name, digest in render(sys.argv[1]).items():
		print(f"{digest}  {name}")
