# Afterglow for the ReactOS desktop

The generator for the Afterglow visual style for ReactOS 0.4.16: dusk captions, a near-black taskbar with a gold Start button, rose and gold accents, classic cream client areas and classic Windows scroll bars (the Afterglow scroll bars are built on request with `--scrollbars`). It holds ten colour schemes (Dusk, the default, Ember, Aurora, Graphite, Indigo and a light version of each) in the Normal size. Every bitmap is drawn by `style/agart.py` from the palette table in `style/agdraw.py` and the style INI is written by hand in `style/ini/normal.ini`. See `docs/reactos-desktop-colour-schemes.md` for the schemes and how to apply them, and `PROVENANCE.md` for how each part was made (no Lunar, Mizu, Blackshade or other style's files were used).

## Files

| Path                                                                                                                                                | What                                                                                                                                                                                                                                                                                                                                         |
| --------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `style/agdraw.py`                                                                                                                                   | The palette, the colour scheme table (`SCHEMES`), `use_scheme()`, a small pixel canvas and a BMP writer                                                                                                                                                                                                                                      |
| `style/agart.py`                                                                                                                                    | Every bitmap: captions, frames, caption buttons, scroll bars (Afterglow and classic), dialog controls, bars, the taskbar, the Start button and the tray                                                                                                                                                                                      |
| `style/ini/normal.ini`                                                                                                                              | The style INI, written once for every scheme; `{tokens}` are the scheme's palette colours. Its `[Scrollbar.*]` sections are the Afterglow scroll bars (`--scrollbars`)                                                                                                                                                                       |
| `style/ini/scroll-classic.ini`                                                                                                                      | The default `[Scrollbar.*]` sections: classic Windows scroll bars                                                                                                                                                                                                                                                                            |
| `style/gen.py`                                                                                                                                      | Draws each scheme's bitmaps, fills the INI, checks every image is named and used, checks 4.5:1 title contrast, writes the `.reg` files, `themes.ini` and `afterglow.rc`                                                                                                                                                                      |
| `style/render.py`, `style/SHA256SUMS`, `style/SHA256SUMS.masters`                                                                                   | The entry point for tools that render art by folder: `render.py OUT_DIR` builds both styles (it runs `gen.py` with its own Python, then `llvm-rc` and `lld-link`) and writes `afterglow.msstyles` and `afterglow-scrollbars.msstyles`; the hashes of the two builds and of the sources                                                       |
| `wallpapers/render.py`, `wallpapers/SHA256SUMS`, `wallpapers/SHA256SUMS.masters`                                                                    | The twenty wallpapers' 1024 × 768 24-bit BMPs (`Dusk.bmp`, `Dusk Light.bmp`, `Dusk Stepped.bmp`, … five palettes, dark and light, smooth and stepped) rendered with Python alone, byte for byte what `scripts/render-wallpapers.mjs` writes, and the hashes of the BMPs, the twenty SVG masters in `assets/wallpapers/` and the script       |
| `sounds/render.py`, `sounds/SHA256SUMS`, `sounds/SHA256SUMS.masters`                                                                                | The synthesizer for the 16 sounds of the Afterglow sound scheme and its registry file (standard library only), and the hashes of the 17 files and of the script. See [reactos-desktop-sounds.md](../docs/reactos-desktop-sounds.md)                                                                                                          |
| `style/build.sh`                                                                                                                                    | `gen.py`, then `llvm-rc` and `lld-link /Brepro` into a resource-only x86 DLL; `--schemes` refreshes the `.reg` files, `--scrollbars` themes the scroll bars                                                                                                                                                                                  |
| `style/agconsole.py`, `style/render-console.py`                                                                                                     | The console colour table, screen colours and the registry text for each scheme (drawn from the palette), and the renderer of `docs/images/afterglow-console-palettes.png`                                                                                                                                                                    |
| `schemes/*.reg`, `schemes/apply-scheme.cmd`                                                                                                         | One generated registry file per scheme (title, desktop, selection and console colours), and a script that imports one                                                                                                                                                                                                                        |
| `install/afterglow-original.reg`                                                                                                                    | Selects the style (Dusk), sets the caption metrics; its generated block carries Dusk's desktop, selection and console colours                                                                                                                                                                                                                |
| `pointers/gen-cursors.py`, `pointers/patch-user32.py`, `pointers/afterglow-pointers.reg`                                                            | The pointer generator, the `user32.dll` patch tool and the pointer scheme registry file                                                                                                                                                                                                                                                      |
| `pointers/SHA256SUMS`, `SHA256SUMS.user32`                                                                                                          | The hashes of the 96 generated pointer files (three sets of 30 pointers and two animated) and of the patched `user32.dll`                                                                                                                                                                                                                    |
| `pointers/svg/*.svg`                                                                                                                                | Vector masters of the 14 pointers (reference art, generated by `gen-cursors.py --svg`; the shipped pointers are raster)                                                                                                                                                                                                                      |
| `logon/*.svg`, `logon/render.py`, `logon/SHA256SUMS`, `SHA256SUMS.masters`                                                                          | The logon banner and bar masters, the renderer that makes the 413 × 72 and 413 × 5 BMPs, and the hashes of the masters and the BMPs                                                                                                                                                                                                          |
| `boot/boot-logo.svg`, `boot/copyright.svg`, `boot/gen_copyright.py`, `boot/palette.json`, `boot/render.py`, `boot/SHA256SUMS`, `SHA256SUMS.masters` | The boot logo master and its 16-colour palette, the renderer that makes the 414 × 366 bitmaps and Afterglow's 153 × 26 copyright bitmap, and the hashes of the masters and the bitmaps                                                                                                                                                       |
| `start/*.svg`, `start/render.py`, `start/SHA256SUMS`, `start/SHA256SUMS.masters`                                                                    | The Start orb and menu banner masters, the renderer that makes the 25 × 20 and 21 × 233 DIBs, and the hashes of the masters and the DIBs                                                                                                                                                                                                     |
| `appearance/theme-preview.svg`, `appearance/render.py`, `appearance/SHA256SUMS`, `appearance/SHA256SUMS.masters`                                    | The Appearance-page preview master, the renderer that makes the 180 × 163 24-bit BMP, and the hashes of the master, the renderer and the BMP                                                                                                                                                                                                 |
| `appearance/preview-template.svg`, `appearance/gen_previews.py`                                                                                     | The template and the generator behind the ten palette previews (`afterglow-preview-<palette>[-light].bmp`, 180 × 163, five palettes in a dark and a light mode), with the sky sampled from each palette's wallpaper and every other colour from its scheme in `style/agdraw.py`                                                              |
| `themes/gen_themes.py`, `themes/render.py`, `themes/SHA256SUMS`, `themes/SHA256SUMS.masters`                                                        | The ten Windows-format `.theme` files (`dusk.theme`, `dusk-light.theme` and so on): each names the style, one of its colour schemes, the palette's wallpaper and the Afterglow pointer scheme. `render.py OUT_DIR` writes them, and the hashes record them                                                                                   |
| `dialogs/gen_dialogs.py`, `dialogs/outline.py`, `dialogs/*.svg`, `dialogs/render.py`, `dialogs/SHA256SUMS`, `dialogs/SHA256SUMS.masters`            | The About banner and the Shut Down and Log Off dialogs' background, mark and button strips: the generator (and its font outliner), the masters, the renderer that makes the 24-bit BMPs, and the hashes                                                                                                                                      |
| `setup/gen_setup.py`, `setup/*.svg`, `setup/render.py`, `setup/test_setup.py`, `setup/SHA256SUMS`, `setup/SHA256SUMS.masters`                       | The Setup watermark, the Setup header mark and the live first-page logo: the generator, the three masters, the renderer that makes the five bitmaps, the tests and the hashes                                                                                                                                                                |
| `cards/gen_cards.py`, `cards/*.svg`, `cards/faces/`, `cards/render.py`, `cards/SHA256SUMS`, `cards/SHA256SUMS.masters`                              | The card back, the empty-pile marks and the faces for `cards.dll`: the generators, the masters (with two review-only backs and two review-only face sets), the renderer that makes the 24-bit BMPs, and the hashes                                                                                                                           |
| `avi/gen_avi.py`, `avi/SHA256SUMS`, `avi/SHA256SUMS.masters`                                                                                        | The generator of the file copy and delete animations (`shell32.dll` AVI resources 160, 161, 167, 168 and 164, 169): it draws every frame as SVG, renders it with rsvg-convert and writes the 272 × 60, 8-bit RLE8 AVI files, and the hashes of the two files and the generator. See [reactos-desktop-avi.md](../docs/reactos-desktop-avi.md) |
| `SHA256SUMS`                                                                                                                                        | The hashes of the default build (654,848 bytes) and of the `--scrollbars` build (747,008 bytes)                                                                                                                                                                                                                                              |

## Build and check

Needs Python 3 with numpy and Pillow 13.0.0, `llvm-rc` and `lld-link` (LLVM; on Ubuntu the `llvm`, `lld` and `clang` packages, since `llvm-rc` runs `clang` as its preprocessor). The style hashes were identical with LLVM 18 and LLVM 23. `style/render.py` needs the same tools: Python with numpy and Pillow, `llvm-rc`, `lld-link` and `clang` on `PATH` (it takes about a second). `bun run check:desktop` also redraws the pointers and compares them with `pointers/SHA256SUMS` (and the SVG masters with `pointers/svg/`).

```sh
bash desktop/style/build.sh desktop/build            # the style is desktop/build/afterglow.msstyles
bash desktop/style/build.sh desktop/build --schemes  # also refreshes desktop/schemes/*.reg
bash desktop/style/build.sh desktop/build --scrollbars  # the Afterglow scroll bars instead of the classic ones
bun run check:desktop                                # rebuild both and the pointers, then compare with the SHA256SUMS files and schemes/*.reg
```

The built style stays out of git (`desktop/build/` is ignored); the build is reproducible (`/Brepro`), so the same sources give the same bytes and `SHA256SUMS` is the record. The `check:desktop` script is not part of `bun run validate` because it needs the LLVM tools; the `Desktop style` CI job runs it, and releases ship the result (`docs/desktop-release-assets.md`).

## Scroll bars

The default style draws classic Windows scroll bars; `--scrollbars` builds the Afterglow ones (dusk thumbs, gold hot states) from the same generator, with `SHA256SUMS` recording both builds. `uxtheme` has no classic fallback for a window's own scroll bars (without a `SCROLLBAR` class a themed window gets no arrow buttons and its thumb leaves trails), so the default build carries a classic-looking class instead: `style/ini/scroll-classic.ini` and the `classic_*` drawing in `style/agart.py`. See `docs/reactos-desktop-colour-schemes.md`.

## Pointers

`pointers/gen-cursors.py` draws the 14 Afterglow mouse pointers at the standard size (generated, not in git; `pointers/SHA256SUMS` is the record), `pointers/render.py OUT_DIR` runs it for tools that render art by folder, `pointers/afterglow-pointers.reg` adds the "Afterglow" scheme to Control Panel, Mouse, and `pointers/patch-user32.py` makes them the system pointers by patching a copy of ReactOS 0.4.16's `user32.dll` (ReactOS ignores pointer schemes). The tool never ships a patched binary. See `docs/reactos-desktop-pointers.md`.

![The Afterglow pointers on a dark and on a cream background: enlarged four times, then at true size. In order: arrow, help, working, busy, crosshair, text, unavailable, vertical resize, horizontal resize, two diagonal resizes, move, up arrow, hand, then a second frame of working and of busy.](../docs/images/afterglow-pointers.png)

_The Afterglow pointers at 4× and at true size, on the dark desktop and on cream._

`pointers/render-preview.py` redraws that sheet (`python3 desktop/pointers/render-preview.py docs/images/afterglow-pointers.png`), and `bun run check:desktop` checks that the committed PNG still has the pixels the generator draws.

```sh
python3 desktop/pointers/gen-cursors.py desktop/build/pointers
python3 desktop/pointers/patch-user32.py USER32_COPY desktop/build/pointers USER32_PATCHED
```

## Logon banner

`logon/banner-a.svg` and `logon/bar.svg` are the vector masters of the art at the top of the ReactOS logon boxes, and `logon/render.py` renders them to the 24-bit 413 × 72 and 413 × 5 BMPs `msgina.dll` loads (needs `rsvg-convert` and Pillow). The patch into the DLL is not made here. See `docs/reactos-desktop-logon.md`.

![The Afterglow logon banner and bar at twice their size.](../docs/images/afterglow-logon-banner.png)

## Boot logo

`boot/boot-logo.svg` is the vector master of the logo on the ReactOS kernel boot screen, `boot/palette.json` is the 16-colour palette of that whole screen, and `boot/render.py` renders the master to the 414 × 366 bitmap the kernel resource needs, uncompressed and RLE4 (needs `rsvg-convert` and Pillow). It also renders `boot/copyright.svg`, Afterglow's own copyright line for the bottom right of the screen, to a 153 × 26 RLE4 bitmap in the same palette. The patch into the kernel is not made here. See `docs/reactos-desktop-boot.md`.

![The Afterglow boot logo at twice its size.](../docs/images/afterglow-boot-logo.png)

## Icons

`icons/gen_e.py` (with `icons/folders_g.py`, the folder family it imports, `icons/gen_v2.py`, `icons/gen_v3.py`, `icons/gen_v4.py`, `icons/gen_v5.py` and `icons/gen_v6.py`, the icons added in v2, the dialog pictures of v3, the full image's art of v4, the namespace, registry and dialog art of v5 and the Folder Options, device, toolbar, Applications Manager and Mouse Keys art of v6, and `icons/hint16_v2.py`, the hand-tuned 16 px frames) draws the 252 Afterglow icons as SVG masters (`icons/svg/`, committed; `icons/sheet.svg` is the contact sheet), `icons/arrows.py` draws the shortcut arrow masters (`icons/arrow/`), and `icons/render.py` renders them to `.ico` files with 16, 32 and 48 px frames, one-frame 24 px `.ico` files for the 75 icons with a 24 px profile (`ico24/`), the Go button's 20 × 20 bitmap (`bmp/go.bmp`), the toolbar strips `icons/strips.py` composes and the panels `icons/gen_panels.py` draws as vector masters (`icons/panels/`: the Taskbar Properties previews, the wizard art, the monitor and the tray meter), all as `bmp/NAME.bmp`, and PNGs (needs `rsvg-convert` and Pillow). `icons/contact.py` draws the system contact sheet from the render, and `icons/compare16.py` the before-and-after sheet of the hand-tuned 16 px frames. `icons/map.json` maps each icon id to the ReactOS icon group or toolbar cell it replaces, with only verified ids filled in. `icons/SHA256SUMS` records the `.ico` files and `icons/SHA256SUMS.masters` the masters, and `bun run check:desktop` checks both. See `docs/reactos-desktop-icons.md`.

```sh
python3 desktop/icons/render.py desktop/build/icons
python3 desktop/icons/contact.py desktop/build/icons docs/images/afterglow-icons-contact.png
```

## Start orb and menu banner

`start/orb.svg` and `start/banner.svg` are the vector masters of the Start button orb (bitmap 143) and the Start menu banner (bitmap 158) in `explorer.exe`, and `start/render.py` renders them to the resource-ready DIBs (needs `rsvg-convert` and Pillow). The orb keeps a margin inside the 20 × 20 square explorer shows. The patch into the explorer is not made here. See `docs/reactos-desktop-start.md`.

![The Afterglow Start orb and menu banner.](../docs/images/afterglow-start.png)

## Appearance-page preview

`appearance/theme-preview.svg` is the vector master of the picture the Setup Appearance page shows for the Afterglow style (180 × 163, in the place of the stock `thm*.bmp` previews), and `appearance/render.py` renders it to a 24-bit BMP (needs `rsvg-convert` and Pillow). See `docs/reactos-desktop-appearance.md`.

![The Afterglow Appearance preview at 1x and 2x.](../docs/images/afterglow-appearance.png)

## SVG masters

The pointers that ship are the 32 × 32 raster files from the generator. `desktop/` also holds vector masters of the same 14 pointers in `pointers/svg/`, drawn from the same shape definitions (polygons, circles and strokes) in a 32 × 32 viewBox, so the art survives a larger size or a new target. They are reference art: raster is what ships (`.cur`, `.ani`, and the sheet above), vector is the scalable source.

| ![Arrow pointer, vector master](pointers/svg/afterglow-arrow.svg) | ![Help pointer, vector master](pointers/svg/afterglow-help.svg) | ![Working pointer, vector master](pointers/svg/afterglow-working.svg) | ![Busy pointer, vector master](pointers/svg/afterglow-busy.svg) | ![Crosshair pointer, vector master](pointers/svg/afterglow-cross.svg) | ![Text pointer, vector master](pointers/svg/afterglow-ibeam.svg) | ![Unavailable pointer, vector master](pointers/svg/afterglow-no.svg) |
| ----------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------------- | ---------------------------------------------------------------- | -------------------------------------------------------------------- |
| Arrow                                                             | Help                                                            | Working                                                               | Busy                                                            | Crosshair                                                             | Text                                                             | Unavailable                                                          |

| ![Resize vertical pointer, vector master](pointers/svg/afterglow-size-ns.svg) | ![Resize horizontal pointer, vector master](pointers/svg/afterglow-size-we.svg) | ![Resize NW-SE pointer, vector master](pointers/svg/afterglow-size-nwse.svg) | ![Resize NE-SW pointer, vector master](pointers/svg/afterglow-size-nesw.svg) | ![Move pointer, vector master](pointers/svg/afterglow-move.svg) | ![Up arrow pointer, vector master](pointers/svg/afterglow-up.svg) | ![Hand pointer, vector master](pointers/svg/afterglow-hand.svg) |
| ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | --------------------------------------------------------------- | ----------------------------------------------------------------- | --------------------------------------------------------------- |
| Resize vertical                                                               | Resize horizontal                                                               | Resize NW-SE                                                                 | Resize NE-SW                                                                 | Move                                                            | Up arrow                                                          | Hand                                                            |

_The vector masters, rendered by your browser (not the shipped raster)._

- **Idealised, not pixel-identical.** The raster reduces from 8× supersampling and filters its rim, halo and highlight; the SVG says the same with strokes and a few translucent layers. At 32 × 32 the two overlap about 87% on average (the diagonal resizes, the move pointer and the crosshair differ most, in rim shape and edge pixels).
- **Hot spot.** Each file carries `data-hotspot="x,y"` and says it in its `<title>` and `<desc>`, in the pointer's own pixel grid.
- **Animations.** `afterglow-working-animated.svg` and `afterglow-busy-animated.svg` turn the travelling arc with SMIL (eight steps, 0.1 s each, as in the `.ani` files). The eight frames of each are in `pointers/svg/frames/`.
- **Generated.** `python3 desktop/pointers/gen-cursors.py OUT_DIR --svg desktop/pointers/svg` rewrites them, and `bun run check:desktop` regenerates and compares them with the committed files. Edit the generator, not the SVGs.

## Dialog art

`dialogs/gen_dialogs.py` draws the masters of the About banner (413 × 72) and of the Shut Down and Log Off dialogs' background (312 × 198), mark (48 × 40) and button strips (33 × 330 and 33 × 231), and `dialogs/render.py` renders them to the 24-bit BMPs `shell32.dll` and `msgina.dll` load (needs `rsvg-convert` and Pillow; the generator also needs DejaVu Sans for the banner's type). `icons/map.json`'s `bitmaps` list names each resource. See `docs/reactos-desktop-dialogs.md`, and `docs/reactos-stock-art-survey.md` for the survey of what ReactOS still showed in stock art.

![The Afterglow Shut Down and Log Off dialogs and the About banner at twice their size.](../docs/images/afterglow-dialogs.png)

```sh
python3 desktop/dialogs/render.py desktop/build/dialogs
```

## Setup art

`setup/gen_setup.py` draws the masters of the Setup watermark (164 × 400), the Setup header mark (49 × 49) and the live first-page logo (320 × 159), and `setup/render.py` renders them to the exact bitmaps (the live logo as a colour bitmap and an 8-bit alpha mask). See [docs/reactos-desktop-setup.md](../docs/reactos-desktop-setup.md).

![The Afterglow Setup watermark, header mark and live logo at 1× and 2×.](../docs/images/afterglow-setup.png)

```sh
python3 desktop/setup/render.py desktop/build/setup
```

## Card art

`cards/gen_cards.py` draws the masters of the card back that replaces the one carrying the ReactOS logo (`cards.dll` 54) and of the empty-pile marks on the proposed dusk felt (67 and 68), `cards/faces/gen_faces.py` the 52 faces, the free-cell card and the joker (1 to 53 and 66), all 72 × 112, and `cards/render.py` renders them to the 24-bit BMPs (needs `rsvg-convert` and Pillow). `icons/map.json`'s `bitmaps` list names each resource and its `colours` list the felt colour in `sol.exe` and `spider.exe`. See `docs/reactos-desktop-cards.md`.

![A Solitaire and a Spider table on the dusk felt with the Afterglow card faces and back, at twice their size.](../docs/images/afterglow-cards.png)

```sh
python3 desktop/cards/render.py desktop/build/cards
```
