# Cinnamon and GTK 3 themes, and the icons

Afterglow ships ten desktop themes for [Cinnamon](https://github.com/linuxmint/cinnamon), the Linux Mint desktop: the five palettes of the ReactOS desktop in `desktop/`, each dark and light. Every theme covers the shell (panel, menus, calendar, notifications and dialogs), the window borders and GTK 3 apps. They bring the character of the ReactOS desktop to Cinnamon, built from Cinnamon's own parts.

| Theme                | Focused title bar                   | Accent    | Surfaces          |
| -------------------- | ----------------------------------- | --------- | ----------------- |
| `Afterglow-Dusk`     | Navy to rose                        | Gold      | Indigo-black      |
| `Afterglow-Ember`    | Aubergine to burnt orange and coral | Pale gold | Warm brown-black  |
| `Afterglow-Aurora`   | Teal-navy through teal to violet    | Mint      | Blue-black        |
| `Afterglow-Graphite` | Charcoal to warm grey               | Gold      | Near-neutral grey |
| `Afterglow-Indigo`   | Indigo through violet to blue       | Peach     | Violet-blue black |

![Ember, Aurora, Graphite and Indigo, dark on the left and light on the right, each with its own wallpaper.](images/afterglow-cinnamon-palettes.png)

_From the top: Ember, Aurora, Graphite and Indigo, with their wallpapers from `assets/wallpapers/`._

Each has a light version with `-Light` on the end of its name: a pale title bar in the same family, over surfaces with the same cast.

![The Nemo file manager in Afterglow-Dusk and Afterglow-Dusk-Light, with the red folders of Afterglow-Red.](images/afterglow-cinnamon.png)

_Nemo in both themes, with the `Afterglow-Red` icons._

## How a theme is laid out

A theme is a folder, with a subfolder for each toolkit:

- `index.theme` holds the name and which parts the theme sets.
- `cinnamon/cinnamon.css` is the shell stylesheet, next to the SVG art it uses.
- `gtk-3.0/gtk.css` styles GTK 3 apps and the window borders. Cinnamon 6.8 draws a window border as a GTK header bar, so there is no separate border theme.
- `gtk-3.0/gtk-dark.css`, in the light themes only, is a copy of the same palette's dark theme for an app that asks for a dark window.
- `thumbnail.png`, in each of those folders, is the preview that System Settings > Themes shows. `scripts/cinnamon-thumbnails.mjs` draws it from the theme's own colours.

Both stylesheets start with an `@import` of the stock one (Cinnamon's `/usr/share/cinnamon/theme/cinnamon.css`, and the Adwaita theme inside the GTK library) and then override what Afterglow recolours. Nothing is copied from either, and a class that a later version adds still gets the stock style.

## What the colours mean

These are Dusk's colours. The other palettes keep the roles and change the hue: the accent stands where gold does, the selection takes a step of the title bar ramp, and the careful colour is the ReactOS close button's.

- **Gold is "on" or "go".** The active window on the panel, a switch, a tick, the default button, today in the calendar.
- **Violet is "selected".** A row, a menu item, highlighted text.
- **Rose is "careful".** A destructive button, the close button and the power button under the pointer.
- **The ramp marks the focused window.** It appears on title bars and header bars and nowhere else. An unfocused window keeps only a hint of it: a faint copy of the ramp in the dark theme, and a flat lavender tint in the light one.

Pop-ups are nearly opaque, so they stay readable without background blur. The light theme draws thin gold shapes (sliders, progress bars, focus rings) in the deep orange `#b45309`, because plain gold is too faint on paper.

`scripts/cinnamon-roles.mjs` holds every colour. The ramps are the ones in `desktop/style/agdraw.py`, and a test compares the two. A palette there is the ReactOS colour scheme's ramp, accent and close button, plus what that scheme leaves to classic cream. The surfaces and text are Dusk's own, turned to the palette's hue at the same lightness, so all five have the same depth.

## Cinnamon's CSS

Cinnamon's stylesheets use a small part of CSS, and three limits shape the generator:

- **Gradients have two stops.** The corner glows and the panel's horizon line are SVG files.
- **A background picture is anchored at the top left.** The menu's glow is drawn much wider than a menu so that its bottom-left corner always shows. The calendar's glow is drawn to the proportions of the calendar with its event list, and is mostly cropped when the event list is hidden.
- **A selector list takes the weight of its last match.** In standard CSS each selector has its own weight. In Cinnamon a strong selector followed by a weak one can lose to the stock rule, so the generator writes every list weakest first.

## The icons

`Afterglow` is an icon theme for both desktop themes, and it works on any Linux desktop. It uses the drawings of the [ReactOS desktop icons](reactos-desktop-icons.md): `scripts/cinnamon-icons.mjs` maps each one to the names Linux apps ask for, with the hand-drawn 16 px version where there is one. Two folders that the ReactOS set lacks, Downloads and Templates, are the plain folder with a glyph added.

It covers what the desktop itself shows: folders, drives and devices, file types, menu categories, most System Settings panels, dialog symbols, and basic tools such as the calculator, terminal and text editor. Everything else comes from Mint-Y, then Adwaita:

- **App logos** stay as their makers drew them.
- **Symbolic icons**, the one-colour ones in toolbars, side bars and the panel, already take the theme's text colour.

### Folder colours

The folders are gold. To have another colour, choose one of these icon themes in place of `Afterglow`:

| Icon theme         | Folders                         |
| ------------------ | ------------------------------- |
| `Afterglow-Red`    | Afterglow's rose-red, `#f43f5e` |
| `Afterglow-Purple` | Violet, `#a78bfa`               |
| `Afterglow-Blue`   | Blue, `#60a5fa`                 |
| `Afterglow-Cyan`   | Cyan, `#22d3ee`                 |
| `Afterglow-Green`  | Green, `#2ec66a`                |
| `Afterglow-Grey`   | Slate grey, `#94a3b8`           |

Each holds only the icons that show a folder: the folders themselves, the file manager on the panel and in the menu, and Workspaces in System Settings. It takes every other icon from `Afterglow`, so install that one too. The shading is the gold folder's: a table in `scripts/cinnamon-icons.mjs` turns each gold tone into a lighter or darker version of the new colour, and leaves badges and paper alone.

### The menu button

The menu button's picture is a setting of the menu applet and not part of a theme. To use the Afterglow sun there, set the applet's icon to `afterglow-mark`.

## Installing

Download `afterglow-cinnamon-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unpack it into your themes folder, or run `bun run install:cinnamon` from a checkout:

```sh
mkdir -p ~/.local/share/themes
unzip afterglow-cinnamon-v*.zip 'Afterglow-*' -d ~/.local/share/themes
```

Unpack `afterglow-icons-vX.Y.Z.zip` into `~/.local/share/icons` in the same way; the installer copies it too. Then choose a theme, such as **Afterglow-Dusk**, in System Settings > Themes, for both the applications and the desktop, and **Afterglow** or a folder colour for the icons. The installer copies files and never changes the current theme. To install for every user, unpack into `/usr/share/themes` and `/usr/share/icons`.

## Checking changes

`bun run validate:themes` checks that both imports are there, that every class name is one Cinnamon has, that each picture exists and is used, that selector lists are in order, and at least 64 contrast pairs per theme. The class names are in `scripts/cinnamon-theme-names.json`, read from Cinnamon 6.8.7; refresh the list when Cinnamon changes.

The validator cannot see how a theme looks. Check changes by eye in a nested session, never in your own: run `cinnamon` under `dbus-run-session` inside a `Xephyr` window, with a scratch `HOME`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME` and `XDG_RUNTIME_DIR`. Start `csd-xsettings` in it too, or GTK apps ignore the theme setting.

## What was verified

Both Dusk themes were checked by eye in a nested Cinnamon 6.8.7 session with GTK 3.24.52: the panel, main menu, calendar, notifications and Run dialog, focused and unfocused window borders and header bars, Nemo and its context menu, the icons in the menu, Nemo and System Settings, a message dialog, and a window of common widgets.

The other eight were checked by eye in the same kind of session: the panel, main menu, calendar, focused and unfocused title bars and header bars, Nemo and the window of common widgets.

Not checked yet: Alt-Tab, Expo and Scale, the on-screen keyboard, desklets, panels on the other three edges, high-density displays, and right-to-left layouts. GTK 4 and `libadwaita` apps are not themed.
