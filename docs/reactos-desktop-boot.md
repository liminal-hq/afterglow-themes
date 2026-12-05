# ReactOS desktop boot logo

![The Afterglow boot logo at twice its size: concentric bands from night blue through dusk violet to rose, a gold sun half set on a pale gold horizon line, the word Afterglow in cream and the line "FOR REACTOS" in gold beneath it.](images/afterglow-boot-logo.png)

_The logo at 2× (828 × 732), through the colours the boot screen shows._

The art for the ReactOS 0.4.16 kernel boot screen: the logo in the middle of the screen while the system starts and on the "safe to turn off" screen. `ntoskrnl.exe` holds it as a 16-colour bitmap resource compressed with RLE4, and the Afterglow version is drawn here as a vector master and rendered by script to exactly the size, colours and format that resource uses.

## The master

`desktop/boot/boot-logo.svg` is drawn at 4× the 414 × 366 bitmap, 1656 × 1464, with the artwork written in bitmap pixels inside one `scale(4)` group. It holds ten concentric sky bands from the night blues to rose, a half-set gold sun with a lit cap, a pale gold horizon line, two dusk glow sheets under it, the word Afterglow in a light face and the line "FOR REACTOS" in small tracked capitals. Every fill is one of the 16 palette entries, so the render snaps cleanly to them. The text is outlined from Noto Sans Light and Medium, so rendering needs no font, and the master has no scripts and no embedded bitmaps. The box where the kernel draws its progress bar stays empty.

`desktop/boot/palette.json` is the palette: 16 entries with their roles, the canvas size, the slot size and the progress bar's box.

## The palette

The 16 colours of the logo bitmap are the palette of the whole boot screen, because the kernel loads that one palette and shows everything through it. The progress bar fill is drawn in code in index 15 at (259, 352), up to 121 × 12. The bar frame is a separate bitmap that uses indices 0, 2, 3, 6, 8, 9, 10, 12, 14 and 15. The line at the bottom is mostly index 13 and scrolls, and the copyright text is mostly index 15. The whole palette fades in over 12 steps of 15 ms. So the entries are in lightness order, and the roles below are fixed:

| Index | Stored    | Shown     | Role in the logo                                         | Other use on the boot screen |
| ----- | --------- | --------- | -------------------------------------------------------- | ---------------------------- |
| 0     | `#090e2a` | `#080f28` | The backdrop                                             | Bar frame, screen background |
| 1     | `#0d1336` | `#0f1037` | Outermost sky band                                       |                              |
| 2     | `#121741` | `#101740` | Near horizon glow sheet                                  | Bar frame                    |
| 3     | `#1a2050` | `#182050` | Sky band                                                 | Bar frame                    |
| 4     | `#1f2554` | `#1f2757` | Far horizon glow sheet and sky band                      |                              |
| 5     | `#2a3164` | `#283067` | Sky band                                                 |                              |
| 6     | `#35366a` | `#373768` | Sky band                                                 | Bar frame                    |
| 7     | `#42396c` | `#40386f` | Sky band                                                 |                              |
| 8     | `#523d6c` | `#503f6f` | Sky band                                                 | Bar frame                    |
| 9     | `#643f68` | `#673f68` | Rose sky band                                            | Bar frame                    |
| 10    | `#7a4562` | `#784760` | Innermost rose sky band                                  | Bar frame                    |
| 11    | `#b8893a` | `#b88838` | Not used by the logo; a deep gold the other bitmaps keep |                              |
| 12    | `#e89930` | `#e89830` | Not used by the logo; a gold the other bitmaps keep      | Bar frame                    |
| 13    | `#ffaa40` | `#ffa840` | The sun and the "FOR REACTOS" line                       | The scrolling line           |
| 14    | `#ffd08e` | `#ffd08f` | The sun's lit cap and the horizon line                   | Bar frame                    |
| 15    | `#fff3de` | `#fff0df` | The word Afterglow                                       | Progress fill, copyright     |

The bitmap's palette stores the design colours as they are, 8 bits a channel, the same bytes the booted spike used. The VGA DAC keeps only the top six bits of each channel, so the stored value is truncated, `dac = value >> 2`, not rounded. A QEMU capture of the booted spike shows the result: the 16 stored colours appeared as the "Shown" column, and that is exactly `(dac << 2) | (3 if dac is odd else 0)` for all 16 entries and all three channels. Rounding would give a different value for most entries (the stored green of the backdrop, `0e` = 14, has `dac` 3 under truncation and shows as `0f`, where rounding would give 4 and `10`). So the stored byte is not shifted or snapped: it stays the design value, and `palette.json` lists it as `rgb` with the six-bit value as `dac` and the captured colour as `shown`. The previews use the shown colours.

