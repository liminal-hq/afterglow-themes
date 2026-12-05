# ReactOS desktop Appearance preview

![The Afterglow Appearance preview at true size and at 2×: a Dusk sky desktop with one icon, a window with a dark caption bar and the classic cream body with a white text well and a button, and a taskbar with the Start orb.](images/afterglow-appearance.png)

_The preview bitmap at 1× and 2× on the dialog face._

The picture the second-stage Setup Appearance page (`syssetup.dll`) shows for the Afterglow style, in the place of the four stock previews (`thmclassic.bmp`, `thmlautus.bmp`, `thmlunar.bmp` and `thmmizu.bmp`). It is a miniature Dusk desktop: a sky gradient, one desktop icon, a window with a caption bar in the active title gradient and the classic client area (cream face, menu strip, white text well, black text and a push button), and a taskbar with the Start orb. The window body is cream because that is what every scheme gives: the Dark schemes change the chrome only (title bars, taskbar, Start, desktop), and the client area of every window stays the classic cream scheme. It holds no words, so no font is needed. Nothing in it is a ReactOS mark.

## The bitmap

| File                    | What                                                                                                                        |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `afterglow-preview.bmp` | 180 × 163, 24-bit BI_RGB, bottom-up, 88,074 bytes, with a bitmap file header: the same size and depth as the stock previews |

The stock previews are 180 × 163, 24-bit and fully opaque: every pixel is the desktop, the window or the taskbar, and none is exactly `#ff00ff`. The Appearance page adds its bitmaps to an image list with `ImageList_AddMasked` and `RGB(255, 0, 255)` as the key colour, so this picture follows them: it is opaque and the renderer stops if any pixel is `#ff00ff`. The 180 × 163 size must be exact or the image list misplaces the picture.

## The render

`desktop/appearance/render.py OUT_DIR` draws `theme-preview.svg` (720 × 652, four times the bitmap) with `rsvg-convert`, averages every 4 × 4 block into one pixel and writes the BMP, with the same header form as the other `desktop/*/render.py` bitmaps (a zeroed pixel density and no colour profile), so the same master gives the same bytes. It also writes 2× and 4× PNGs and `afterglow-appearance-preview.png`, the picture at the top of this page. Needs `rsvg-convert` and Python 3 with Pillow.

`bun run check:desktop` renders into a scratch folder and compares `desktop/appearance/SHA256SUMS` (the BMP), `desktop/appearance/SHA256SUMS.masters` (the master and the renderer) and the docs preview by pixels. `scripts/render-appearance.test.mjs` checks the size, the depth, the missing key colour and that two renders match.

## The palette previews and the theme files

Setup's Appearance page can offer each palette in a dark and a light mode. `desktop/appearance/render.py` therefore also writes ten more bitmaps, `afterglow-preview-<palette>[-light].bmp` (Dusk, Ember, Aurora, Graphite and Indigo, each dark and light), in the same 180 × 163 form. They come from one template, `preview-template.svg`, whose `{tokens}` `gen_previews.py` fills: the sky is sampled from the palette's smooth wallpaper (`assets/wallpapers/`), and the window, taskbar, Start button and sun colours come from the palette's colour scheme in `desktop/style/agdraw.py`, resolved the way `gen.py` resolves it, so a preview cannot drift from the style. The window body in all ten is the classic client area (dialog face `#d4d0c8`, white wells, black text, `style/ini/normal.ini` `[SysMetrics]`), inside the palette's own chrome, because the Dark schemes change only the chrome: showing a dark window body would promise something the disc does not build (dark windows are a possible later option). The original `afterglow-preview.bmp` (the Dusk master above) is written too, drawn the same way.

## The gallery pictures

Setup's Appearance page shows the choice as a gallery: one large picture beside a grid of thumbnails, one for each palette in the chosen mode and one for Classic. `render.py` writes them from the same template, so the colours cannot differ from the 180 × 163 previews: `afterglow-gallery-<name>.bmp` at 220 × 199 and `afterglow-thumb-<name>.bmp` at 72 × 65, for the ten palette and mode colours (`dusk`, `dusk-light` and so on) and for `classic`. Both are drawn at four times the size and averaged down, 24-bit, opaque and never `#ff00ff`, like the others. 220 × 199 is 1.222 times the template's 180 × 163 (a stretch of under 0.1 percent) and 72 × 65 is 0.4 times it.

`classic` is Setup's Classic choice drawn in the same template with the ReactOS classic scheme's colours (desktop `#3a6ea5`, caption `#0a246a` to `#a6caf0`, face `#d4d0c8`) in place of a screenshot of the stock style: a flat desktop, a grey window with grey caption buttons and black glyphs, and a raised Start button with a small navy tile where a logo would be. It carries no ReactOS mark and no text. `gen_previews.py` builds it from the template with a few classic overrides (the Start button, the taskbar edge and label, the caption glyphs), so the Afterglow ten are byte for byte what they were.

Each palette and mode is also a Windows-format `.theme` file in `desktop/themes/` (`render.py OUT_DIR` writes `dusk.theme`, `dusk-light.theme`, `ember.theme` and so on). A file has `[VisualStyles]` (`Path` is `%WINDIR%\Resources\Themes\Afterglow\afterglow.msstyles`, `ColorStyle` is the scheme's name such as `Ember Light`, `Size` is `Normal`), `[Control Panel\Desktop]` (the wallpaper `%SystemRoot%\Web\Wallpaper\Ember Light.bmp`, centred fill: `TileWallpaper=0`, `WallpaperStyle=10`) and `[Control Panel\Cursors]` (`DefaultValue=Afterglow Default`, the colourful default scheme by the name the fork registers it under, because ReactOS keeps its pointer schemes in the registry). The wallpaper names are the ones `desktop/wallpapers/render.py` writes. `scripts/render-themes.test.mjs` checks that every `ColorStyle` is a scheme the style has.

Not verified here: nothing has been seen in a running ReactOS. The previews were checked on a contact sheet only (and the Dark ones against the client look seen on a running disc, where windows are cream under dark chrome), and whether the Appearance page's code accepts the extra `.theme` sections is for the fork to confirm.

## The Classic preview

`desktop/appearance/preview-classic.svg` is the master of the picture Setup shows when Classic is selected (`syssetup.dll` `thmclassic.bmp`, `IDB_CLASSIC`, 180 × 163, 24-bit), in the same layout as the palette previews: the classic blue desktop, navy caption, cream face with two-tone bevels, and a plain Start button with no logo. It is drawn by hand with fixed colours (no tokens), and `render.py` writes it as `afterglow-preview-classic.bmp`.

## Changing the master

```sh
python3 desktop/appearance/render.py desktop/build/appearance
(cd desktop/build/appearance && sha256sum afterglow-preview*.bmp afterglow-gallery-*.bmp afterglow-thumb-*.bmp > ../../appearance/SHA256SUMS)
(cd desktop/appearance && sha256sum theme-preview.svg preview-template.svg gen_previews.py render.py > SHA256SUMS.masters)
cp desktop/build/appearance/afterglow-appearance-preview.png docs/images/afterglow-appearance.png
```

## Not done here

Nothing in ReactOS changes here. Adding the bitmap as a fifth entry in the Appearance page (`syssetup.dll`) is done in the ReactOS fork. The preview shows the style's colours and layout in outline, not the style's own caption, frame and button bitmaps, so it was not drawn from `desktop/style/agart.py`.
