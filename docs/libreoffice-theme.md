# LibreOffice themes and icons

Afterglow adds ten themes to LibreOffice 26.2 and later: the five palettes of the [Cinnamon themes](cinnamon-theme.md), each dark and light, such as **Afterglow Dusk** and **Afterglow Dusk Light**. The Afterglow icons come with them, in a light and a dark version. It is all one extension, and works on Linux, Windows and macOS.

![LibreOffice Writer in Afterglow Dusk, then in Afterglow Dusk Light, on the matching Cinnamon themes.](images/afterglow-libreoffice.png)

_Writer in Afterglow Dusk and Afterglow Dusk Light, on the matching Cinnamon themes._

## Installing

Download `afterglow-libreoffice-vX.Y.Z.oxt` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and add it in **Tools > Extensions**, or run `bun run install:libreoffice` from a checkout with LibreOffice closed. Then open **Tools > Options > LibreOffice > Appearance**:

1. Choose a theme in the list.
2. Clear **Use white document background** to give the page the theme's colour too. With it on, the page stays white.
3. Turn on **Enable application theming** to colour the menus and toolbars. On a desktop with the matching Cinnamon theme they already have the colours, so leave it off.
4. Under **Icons**, choose **Afterglow (SVG)**, or **Afterglow (SVG + dark)** on a dark theme. Left on **Automatic**, LibreOffice may take the light Afterglow icons by itself, and on a dark theme some of those are too dark to see.

LibreOffice may ask to restart. The installer adds the extension and never chooses a theme. To go back to LibreOffice's own icons, choose one of the Colibre sets.

## What it changes

A theme colours what you see while you work, and never the document. Text with an automatic colour is light on a dark page and prints black on white. Text that a document gives a colour of its own keeps it, so dark text can be hard to read on a dark page.

- **The page** is the palette's window colour, on a desk one step away from it.
- **Gold** marks fields, the cell cursor and the headers of the selected cell. The cursor is a deeper shade of the accent, as close to it as the contrast of the cursor on the page and of the header text on the cursor allows.
- **Links** take the theme's link colour. Without that a link keeps the navy of its document style, which is lost on a dark page.
- **Code**, in the Basic, SQL and HTML editors, has the syntax colours of the [VS Code themes](vscode-theme.md), moved towards the text colour where a palette's page needs it for 4.5:1.

## The icons

![Calc's toolbars with the dark Afterglow icons, then Writer's with the light ones.](images/afterglow-libreoffice-icons.png)

The icons are [Colibre](https://creativecommons.org/publicdomain/zero/1.0/), LibreOffice's own icon theme, in Afterglow's colours: violet for its blue, gold for its orange, rose for its red, plum for its purple, and an indigo outline on cream paper. The drawings are unchanged, so every button is where you know it. Icons that show a choice of colour keep the colour they show.

Colibre is in the public domain (CC0). `libreoffice/upstream/` holds unmodified copies of its light and dark versions from LibreOffice 26.2.7, and `scripts/libreoffice-icons.mjs` recolours them from the `ICON_COLOURS` table when the extension is packed, so the result is never committed. When a new LibreOffice adds icons, replace the two zips with the ones in its `share/config` folder.

## How it is built

`scripts/build-libreoffice.mjs` writes the extension in `libreoffice/extension/`: a description, a manifest, `Afterglow.xcu`, which adds the themes to LibreOffice's settings, and `Paths.xcu`, which tells it where the icons are. Colours come from `scripts/cinnamon-roles.mjs`. The bundler and the installer add the icons and zip it all as an `.oxt`.

`scripts/validate-libreoffice.mjs` checks that each theme sets every colour in `scripts/libreoffice-theme-keys.json`, and the contrast of text, code and marks. That list was read from the `org.openoffice.Office.UI` schema of LibreOffice 26.2.7, in `share/registry/main.xcd`. Refresh it when LibreOffice adds colours.

Check changes by eye with a scratch profile, never your own: `node scripts/install-libreoffice.mjs --profile <dir>`, then `soffice -env:UserInstallation=file://<dir>`.

## What was verified

With LibreOffice 26.2.7 in nested Cinnamon sessions and scratch profiles: the extension installs, its themes are in the list, and choosing one there works. Writer and Calc were checked by eye in Afterglow Dusk and Afterglow Dusk Light, with a field, a link, a misspelling and a selected cell, and with the matching icons.

Not checked yet: the other eight themes, Impress, Draw and the Basic editor, tracked changes and comments, **Enable application theming** on a desktop without an Afterglow theme, and Windows and macOS.
