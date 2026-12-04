# ReactOS desktop Appearance preview

![The Afterglow Appearance preview at true size and at 2×: a Dusk sky desktop with one icon, a window with a caption bar, a menu strip, text lines and a gold button, and a taskbar with the Start orb.](images/afterglow-appearance.png)

_The preview bitmap at 1× and 2× on the dialog face._

The picture the second-stage Setup Appearance page (`syssetup.dll`) shows for the Afterglow style, in the place of the four stock previews (`thmclassic.bmp`, `thmlautus.bmp`, `thmlunar.bmp` and `thmmizu.bmp`). It is a miniature Dusk desktop: a sky gradient, one desktop icon, a window with a caption bar in the active title gradient, a menu strip, text lines and one gold button, and a taskbar with the Start orb. It holds no words, so no font is needed. Nothing in it is a ReactOS mark.

## The bitmap

| File                    | What                                                                                                                        |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `afterglow-preview.bmp` | 180 × 163, 24-bit BI_RGB, bottom-up, 88,074 bytes, with a bitmap file header: the same size and depth as the stock previews |

The stock previews are 180 × 163, 24-bit and fully opaque: every pixel is the desktop, the window or the taskbar, and none is exactly `#ff00ff`. The Appearance page adds its bitmaps to an image list with `ImageList_AddMasked` and `RGB(255, 0, 255)` as the key colour, so this picture follows them: it is opaque and the renderer stops if any pixel is `#ff00ff`. The 180 × 163 size must be exact or the image list misplaces the picture.

## The render

`desktop/appearance/render.py OUT_DIR` draws `theme-preview.svg` (720 × 652, four times the bitmap) with `rsvg-convert`, averages every 4 × 4 block into one pixel and writes the BMP, with the same header form as the other `desktop/*/render.py` bitmaps (a zeroed pixel density and no colour profile), so the same master gives the same bytes. It also writes 2× and 4× PNGs and `afterglow-appearance-preview.png`, the picture at the top of this page. Needs `rsvg-convert` and Python 3 with Pillow.

`bun run check:desktop` renders into a scratch folder and compares `desktop/appearance/SHA256SUMS` (the BMP), `desktop/appearance/SHA256SUMS.masters` (the master and the renderer) and the docs preview by pixels. `scripts/render-appearance.test.mjs` checks the size, the depth, the missing key colour and that two renders match.

## Changing the master

```sh
python3 desktop/appearance/render.py desktop/build/appearance
(cd desktop/build/appearance && sha256sum afterglow-preview.bmp > ../../appearance/SHA256SUMS)
(cd desktop/appearance && sha256sum theme-preview.svg render.py > SHA256SUMS.masters)
cp desktop/build/appearance/afterglow-appearance-preview.png docs/images/afterglow-appearance.png
```

## Not done here

Nothing in ReactOS changes here. Adding the bitmap as a fifth entry in the Appearance page (`syssetup.dll`) is done in the ReactOS fork. The preview shows the style's colours and layout in outline, not the style's own caption, frame and button bitmaps, so it was not drawn from `desktop/style/agart.py`.
