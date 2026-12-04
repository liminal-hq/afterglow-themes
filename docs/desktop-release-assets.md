# Desktop release assets

Every release attaches two zips for the desktop, next to the editor and terminal themes, and lists both in `SHA256SUMS`.

## Wallpapers

`afterglow-wallpapers-vX.Y.Z.zip` holds the 20 SVG wallpapers from `assets/wallpapers/` (five palettes, dark and light, stepped and smooth) and the licence files. The PNG and BMP renders are not shipped; `bun run render:wallpapers` makes them from the SVGs. See [desktop-wallpapers.md](desktop-wallpapers.md).

## ReactOS desktop

`afterglow-reactos-desktop-vX.Y.Z.zip` unpacks into one `afterglow-reactos-desktop-vX.Y.Z/` folder:

- `style/afterglow.msstyles`, the default build with classic scroll bars
- `style-scrollbars/afterglow.msstyles`, the build with the Afterglow scroll bars. Both files have the same name because the style registry entries name `afterglow.msstyles`, so use one or the other
- `schemes/`, the eight colour schemes as `.reg` files and `apply-scheme.cmd`, and `install/afterglow-original.reg`, which selects the style and sets the caption metrics. See [reactos-desktop-colour-schemes.md](reactos-desktop-colour-schemes.md)
- `pointers/`, the 14 `.cur` and two `.ani` pointers, `afterglow-pointers.reg` and `patch-user32.py` with its hash list. The zip never carries a patched `user32.dll`: you patch your own copy. See [reactos-desktop-pointers.md](reactos-desktop-pointers.md)
- `logon/`, the Afterglow logon banner and bar: the SVG masters (`banner-a.svg`, `bar.svg` and the fallback `banner-b.svg`), the two BMPs rendered from them (`afterglow-banner.bmp`, 413 × 72, and `afterglow-bar.bmp`, 413 × 5, both 24-bit), 2× and 4× PNG previews and the hash lists. The zip carries no patched `msgina.dll`. See [reactos-desktop-logon.md](reactos-desktop-logon.md)
- `boot/`, the Afterglow boot logo: the SVG master and `palette.json`, the two bitmaps rendered from them (`afterglow-logo-4bit.bmp` and `afterglow-logo-rle4.bmp`, 414 × 366, 16 colours), 1× and 2× PNG previews, a size report and the hash lists. The zip carries no patched kernel. See [reactos-desktop-boot.md](reactos-desktop-boot.md)
- `start/`, the Afterglow Start orb and menu banner: the SVG masters (`orb.svg` and `banner.svg`), the two resource-ready DIBs rendered from them (`start-orb.dib`, 25 × 20, 32-bit with alpha, and `start-banner.dib`, 21 × 233, 24-bit), the same bytes behind a file header as `start-orb.bmp` and `start-banner.bmp` (the form the fork's art sync copies whole), PNG previews and the hash lists. The zip carries no patched `explorer.exe`. See [reactos-desktop-start.md](reactos-desktop-start.md)
- `dialogs/`, the Afterglow dialog art: the SVG masters (`about-banner.svg`, `shutdown-bg.svg`, `shutdown-mark.svg`, `shutdown-strip.svg` and `logoff-strip.svg`), the five 24-bit BMPs rendered from them (`about-banner.bmp`, 413 × 72; `shutdown-bg.bmp`, 312 × 198; `shutdown-mark.bmp`, 48 × 40; `shutdown-strip.bmp`, 33 × 330; `logoff-strip.bmp`, 33 × 231) and the hash lists. The zip carries no patched `shell32.dll` or `msgina.dll`. See [reactos-desktop-dialogs.md](reactos-desktop-dialogs.md)
- `setup/`, the Afterglow Setup art: the SVG masters (`setup-watermark.svg`, `setup-header.svg` and `live-logo.svg`), the five bitmaps rendered from them (`setup-watermark.bmp`, 164 × 400, 24-bit; `setup-watermark-8bit.bmp`, the 8-bit fallback; `setup-header.bmp`, 49 × 49; `live-logo.bmp`, 320 × 159; `live-logo-mask.bmp`, its 8-bit alpha) and the hash lists. The zip carries no patched `syssetup.dll`, `reactos.exe` or `userinit.exe`. See [reactos-desktop-setup.md](reactos-desktop-setup.md)
- `cards/`, the Afterglow card art: the SVG masters (`card-back-sunset.svg`, `card-x.svg`, `card-o.svg` and the two review-only backs in `alternatives/`), the three 24-bit 72 × 112 BMPs rendered from them (`card-back-sunset.bmp`, `card-x.bmp` and `card-o.bmp`) and the hash lists. The zip carries no patched `cards.dll`, `sol.exe` or `spider.exe`. See [reactos-desktop-cards.md](reactos-desktop-cards.md)
- `appearance/`, the Afterglow Appearance-page preview: the SVG master (`theme-preview.svg`), the 180 × 163 24-bit BMP rendered from it (`afterglow-preview.bmp`) and the hash lists. The zip carries no patched `syssetup.dll`. See [reactos-desktop-appearance.md](reactos-desktop-appearance.md)
- `icons/`, the 252 icons and the shortcut arrow as `ico/ID.ico` (16, 32 and 48 px frames, 32-bit alpha; `ico/arrow.ico` replaces shell32 group 30) and `png/ID-SIZE.png`, the one-frame 24 px frames in `ico24/`, the Explorer address bar's Go button as `bmp/go.bmp` (20 × 20, 32-bit with straight alpha, for `browseui.dll` 230 and 231), the toolbar strips and panels as `bmp/NAME.bmp`, the SVG masters in `svg/`, `arrow/` and `panels/` they are drawn from, `map.json` (which ReactOS icon each id replaces, with the verified resource ids and the rest null) and the hash lists. See [reactos-desktop-icons.md](reactos-desktop-icons.md)
- `SHA256SUMS` for the two styles, `README.md`, `PROVENANCE.md`, the docs pages above with the pointer, logon banner, boot logo, Start art, dialog art, card art, Appearance preview, icon sheet and arrow images they show (`docs/images/`) and the licence files

## How the zips are built

`bun run bundle` builds both zips with the rest of the release. The ReactOS zip is drawn from source at bundle time, so the machine needs Python 3 with numpy and Pillow, `llvm-rc`, `lld-link` and `rsvg-convert`. Without them the bundle fails with a message naming what is missing. For a local run without those tools, set `AFTERGLOW_SKIP_REACTOS=1` to skip the ReactOS zip with a warning. CI and the release workflow never set it.

CI and the release workflow install the tools with the `.github/actions/desktop-tools` composite action: the `llvm`, `lld` and `clang` packages on `ubuntu-24.04` (`llvm-rc` runs `clang` as its preprocessor), `librsvg2-bin` for `rsvg-convert` (it draws the logon, boot, Start, icon and dialog SVG masters), and numpy 2.5.4 and Pillow 13.0.0 from pip. The `Desktop style` CI job runs `bun run check:desktop` with them on every pull request and push, and the release workflow runs the same check before it bundles.

The docs are written for the repository layout, so the bundle rewrites the links that leave `desktop/` to the zip layout (the desktop docs, `README.md` and the images they show), then fails if any relative link or image in a shipped markdown file does not resolve to a file inside the zip.

## Reproducibility

The `afterglow.msstyles` bytes in `desktop/SHA256SUMS` came out identical with LLVM 18 (Ubuntu 24.04) and LLVM 23 (the development machine), so they do not depend on the `llvm-rc` or `lld-link` version in that range. The logon BMP hashes depend on the `rsvg-convert` (librsvg and cairo) anti-aliasing as well as on Pillow, and were recorded with librsvg 2.63.4; the pointer hashes do depend on Pillow: they were recorded with 13.0.0, which is why CI pins it. If a newer Pillow or LLVM changes a hash, look at the output, then regenerate the sums and update the pin together.
