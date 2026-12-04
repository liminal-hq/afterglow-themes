# ReactOS Setup art and the live first-page logo

![The Afterglow Setup watermark at 1x and 2x with the 96 DPI cut line, the header mark on white, and the live first-page logo composed on the dialog face and on classic grey.](images/afterglow-setup.png)

_The Setup art as ReactOS draws it: the watermark at 2× and 1× (the magenta line is row 314, where the page crops it at 96 DPI), the header mark on white, and the live logo composed the way `userinit.exe` does on the dialog face and on classic grey, at 2× and 1×._

Three pieces of art that a person sees before the desktop exists: the graphical Setup program's watermark and header mark (`reactos.exe`, and again in `syssetup.dll` for the second stage), and the logo on the live disc's language and start pages (`userinit.exe`). Each is drawn here as a vector master and rendered by script to the exact bitmap ReactOS loads. The "Please wait…" banner and bar of the second stage are byte for byte the logon banner and bar's twins, so Afterglow's existing About banner and logon bar fit them and need no new drawing.

## The art

| Master                | Bitmap                                            | Replaces                                                              | What it is                                                                                                                                                 |
| --------------------- | ------------------------------------------------- | --------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `setup-watermark.svg` | `setup-watermark.bmp`, `setup-watermark-8bit.bmp` | `syssetup.dll` and `reactos.exe` 100 (`IDB_WATERMARK`), 164 × 400     | The wordmark, "FOR REACTOS™" and "Unofficial remaster" over a dusk sky, a half-set sun on a dark horizon with four reflection dashes on the land           |
| `setup-header.svg`    | `setup-header.bmp`                                | `syssetup.dll` and `reactos.exe` 101 (`IDB_HEADER`), 49 × 49, 24-bit  | The boot logo's motif at small size in a rounded tile on white: two dusk arcs, a half sun, a gold horizon line and night below. No text                    |
| `live-logo.svg`       | `live-logo.bmp`, `live-logo-mask.bmp`             | `userinit.exe` 100 (`IDB_ROSLOGO`) and 101 (`IDB_ROSMASK`), 320 × 159 | The lockup on a rounded dusk plate with the sun, the "unofficial remaster · not endorsed by the ReactOS project" line on the land strip, and a soft shadow |

The watermark is 24-bit (196,854 bytes as a file) because it is written into a new section as the New Hardware Wizard's watermark is. `setup-watermark-8bit.bmp` (66,678 bytes) is the fallback if a display depth problem shows: 256 colours by maximum coverage, no dithering, with pixel (0,0) kept exactly `#090e2a`.

## What the art keeps in view

- **Nothing that matters is below row 300.** The Start, Welcome and Finish pages are 317 × 193 dialog units, so at 96 DPI the watermark is cut at row 314. The wordmark and tag are in rows 30 to 90, the sun, halo and horizon in rows 170 to 300, and rows 300 to 399 are land only. Pixel (0,0) is exactly `#090e2a`, the colour a Wizard 97 page paints beyond row 400.
- **The header melts into the band.** Its ground is `#ffffff` to the edges and it keeps a 2 px white margin.
- **The live logo is a colour bitmap and an alpha.** `InitLogo` reads the red byte of each mask pixel as the alpha and premultiplies the colour by it, so `live-logo.bmp` is the **un-premultiplied** colour (0, 0, 0 where the alpha is 0, so the bytes are fixed) and `live-logo-mask.bmp` is 8-bit with an exact grey ramp palette. As resources they are 152,680 and 51,944 bytes, the stock slot sizes. All text sits on the opaque plate, so it reads the same on any dialog face.
- **No ReactOS logo.** The orb on the stock header and the logo on the stock live page are replaced, not combined: no ReactOS logo, orb or wordmark art appears in Afterglow art. "ReactOS" is descriptive text ("FOR REACTOS™", "not endorsed by the ReactOS project"), and the lockup says the remaster is unofficial.

## The render

`desktop/setup/render.py OUT_DIR` draws each master with `rsvg-convert` at four times the bitmap and averages every 4 × 4 block into one pixel (the live logo's RGBA is averaged premultiplied), then writes uncompressed BI_RGB BMPs, bottom-up, with a zeroed pixel density and no colour profile or dates, so the same masters give the same bytes.

- **Masters.** `desktop/setup/SHA256SUMS.masters` holds the hashes of the three masters and of `gen_setup.py`, `render.py` and `test_setup.py`.
- **Renders.** `desktop/setup/SHA256SUMS` holds the hashes of the five BMPs, rendered fresh.
- **Tests.** `desktop/setup/test_setup.py` checks, from the rendered pixels, the sizes and depths, two byte-identical renders, the watermark's corner and safe areas, the header's white margin, the mask's palette, the colour and mask pairing within one level, what is opaque outside the plate, and a 4.5:1 contrast for every text colour on its ground.
- **Preview.** `images/afterglow-setup.png` is compared by pixels with a fresh render. It carries no text.

## Changing a master

The masters are written by the generator, never by hand. It needs DejaVu Sans and DejaVu Sans ExtraLight (`DejaVuSans.ttf`, `DejaVuSans-ExtraLight.ttf`; pass their folder if they are not in a usual place):

```sh
python3 desktop/setup/gen_setup.py desktop/setup [FONT_DIR]
python3 desktop/setup/render.py desktop/build/setup
(cd desktop/build/setup && sha256sum setup-watermark.bmp setup-watermark-8bit.bmp setup-header.bmp live-logo.bmp live-logo-mask.bmp > ../../setup/SHA256SUMS)
(cd desktop/setup && sha256sum setup-watermark.svg setup-header.svg live-logo.svg gen_setup.py render.py test_setup.py > SHA256SUMS.masters)
cp desktop/build/setup/afterglow-setup-preview.png docs/images/afterglow-setup.png
```

## Not drawn here

The Appearance page's four theme previews (`syssetup.dll` 102 to 105) stay stock because they are accurate previews of the four stock styles. The autorun banner (`welcome.exe`) and the Setup window icons are not part of this art.
