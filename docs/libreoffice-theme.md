# LibreOffice themes

Afterglow adds ten themes to LibreOffice 26.2 and later: the five palettes of the [Cinnamon themes](cinnamon-theme.md), each dark and light, such as **Afterglow Dusk** and **Afterglow Dusk Light**. They come as one extension, and work on Linux, Windows and macOS.

![LibreOffice Writer in Afterglow Dusk, then in Afterglow Dusk Light, on the matching Cinnamon themes.](images/afterglow-libreoffice.png)

_Writer in Afterglow Dusk and Afterglow Dusk Light, on the matching Cinnamon themes._

## Installing

Download `afterglow-libreoffice-vX.Y.Z.oxt` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and add it in **Tools > Extensions**, or run `bun run install:libreoffice` from a checkout with LibreOffice closed. Then open **Tools > Options > LibreOffice > Appearance**:

1. Choose a theme in the list.
2. Clear **Use white document background** to give the page the theme's colour too. With it on, the page stays white.
3. Turn on **Enable application theming** to colour the menus and toolbars. On a desktop with the matching Cinnamon theme they already have the colours, so leave it off.

If some toolbar icons are too dark to see on a dark theme, LibreOffice has chosen its light icon set. Under **Icons** on the same page, choose the dark Colibre set in place of **Automatic**.

LibreOffice may ask to restart. The installer adds the extension and never chooses a theme.

## What it changes

A theme colours what you see while you work, and never the document. Text with an automatic colour is light on a dark page and prints black on white. Text that a document gives a colour of its own keeps it, so dark text can be hard to read on a dark page.

- **The page** is the palette's window colour, on a desk one step away from it.
- **Gold** marks fields, the cell cursor and the headers of the selected cell. The cursor is a deeper shade of the accent, as close to it as the contrast of the cursor on the page and of the header text on the cursor allows.
- **Links** take the theme's link colour. Without that a link keeps the navy of its document style, which is lost on a dark page.
- **Code**, in the Basic, SQL and HTML editors, has the syntax colours of the [VS Code themes](vscode-theme.md), moved towards the text colour where a palette's page needs it for 4.5:1.

## How it is built

`scripts/build-libreoffice.mjs` writes the extension in `libreoffice/extension/`: a description, a manifest and `Afterglow.xcu`, which adds the themes to LibreOffice's settings. Colours come from `scripts/cinnamon-roles.mjs`. The bundler zips the folder as an `.oxt`.

`scripts/validate-libreoffice.mjs` checks that each theme sets every colour in `scripts/libreoffice-theme-keys.json`, and the contrast of text, code and marks. That list was read from the `org.openoffice.Office.UI` schema of LibreOffice 26.2.7, in `share/registry/main.xcd`. Refresh it when LibreOffice adds colours.

Check changes by eye with a scratch profile, never your own: `node scripts/install-libreoffice.mjs --profile <dir>`, then `soffice -env:UserInstallation=file://<dir>`.

## What was verified

With LibreOffice 26.2.7 in nested Cinnamon sessions and scratch profiles: the extension installs, its themes are in the list, and choosing one there works. Writer and Calc were checked by eye in Afterglow Dusk and Afterglow Dusk Light, with a field, a link, a misspelling and a selected cell.

Not checked yet: the other eight themes, Impress, Draw and the Basic editor, tracked changes and comments, **Enable application theming** on a desktop without an Afterglow theme, and Windows and macOS.