## The render

`desktop/boot/render.py OUT_DIR` draws the master with `rsvg-convert` at its own size, then averages each 4 × 4 block of pixels into one with a box filter. Each pixel then takes the palette entry nearest to it in six-bit space (the truncated values the DAC keeps): the smallest squared distance between six-bit values wins, and a tie goes to the lower index. There is no dither. The master is flat colour, so only its edges and text need a nearer colour, and a dither would swell the RLE4 runs past the slot. Last, the progress bar's box (x 138 to 277, y 328 to 365 in the logo, which is (251, 351) to (389, 389) on a 640 × 480 screen with the logo at (113, 23)) is forced to index 0. It writes:

| File                                             | What                                                                                                                                                                                  |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `afterglow-logo-rle4.bmp`                        | The bitmap the kernel resource needs: 414 × 366, 4-bit RLE4, a `BITMAPINFOHEADER`, the 16-entry palette, then bottom-up encoded runs with an end of line per row and an end of bitmap |
| `afterglow-logo-4bit.bmp`                        | The same bitmap uncompressed, rows bottom-up and padded to four bytes, for tools that do not read RLE4                                                                                |
| `afterglow-logo-1x.png`, `afterglow-logo-2x.png` | Previews at 414 × 366 and 828 × 732 through the colours the screen shows. They are not used by the system                                                                             |
| `afterglow-logo-report.txt`                      | The canvas, the indices used and the compressed size against the slot                                                                                                                 |

The resource is the part of the file from byte 14 on, the DIB without the 14-byte file header. The canvas is 414 × 366 because the "safe to turn off" screen draws the logo unclipped at (225, 114) and 415 × 366 is the most it can hold. The original resource is a 16,504-byte slot, and the compressed DIB is 11,288 bytes, 5,216 bytes under it, so the patch fits in place with room to spare. The render is deterministic: the headers carry no dates, pixel density or colour profile, so the same master gives the same bytes on every run.

The renderer fails when the master has a see-through pixel, when the RLE4 stream does not decode back to the bitmap, or when the DIB is larger than the slot. Needs `rsvg-convert` (the `librsvg2-bin` package) and Python 3 with Pillow. `bun run check:desktop` renders into a scratch folder and compares:

- **Masters.** `desktop/boot/SHA256SUMS.masters` holds the SHA-256 of the two SVGs, `gen_copyright.py` and `palette.json`.
- **Renders.** `desktop/boot/SHA256SUMS` holds the SHA-256 of the logo's two BMPs and the copyright's one. The BMPs are not in git; the hashes are the record, and the release zip carries the files.
- **Preview.** `images/afterglow-boot-logo.png` is compared by pixels with a fresh render, since PNG encoders differ.

`node --test scripts/render-boot.test.mjs` checks the canvas and palette, that the RLE4 stream draws the same pixels as the uncompressed bitmap, that the DIB fits the slot, that the progress box is clear and that two renders give the same bytes.

## Afterglow's copyright line

