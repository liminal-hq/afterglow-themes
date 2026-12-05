#!/usr/bin/env bash
# Rebuild the ReactOS visual style and check it against the committed hash and colour scheme files
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT

# Also checks the README pointer preview PNG and the SVG pointer masters against the generator, and draws the pointer set (desktop/pointers/gen-cursors.py, needs Pillow) and compares the 96 files with
# desktop/pointers/SHA256SUMS, also through the entry point desktop/pointers/render.py. With USER32=PATH (a ReactOS 0.4.16 i386 user32.dll, your own copy), it also patches a scratch copy and
# checks the result against the patched hash in desktop/pointers/SHA256SUMS.user32.
#
# Also redraws the console colour preview from desktop/style/agconsole.py and compares it by pixels with docs/images/afterglow-console-palettes.png.
#
# Also synthesizes the sound scheme (desktop/sounds/render.py) and compares the 16 WAV files and the registry file with desktop/sounds/SHA256SUMS.
#
# Also renders the twenty wallpaper BMPs (desktop/wallpapers/render.py) and compares them with desktop/wallpapers/SHA256SUMS.
#
# Also renders the logon banner and bar (desktop/logon/render.py, needs rsvg-convert and Pillow), compares the two BMPs with
# desktop/logon/SHA256SUMS and the SVG masters with desktop/logon/SHA256SUMS.masters, and checks the docs preview PNG by pixels.
# Also renders the boot logo (desktop/boot/render.py, needs rsvg-convert and Pillow), compares its two bitmaps with desktop/boot/SHA256SUMS
# and its master and palette with desktop/boot/SHA256SUMS.masters, and checks the docs preview PNG by pixels. The boot screen's copyright bitmap
# (desktop/boot/copyright.svg, made by gen_copyright.py) is rendered and checked the same way.
#
# Also hashes the dialog art masters (desktop/dialogs), renders the five dialog BMPs (desktop/dialogs/render.py, needs rsvg-convert and Pillow),
# compares them with desktop/dialogs/SHA256SUMS and checks the docs preview PNG by pixels. The card art (desktop/cards: the back, the
# empty-pile marks and the faces) is checked the same way, and the faces and the review-only face sets are also written again and compared.
#
# Also draws the file copy and delete animations (desktop/avi/gen_avi.py, needs rsvg-convert and Pillow) and compares the two AVI files with
# desktop/avi/SHA256SUMS.
#
# Also hashes the Setup art masters (desktop/setup), renders the Setup watermark, header mark and live logo (desktop/setup/render.py, needs
# rsvg-convert and Pillow), compares the five BMPs with desktop/setup/SHA256SUMS, runs desktop/setup/test_setup.py and checks the docs preview
# PNG by pixels.
#
# Also renders the Start orb and the Start menu banner (desktop/start/render.py, needs rsvg-convert and Pillow), compares the two DIBs and the two BMPs with
# desktop/start/SHA256SUMS and the SVG masters with desktop/start/SHA256SUMS.masters, and checks the docs preview PNG by pixels.
#
# Also writes the ten .theme files (desktop/themes/render.py, needs numpy) and compares them with desktop/themes/SHA256SUMS and the generator with
# desktop/themes/SHA256SUMS.masters.
#
# Also renders the Appearance-page previews (desktop/appearance/render.py, needs rsvg-convert and Pillow: the Dusk one and the ten palette ones), compares the BMPs with
# desktop/appearance/SHA256SUMS and the master and renderer with desktop/appearance/SHA256SUMS.masters, and checks the docs preview PNG by pixels.
#
# Also builds the two styles through desktop/style/render.py and checks them against desktop/style/SHA256SUMS (and the sources against
# desktop/style/SHA256SUMS.masters).
# Builds desktop/style twice into scratch folders (the default build, with classic scroll bars, and the --scrollbars build with the
# Afterglow ones), then compares afterglow.msstyles and afterglow-scrollbars.msstyles with desktop/SHA256SUMS
# (the build is reproducible: same sources, same bytes) and each generated .reg file with the one
# committed in desktop/schemes. Needs python3 with numpy, llvm-rc and lld-link. The built style stays
# out of git. Pass a folder to keep the build there; otherwise a temporary one is used and removed.
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"

for tool in python3 llvm-rc lld-link sha256sum rsvg-convert; do
	command -v "$tool" >/dev/null || { echo "check-desktop: $tool is required" >&2; exit 2; }
done

if [ -n "${1:-}" ]; then
	out=$1
else
	out=$(mktemp -d)
	trap 'rm -rf "$out" "$out-scrollbars"' EXIT
fi

bash desktop/style/build.sh "$out" >/dev/null
bash desktop/style/build.sh "$out-scrollbars" --scrollbars >/dev/null
cp "$out-scrollbars/afterglow.msstyles" "$out/afterglow-scrollbars.msstyles"

status=0
for f in desktop/schemes/*.reg; do
	if ! cmp -s "$f" "$out/schemes/$(basename "$f")"; then
		echo "drift: $f differs from what desktop/style generates"
		status=1
	fi
done
if ! cmp -s desktop/install/afterglow-original.reg "$out/install/afterglow-original.reg"; then
	echo "drift: desktop/install/afterglow-original.reg differs from what desktop/style generates"
	status=1
fi
for f in "$out"/schemes/*.reg; do
	[ -f "desktop/schemes/$(basename "$f")" ] || { echo "missing: desktop/schemes/$(basename "$f")"; status=1; }
done

if (cd "$out" && sha256sum --check --quiet "$root/desktop/SHA256SUMS"); then
	echo "afterglow.msstyles and afterglow-scrollbars.msstyles match desktop/SHA256SUMS"
else
	echo "afterglow.msstyles or afterglow-scrollbars.msstyles does not match desktop/SHA256SUMS"
	status=1
fi

# The same two styles through the entry point desktop/style/render.py (the one a tool that renders art by folder runs), and the sources it reads
python3 -I desktop/style/render.py "$out/style" >/dev/null
if (cd "$out/style" && sha256sum --check --quiet "$root/desktop/style/SHA256SUMS") && (cd desktop/style && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "desktop/style/render.py matches desktop/style/SHA256SUMS and the style sources match SHA256SUMS.masters"
else
	echo "desktop/style/render.py or a style source does not match desktop/style/SHA256SUMS or SHA256SUMS.masters: if that is intended, run (cd desktop/style && sha256sum agart.py agconsole.py agdraw.py build.sh gen.py ini/normal.ini ini/scroll-classic.ini render.py > SHA256SUMS.masters), render the styles again and record both in desktop/style/SHA256SUMS and desktop/SHA256SUMS"
	status=1
fi

# The sound scheme (desktop/sounds/render.py, standard library only): the script by hash, the 16 WAV files and the registry file by hash
if (cd desktop/sounds && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the sound synthesizer matches desktop/sounds/SHA256SUMS.masters"
else
	echo "desktop/sounds/render.py changed: if that is intended, run (cd desktop/sounds && sha256sum render.py > SHA256SUMS.masters) and render the sounds again"
	status=1
fi
python3 -I desktop/sounds/render.py "$out/sounds" >/dev/null
if (cd "$out/sounds" && sha256sum --check --quiet "$root/desktop/sounds/SHA256SUMS"); then
	echo "the 16 sounds and the scheme registry file match desktop/sounds/SHA256SUMS"
else
	echo "a sound or the scheme registry file does not match desktop/sounds/SHA256SUMS: the synthesizer changed, so listen to $out/sounds, then record the new hashes"
	status=1
fi

# The twenty wallpaper BMPs (desktop/wallpapers/render.py, needs rsvg-convert, Pillow and numpy): the SVG masters and the script by hash, the BMPs by hash
if (cd desktop/wallpapers && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the wallpaper masters and renderer match desktop/wallpapers/SHA256SUMS.masters"
else
	echo "a wallpaper master or desktop/wallpapers/render.py changed: if that is intended, run (cd desktop/wallpapers && sha256sum ../../assets/wallpapers/afterglow-*.svg render.py > SHA256SUMS.masters) and render the BMP again"
	status=1
fi
python3 -I desktop/wallpapers/render.py "$out/wallpapers" >/dev/null
if (cd "$out/wallpapers" && sha256sum --check --quiet "$root/desktop/wallpapers/SHA256SUMS"); then
	echo "the twenty wallpaper BMPs match desktop/wallpapers/SHA256SUMS"
else
	echo "the wallpaper BMPs do not match desktop/wallpapers/SHA256SUMS: a master or the renderer changed, so look at $out/wallpapers, then record the new hashes"
	status=1
fi

python3 desktop/pointers/gen-cursors.py "$out/pointers" --variant all >/dev/null
if (cd "$out/pointers" && sha256sum --check --quiet "$root/desktop/pointers/SHA256SUMS"); then
	echo "the 96 pointer files (30 pointers and 2 animated in the Afterglow, Outline and Large sets) match desktop/pointers/SHA256SUMS"
else
	echo "the pointers do not match desktop/pointers/SHA256SUMS"
	status=1
fi
# The fork's art sync runs desktop/pointers/render.py (python3 -I render.py OUT_DIR): it must write the same 96 files, and the generator and
# the entry point are hashed as they are.
if (cd desktop/pointers && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the pointer generator and renderer in desktop/pointers match desktop/pointers/SHA256SUMS.masters"
else
	echo "the pointer generator or renderer in desktop/pointers changed: if that is intended, run (cd desktop/pointers && sha256sum gen-cursors.py render.py > SHA256SUMS.masters)"
	status=1
fi
python3 -I desktop/pointers/render.py "$out/pointers-render" >/dev/null
if (cd "$out/pointers-render" && sha256sum --check --quiet "$root/desktop/pointers/SHA256SUMS"); then
	echo "desktop/pointers/render.py writes the 96 pointer files that desktop/pointers/SHA256SUMS records"
else
	echo "desktop/pointers/render.py does not write the pointers that desktop/pointers/SHA256SUMS records"
	status=1
fi
if python3 -m unittest discover -s desktop/pointers -p 'test_pointers.py' >/dev/null 2>&1; then
	echo "Afterglow Outline and Large are the Afterglow pointers recoloured and scaled: desktop/pointers/test_pointers.py passes"
else
	echo "desktop/pointers/test_pointers.py fails: the Outline or Large set no longer matches the Afterglow pointers"
	status=1
fi
python3 desktop/pointers/gen-cursors.py "$out/pointers-scratch" --svg "$out/pointers-svg" >/dev/null
if diff -r "$out/pointers-svg" desktop/pointers/svg >/dev/null; then
	echo "the SVG pointer masters in desktop/pointers/svg match the generator"
else
	echo "the SVG pointer masters in desktop/pointers/svg are out of date: run desktop/pointers/gen-cursors.py OUT_DIR --svg desktop/pointers/svg"
	status=1
fi
python3 desktop/pointers/render-preview.py "$out/pointers-preview.png"
# Compared by pixels, not bytes: PNG encoders differ between Pillow and zlib builds.
if python3 - "$out/pointers-preview.png" docs/images/afterglow-pointers.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the pointer preview docs/images/afterglow-pointers.png matches the generator"
else
	echo "the pointer preview docs/images/afterglow-pointers.png is out of date: run desktop/pointers/render-preview.py docs/images/afterglow-pointers.png"
	status=1
fi

# The console colour preview: the 16 colours of every scheme as swatches with a sample prompt (compared by pixels; its text is Pillow's bundled font).
python3 desktop/style/render-console.py "$out/console-palettes.png"
if python3 - "$out/console-palettes.png" docs/images/afterglow-console-palettes.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the console colour preview docs/images/afterglow-console-palettes.png matches the renderer"
else
	echo "the console colour preview docs/images/afterglow-console-palettes.png is out of date: run desktop/style/render-console.py docs/images/afterglow-console-palettes.png"
	status=1
fi

# The logon banner and bar: the SVG masters are hashed as they are, and the 413 x 72 and 413 x 5 BMPs are rendered fresh and hashed.
if (cd desktop/logon && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the logon masters in desktop/logon match desktop/logon/SHA256SUMS.masters"
else
	echo "a logon master in desktop/logon changed: if that is intended, run (cd desktop/logon && sha256sum banner-a.svg banner-b.svg bar.svg > SHA256SUMS.masters) and render the BMPs again"
	status=1
fi
python3 desktop/logon/render.py "$out/logon"
if (cd "$out/logon" && sha256sum --check --quiet "$root/desktop/logon/SHA256SUMS"); then
	echo "the logon banner and bar BMPs match desktop/logon/SHA256SUMS"
else
	echo "the logon banner or bar BMP does not match desktop/logon/SHA256SUMS: a master or the renderer changed, so look at $out/logon, then record the new hashes with (cd OUT_DIR && sha256sum afterglow-banner.bmp afterglow-bar.bmp > desktop/logon/SHA256SUMS)"
	status=1
fi
if python3 - "$out/logon/afterglow-logon-preview.png" docs/images/afterglow-logon-banner.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the logon preview docs/images/afterglow-logon-banner.png matches the renderer"
else
	echo "the logon preview docs/images/afterglow-logon-banner.png is out of date: copy afterglow-logon-preview.png from desktop/logon/render.py's output over it"
	status=1
fi
# The Start orb and the Start menu banner: the SVG masters are hashed as they are, and the 25 x 20 orb and 21 x 233 banner DIBs and BMPs are rendered fresh and hashed.
if (cd desktop/start && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the Start masters in desktop/start match desktop/start/SHA256SUMS.masters"
else
	echo "a Start master in desktop/start changed: if that is intended, run (cd desktop/start && sha256sum banner.svg orb.svg > SHA256SUMS.masters) and render the DIBs again"
	status=1
fi
python3 desktop/start/render.py "$out/start"
if (cd "$out/start" && sha256sum --check --quiet "$root/desktop/start/SHA256SUMS"); then
	echo "the Start orb and banner DIBs and BMPs match desktop/start/SHA256SUMS"
else
	echo "the Start orb or banner DIB or BMP does not match desktop/start/SHA256SUMS: a master or the renderer changed, so look at $out/start, then record the new hashes with (cd OUT_DIR && sha256sum start-banner.bmp start-banner.dib start-orb.bmp start-orb.dib > desktop/start/SHA256SUMS)"
	status=1
fi
if python3 - "$out/start/afterglow-start-preview.png" docs/images/afterglow-start.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the Start preview docs/images/afterglow-start.png matches the renderer"
else
	echo "the Start preview docs/images/afterglow-start.png is out of date: copy afterglow-start-preview.png from desktop/start/render.py's output over it"
	status=1
fi
# The .theme files: the generator is hashed as it is, and the ten files are written fresh and hashed.
if (cd desktop/themes && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the theme generator in desktop/themes matches desktop/themes/SHA256SUMS.masters"
else
	echo "the theme generator in desktop/themes changed: if that is intended, run (cd desktop/themes && sha256sum gen_themes.py render.py > SHA256SUMS.masters) and render the themes again"
	status=1
fi
python3 desktop/themes/render.py "$out/themes" >/dev/null
if (cd "$out/themes" && sha256sum --check --quiet "$root/desktop/themes/SHA256SUMS"); then
	echo "the ten .theme files match desktop/themes/SHA256SUMS"
else
	echo "the .theme files do not match desktop/themes/SHA256SUMS: look at $out/themes, then record the new hashes with (cd OUT_DIR && sha256sum *.theme > desktop/themes/SHA256SUMS)"
	status=1
fi

# The Appearance-page preview: the master and renderer are hashed as they are, and the 180 x 163 BMP is rendered fresh and hashed.
if (cd desktop/appearance && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the Appearance masters in desktop/appearance match desktop/appearance/SHA256SUMS.masters"
else
	echo "an Appearance master in desktop/appearance changed: if that is intended, run (cd desktop/appearance && sha256sum theme-preview.svg preview-template.svg preview-classic.svg gen_previews.py render.py > SHA256SUMS.masters) and render the BMP again"
	status=1
fi
python3 desktop/appearance/render.py "$out/appearance"
if (cd "$out/appearance" && sha256sum --check --quiet "$root/desktop/appearance/SHA256SUMS"); then
	echo "the Appearance preview BMP matches desktop/appearance/SHA256SUMS"
else
	echo "the Appearance preview BMP does not match desktop/appearance/SHA256SUMS: the master or the renderer changed, so look at $out/appearance, then record the new hash with (cd OUT_DIR && sha256sum afterglow-preview*.bmp afterglow-gallery-*.bmp afterglow-thumb-*.bmp > desktop/appearance/SHA256SUMS)"
	status=1
fi
if python3 - "$out/appearance/afterglow-appearance-preview.png" docs/images/afterglow-appearance.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the Appearance preview docs/images/afterglow-appearance.png matches the renderer"
else
	echo "the Appearance preview docs/images/afterglow-appearance.png is out of date: copy afterglow-appearance-preview.png from desktop/appearance/render.py's output over it"
	status=1
fi
if [ -n "${USER32:-}" ]; then
	if python3 desktop/pointers/patch-user32.py "$USER32" "$out/pointers" "$out/user32-afterglow.dll" >/dev/null; then
		if (cd "$out" && sha256sum --check --quiet "$root/desktop/pointers/SHA256SUMS.user32"); then
			echo "the patched user32.dll matches desktop/pointers/SHA256SUMS.user32"
		else
			echo "the patched user32.dll does not match desktop/pointers/SHA256SUMS.user32"
			status=1
		fi
	else
		echo "patch-user32.py refused or failed on $USER32"
		status=1
	fi
fi

# The boot logo: the master and palette are hashed as they are, and the 4-bit and RLE4 bitmaps are rendered fresh and hashed.
if (cd desktop/boot && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the boot logo and copyright masters and the palette in desktop/boot match desktop/boot/SHA256SUMS.masters"
else
	echo "the boot logo or copyright master, the generator or the palette changed: if that is intended, run (cd desktop/boot && sha256sum boot-logo.svg copyright.svg gen_copyright.py palette.json bitmaps/*.svg gen_bitmaps.py > SHA256SUMS.masters) and render the bitmaps again"
	status=1
fi
python3 desktop/boot/render.py "$out/boot" >/dev/null
if (cd "$out/boot" && sha256sum --check --quiet "$root/desktop/boot/SHA256SUMS"); then
	echo "the boot logo and copyright bitmaps match desktop/boot/SHA256SUMS"
else
	echo "a boot logo bitmap does not match desktop/boot/SHA256SUMS: the master or the renderer changed, so look at $out/boot, then record the new hashes with (cd OUT_DIR && sha256sum afterglow-logo-4bit.bmp afterglow-logo-rle4.bmp afterglow-copyright-rle4.bmp afterglow-*-rle4.bmp > desktop/boot/SHA256SUMS, with each file once)"
	status=1
fi
if python3 - "$out/boot/afterglow-logo-2x.png" docs/images/afterglow-boot-logo.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the boot logo preview docs/images/afterglow-boot-logo.png matches the renderer"
else
	echo "the boot logo preview docs/images/afterglow-boot-logo.png is out of date: copy afterglow-logo-2x.png from desktop/boot/render.py's output over it"
	status=1
fi
if python3 - "$out/boot/afterglow-copyright-2x.png" docs/images/afterglow-boot-copyright.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the boot copyright preview docs/images/afterglow-boot-copyright.png matches the renderer"
else
	echo "the boot copyright preview docs/images/afterglow-boot-copyright.png is out of date: copy afterglow-copyright-2x.png from desktop/boot/render.py's output over it"
	status=1
fi

# The icon set: gen_e.py (with gen_v2.py, gen_v3.py, hint16_v2.py, gen_v4.py, gen_v5.py, gen_v6.py and the gen_sweep_*.py files) redraws every SVG master and the
# contact sheet and arrows.py the three shortcut arrow masters (compared byte for byte, and with SHA256SUMS.masters). The panel masters are
# hashed as they are, like the dialog art, because gen_panels.py outlines their words from DejaVu Sans. Then render.py draws every .ico file,
# the one-frame 24 px .ico files, the Go bitmap, the toolbar strips and the panels, which are compared with SHA256SUMS. The .ico
# bytes were identical with rsvg-convert 2.58 and 2.63.
mkdir -p "$out/icons-gen"
python3 desktop/icons/gen_e.py "$out/icons-gen" >/dev/null
python3 -B desktop/icons/arrows.py --variant A1 --out "$out/icons-gen/arrow" >/dev/null
arrow_ok=1
for f in arrow-48.svg arrow-32.svg arrow-16-hinted.svg; do
	cmp -s "$out/icons-gen/arrow/$f" "desktop/icons/arrow/$f" || arrow_ok=0
done
if diff -r "$out/icons-gen/icons" desktop/icons/svg >/dev/null && cmp -s "$out/icons-gen/sheet.svg" desktop/icons/sheet.svg && [ "$arrow_ok" = 1 ]; then
	echo "the icon masters in desktop/icons/svg, sheet.svg and arrow match the generators"
else
	echo "the icon masters in desktop/icons are out of date: run desktop/icons/gen_e.py OUT_DIR, copy OUT_DIR/icons over desktop/icons/svg and OUT_DIR/sheet.svg over desktop/icons/sheet.svg, run arrows.py --variant A1 --out DIR for the three arrow masters and gen_panels.py desktop/icons/panels for the panels"
	status=1
fi
if (cd desktop/icons && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the icon masters match desktop/icons/SHA256SUMS.masters"
else
	echo "an icon master changed: record the new hashes in desktop/icons/SHA256SUMS.masters (see desktop/README.md)"
	status=1
fi
python3 desktop/icons/render.py "$out/icons"
if (cd "$out/icons" && sha256sum --check --quiet "$root/desktop/icons/SHA256SUMS"); then
	echo "the Afterglow .ico files, the 24 px frames, the Go bitmap, the toolbar strips and the panels match desktop/icons/SHA256SUMS"
else
	echo "the .ico files do not match desktop/icons/SHA256SUMS: a master or the renderer changed, so look at $out/icons, then record the new hashes with (cd OUT_DIR && sha256sum ico/*.ico ico24/*.ico bmp/*.bmp > desktop/icons/SHA256SUMS)"
	status=1
fi

# The dialog art: the SVG masters are hashed as they are (gen_dialogs.py writes them, and needs DejaVu Sans for the banner's type), and the
# five BMPs are rendered fresh and hashed.
if (cd desktop/dialogs && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the dialog masters in desktop/dialogs match desktop/dialogs/SHA256SUMS.masters"
else
	echo "a dialog master in desktop/dialogs changed: if that is intended, run desktop/dialogs/gen_dialogs.py desktop/dialogs and record the hashes (see docs/reactos-desktop-dialogs.md)"
	status=1
fi
python3 desktop/dialogs/render.py "$out/dialogs"
if (cd "$out/dialogs" && sha256sum --check --quiet "$root/desktop/dialogs/SHA256SUMS"); then
	echo "the dialog BMPs match desktop/dialogs/SHA256SUMS"
else
	echo "a dialog BMP does not match desktop/dialogs/SHA256SUMS: a master or the renderer changed, so look at $out/dialogs, then record the new hashes (see docs/reactos-desktop-dialogs.md)"
	status=1
fi
if python3 - "$out/dialogs/afterglow-dialogs-preview.png" docs/images/afterglow-dialogs.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the dialog preview docs/images/afterglow-dialogs.png matches the renderer"
else
	echo "the dialog preview docs/images/afterglow-dialogs.png is out of date: copy afterglow-dialogs-preview.png from desktop/dialogs/render.py's output over it"
	status=1
fi

# The Setup art: the SVG masters and the scripts are hashed as they are (gen_setup.py writes the masters and needs DejaVu Sans), the five BMPs
# (the Setup watermark in 24 and 8 bits, the header mark, the live logo and its mask) are rendered fresh and hashed, test_setup.py checks the
# bitmaps against the briefs, and the docs contact sheet is compared by pixels.
if (cd desktop/setup && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the Setup art masters in desktop/setup match desktop/setup/SHA256SUMS.masters"
else
	echo "a Setup art master or script in desktop/setup changed: if that is intended, run desktop/setup/gen_setup.py desktop/setup and record the hashes (see docs/reactos-desktop-setup.md)"
	status=1
fi
python3 desktop/setup/render.py "$out/setup"
if (cd "$out/setup" && sha256sum --check --quiet "$root/desktop/setup/SHA256SUMS"); then
	echo "the Setup art BMPs match desktop/setup/SHA256SUMS"
else
	echo "a Setup art BMP does not match desktop/setup/SHA256SUMS: a master or the renderer changed, so look at $out/setup, then record the new hashes (see docs/reactos-desktop-setup.md)"
	status=1
fi
if python3 -I -B desktop/setup/test_setup.py; then
	echo "the Setup art bitmaps pass desktop/setup/test_setup.py"
else
	echo "the Setup art bitmaps fail desktop/setup/test_setup.py"
	status=1
fi
if python3 - "$out/setup/afterglow-setup-preview.png" docs/images/afterglow-setup.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the Setup art preview docs/images/afterglow-setup.png matches the renderer"
else
	echo "the Setup art preview docs/images/afterglow-setup.png is out of date: copy afterglow-setup-preview.png from desktop/setup/render.py's output over it"
	status=1
fi

# The card art: the SVG masters are hashed as they are (gen_cards.py writes the back and the marks, faces/gen_faces.py the faces), the faces
# are written again and compared with the committed ones, the two review-only face sets are written again and compared with their hashes,
# and the BMPs (the back, the marks and the 54 faces) are rendered fresh and hashed.
if (cd desktop/cards && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the card masters in desktop/cards match desktop/cards/SHA256SUMS.masters"
else
	echo "a card master in desktop/cards changed: if that is intended, run desktop/cards/gen_cards.py desktop/cards and desktop/cards/faces/gen_faces.py desktop/cards/faces and record the hashes (see docs/reactos-desktop-cards.md)"
	status=1
fi
python3 desktop/cards/faces/gen_faces.py "$out/card-faces" >/dev/null
if diff -r -x '*.py' -x '*.md' -x sheets "$out/card-faces" desktop/cards/faces >/dev/null; then
	echo "the card face masters in desktop/cards/faces match desktop/cards/faces/gen_faces.py"
else
	echo "the card face masters in desktop/cards/faces are out of date: run desktop/cards/faces/gen_faces.py desktop/cards/faces"
	status=1
fi
python3 desktop/cards/faces/gen_faces.py --alternatives "$out/card-faces-alternatives" >/dev/null
if (cd "$out/card-faces-alternatives" && sha256sum --check --quiet "$root/desktop/cards/alternatives/faces/SHA256SUMS"); then
	echo "the review-only card faces match desktop/cards/alternatives/faces/SHA256SUMS"
else
	echo "the review-only card faces changed: if that is intended, record their hashes (see docs/reactos-desktop-cards.md)"
	status=1
fi
python3 desktop/cards/render.py "$out/cards"
if (cd "$out/cards" && sha256sum --check --quiet "$root/desktop/cards/SHA256SUMS"); then
	echo "the card BMPs match desktop/cards/SHA256SUMS"
else
	echo "a card BMP does not match desktop/cards/SHA256SUMS: a master or the renderer changed, so look at $out/cards, then record the new hashes (see docs/reactos-desktop-cards.md)"
	status=1
fi
if python3 - "$out/cards/afterglow-cards-preview.png" docs/images/afterglow-cards.png <<'PY'
import sys
from PIL import Image, ImageChops
fresh, committed = (Image.open(path).convert("RGB") for path in sys.argv[1:3])
sys.exit(0 if fresh.size == committed.size and ImageChops.difference(fresh, committed).getbbox() is None else 1)
PY
then
	echo "the card preview docs/images/afterglow-cards.png matches the renderer"
else
	echo "the card preview docs/images/afterglow-cards.png is out of date: copy afterglow-cards-preview.png from desktop/cards/render.py's output over it"
	status=1
fi

# The file copy and delete animations (desktop/avi/gen_avi.py, needs rsvg-convert and Pillow): the generator is hashed, the two AVI files are
# rendered fresh and compared with desktop/avi/SHA256SUMS.
if (cd desktop/avi && sha256sum --check --quiet SHA256SUMS.masters); then
	echo "the animation generator matches desktop/avi/SHA256SUMS.masters"
else
	echo "the animation generator changed: if that is intended, run (cd desktop/avi && sha256sum gen_avi.py > SHA256SUMS.masters) and render the AVI files again"
	status=1
fi
python3 -B desktop/avi/gen_avi.py "$out/avi"
if (cd "$out/avi" && sha256sum --check --quiet "$root/desktop/avi/SHA256SUMS"); then
	echo "the file copy and delete animations match desktop/avi/SHA256SUMS"
else
	echo "an animation does not match desktop/avi/SHA256SUMS: the generator changed, so look at $out/avi, then record the new hashes with (cd OUT_DIR && sha256sum 160+161+167+168.avi 164+169.avi > desktop/avi/SHA256SUMS)"
	status=1
fi

[ "$status" -eq 0 ] && echo "Desktop style, pointers, logon, boot, Start, Appearance preview, icon, dialog, Setup, card and animation art are reproducible."
exit "$status"