![Afterglow's copyright line at twice its size: "Afterglow additions © 2026" over "Liminal HQ", right-aligned, in cream on the backdrop.](images/afterglow-boot-copyright.png)

_The line at 2× (306 × 52), through the colours the screen shows._

ReactOS draws its own copyright, `copyright.bmp`, at the bottom left of the boot screen, and it stays as it is. Afterglow's line is a second bitmap for the bottom right, the same height and the same baseline and margin, so the two mirror each other: `afterglow-copyright-rle4.bmp` is 153 × 26, drawn with its right edge 22 px in and its bottom edge 20 px up, which puts it at (465, 434) on the 640 × 480 screen. That clears the logo (which ends at y 388), ReactOS's copyright (x 22 to 207) and the rotating line (from y 474).

`desktop/boot/copyright.svg` is the master, drawn at 4× (612 × 104) by `desktop/boot/gen_copyright.py` on the backdrop (index 0) in the cream of index 15, with the type outlined from DejaVu Sans through `desktop/dialogs/outline.py`, so rendering needs no font. The wording is "Afterglow additions © 2026" over "Liminal HQ": "additions" says what is Afterglow's, and the line names no licence and never says "All rights reserved", because the changes to ReactOS's files are under the GPL. To change the holder or the year, edit `LINES` in `gen_copyright.py`.

`render.py` draws it with the same box filter as the logo, then takes each pixel as index 15 where the type covers at least 43% of it and index 0 elsewhere. It uses only those two indices because the palette has no ramp between the backdrop and the cream, so a nearest-colour fringe would come out purple or gold. It writes `afterglow-copyright-rle4.bmp` (RLE4, 1,628 bytes of DIB, the logo's 16-entry palette; the screen shows every boot bitmap through the logo's palette), `afterglow-copyright-2x.png` and `afterglow-copyright-report.txt`. The kernel patch that draws it is not made here.

## The Christmas logo and the hibernate strip

`desktop/boot/boot-logo-xmas.svg` is the same logo with the sun in a red Santa hat, for the kernel's Christmas slot (`IDB_LOGO_XMAS`, shown from 20 to 31 December). It is Afterglow art only: no ReactOS orb, wordmark or hat. It keeps the logo's canvas (414 × 366), the progress bar's clear box and the wordmark, and it is drawn through `desktop/boot/palette-xmas.json`: `palette.json` with entry 10 turned from the rose innermost sky arc into the hat's red (`#c8323c`). The master draws that arc in entry 9's colour, so index 10 holds only the hat. Everything the kernel draws by index (the progress bar, the shutdown message, both copyright lines) uses the screen's palette, so on the Christmas screen the few pixels those bitmaps have at index 10 show red too. `render.py` writes `afterglow-logo-xmas-4bit.bmp`, `afterglow-logo-xmas-rle4.bmp`, the previews and `afterglow-logo-xmas-report.txt` beside the logo's, under the same slot.

`desktop/boot/hibernate.svg` (made by `gen_hibernate.py`) is the 278 × 15 strip ReactOS keeps as `IDB_HIBERNATE_BAR` and never draws: "Hibernating…" in the face of the copyright line and an empty box. `render.py` draws it with the indices 0, 13 and 15 only (cream type, gold frame) and writes `afterglow-hibernate-rle4.bmp`.

## Changing the master

Edit the SVG, keeping every fill on a palette entry and the progress box empty, then render and record the new hashes:

```sh
python3 desktop/boot/render.py desktop/build/boot
(cd desktop/boot && sha256sum boot-logo.svg boot-logo-xmas.svg copyright.svg hibernate.svg gen_copyright.py gen_hibernate.py palette.json palette-xmas.json > SHA256SUMS.masters)
(cd desktop/build/boot && sha256sum afterglow-logo-4bit.bmp afterglow-logo-rle4.bmp afterglow-copyright-rle4.bmp afterglow-logo-xmas-4bit.bmp afterglow-logo-xmas-rle4.bmp afterglow-hibernate-rle4.bmp > ../../boot/SHA256SUMS)
cp desktop/build/boot/afterglow-logo-2x.png docs/images/afterglow-boot-logo.png
cp desktop/build/boot/afterglow-copyright-2x.png docs/images/afterglow-boot-copyright.png
```

Changing a palette entry changes the whole screen, so check the bar frame, the copyright text and the scrolling line against the roles above before you do.

## The other boot bitmaps

`desktop/boot/gen_bitmaps.py` draws eight more bitmaps of `ntoskrnl.exe`'s boot screen as masters in `desktop/boot/bitmaps/` (flat pixel art at 4× in the palette's colours, and a separate outlined type layer where there is type, from DejaVu Sans through `desktop/dialogs/outline.py`), and `render.py` writes each as `afterglow-NAME-rle4.bmp`: 4-bit RLE4 with the logo's 16-colour table, at exactly the size of the stock file it replaces, because the kernel lays the screen out from those sizes. Pixels the art covers take the nearest palette colour; type takes its layer's ink wherever it covers at least 43% of a pixel (as the copyright line does, since the palette has no ramp from the backdrop to cream).

| File                                                       | Resource                                       | Size              | Where it shows                                                                                                                                                                                                                                                                                                      |
| ---------------------------------------------------------- | ---------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `afterglow-progress-rle4.bmp`                              | `IDB_PROGRESS_BAR` 21                          | 138 × 15          | The frame under the boot progress bar, at 251, 351. Its well (index 0, 121 × 12, 8 px in and one row down) is where the kernel fills the bar with cream.                                                                                                                                                            |
| `afterglow-line-rle4.bmp`                                  | `IDB_ROTATING_LINE` 20                         | 640 × 6           | The horizon glow the kernel slides along the bottom of the screen and wraps round; its ends are the backdrop, so there is no seam.                                                                                                                                                                                  |
| `afterglow-shutdown-rle4.bmp`                              | `IDB_SHUTDOWN_MSG` 3                           | 213 × 11          | "It is now safe to turn off your computer." in cream under the logo, at 213, 405.                                                                                                                                                                                                                                   |
| `afterglow-header-rle4.bmp`, `afterglow-footer-rle4.bmp`   | `IDB_WKSTA_HEADER` 6, `IDB_WKSTA_FOOTER` 7     | 640 × 55, 640 × 3 | The text-mode screen the debug and `/SOS` entries show: a dusk header with the Afterglow wordmark, "FOR REACTOS · UNOFFICIAL REMASTER" and a half-set sun, and a gold hairline above the footer.                                                                                                                    |
| `afterglow-hserver-rle4.bmp`, `afterglow-fserver-rle4.bmp` | `IDB_SERVER_HEADER` 14, `IDB_SERVER_FOOTER` 15 | 640 × 55, 640 × 2 | The same text-mode screen for the server product type, which the Live and Setup entries run as: the header of the workstation one, whose last row and background are index 6 (the screen the kernel fills for a server) instead of 7, and a footer of the same gold hairline at the stock server footer's two rows. |
| `afterglow-bar-rle4.bmp`                                   | `IDB_BAR_WKSTA` 8 and `IDB_BAR_DEFAULT` 4      | 22 × 9            | The square-cell animation the default progress bar mode does not use.                                                                                                                                                                                                                                               |

The text-mode header is the one bitmap the kernel draws with its own palette, and that palette becomes the screen's: the logo's 16 colours here, so the text-mode screen is dusk (`BV_COLOR_DARK_GRAY`, index 7, is the screen, `BV_COLOR_RED`, index 1, the footer) and the kernel's cream text (index 15) reads on it. A server fills `BV_COLOR_CYAN`, index 6, for the screen and draws its text in `BV_COLOR_LIGHT_CYAN`, index 14 (pale gold), so the server header ends on index 6 and the screen is a shade lighter than the workstation's. Text a driver draws in another `BV_COLOR_*` index lands on that index's dusk band instead.

Edit `gen_bitmaps.py`, then `python3 desktop/boot/gen_bitmaps.py desktop/boot/bitmaps`, render as above and record the new hashes. The fork's `scripts/check-boot-screen.py` needs no change, since every size is the stock one. `assets/afterglow/boot-frames.toml` measures the navy screen, the cream wordmark, the amber glow and the two copyright lines in the 640 × 480 `logo` stage, none of which these bitmaps touch (the progress frame sits inside the logo's index 0 box, and the line is in rows 474 to 479, below the checked regions); a stage for the frame and the line would be an addition, not a change. The "safe to turn off" screen and the text-mode screen are not captured by the boot run today.

## Branding

The logo is Afterglow's own art. It carries no ReactOS wordmark, logo or other ReactOS art, modified or not, and none was copied or traced. The only mention of ReactOS is the plain line "FOR REACTOS" in small type beneath the Afterglow name, which says what the art is for. Where a full name is wanted, in prose, use "Afterglow for ReactOS — unofficial remaster by Liminal HQ Labs", and keep "unofficial" in it. Afterglow is not affiliated with or endorsed by the ReactOS project.

## The backdrop seam

Index 0 is the backdrop of the whole boot screen and is stored as the design colour `#090e2a`, the colour of the logon desktop that follows. On the booted screen the DAC shows it as `#080f28`, measured in a capture, so the boot screen is one to two levels off the 8-bit logon desktop in two channels. The step is small, but look at the handover on a real boot before treating the match as exact.

## Patching it in

Nothing here changes a ReactOS file. Replacing bitmap 5 in `ntoskrnl.exe` (renamed `agntoskr.exe` in the remaster) happens in the `reactos-liminal` build, which owns the patched binaries and checks the input file against the ReactOS 0.4.16 hashes first (the 5,226,496-byte kernel, SHA-256 `832cedd7…8138ff`). It writes the DIB of `afterglow-logo-rle4.bmp` over the resource in place; the slot is larger than the DIB, so the rest of it is left alone. The release zip carries the BMPs, the palette and their hashes so that build can fetch them, and never a patched kernel.

The renderer was written from a spike that drew the same design directly in palette indices with 1-bit text and produced an 8,940-byte DIB. The master is a vector redraw of that design: the geometry is the same, but the text and the arc edges are anti-aliased in the master and snapped to the palette, so the bitmap is not byte for byte the spike's (about 2,200 of 151,524 pixels differ, nearly all on the text and the arc edges) and compresses to 11,288 bytes. The palette is the spike's, byte for byte, because those bytes are proven to boot and display.
