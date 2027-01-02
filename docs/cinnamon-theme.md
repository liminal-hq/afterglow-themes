# Cinnamon and GTK 3 themes, the icons, the pointers, the sounds and the applet

Afterglow ships ten desktop themes for [Cinnamon](https://github.com/linuxmint/cinnamon), the Linux Mint desktop: the five palettes of the ReactOS desktop in `desktop/`, each dark and light. Every theme covers the shell (panel, menus, calendar, notifications and dialogs), the window borders, GTK 3 apps, and `libadwaita` apps on Linux Mint. They bring the character of the ReactOS desktop to Cinnamon, built from Cinnamon's own parts.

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
- `libadwaita-1.9/gtk.css` styles apps built on `libadwaita`, such as Calculator, Document Scanner and Ghostty.
- `thumbnail.png`, in the `cinnamon` and `gtk-3.0` folders, is the preview that System Settings > Themes shows. `scripts/cinnamon-thumbnails.mjs` draws it from the theme's own colours.

Every stylesheet starts with an `@import` of the stock one (Cinnamon's `/usr/share/cinnamon/theme/cinnamon.css`, and the Adwaita themes inside the GTK and `libadwaita` libraries) and then overrides what Afterglow recolours. Nothing is copied from them, and a class that a later version adds still gets the stock style.

### Apps built on `libadwaita`

`libadwaita` has no themes of its own. Linux Mint's build of it adds them: it looks in the current theme for a folder named after its version, `libadwaita-1.9` in Linux Mint with Cinnamon 6.8, and follows a change of theme while an app is open. On a distribution without that change, these apps keep their stock look.

The stylesheet sets `libadwaita`'s named colours and puts the ramp on header bars. An app can ask for a dark window on a light desktop, so each light theme also holds the dark colours of its palette. When Linux Mint moves to a new version of `libadwaita`, add its folder to `ADWAITA_FOLDERS` in `scripts/cinnamon-adwaita.mjs` and check it by eye.

A terminal's own colours are its own setting, so Ghostty's title bar follows the theme and its text area does not.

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

## The pointers

![The dark gold, light gold and white pointers, each on dark and on light: arrows, help, working, busy, crosshair, text, unavailable, resizes, move, hands, drags, dividers, a context menu, zoom, a pencil and a colour picker.](images/afterglow-linux-pointers.png)

_Afterglow Dark Gold, Afterglow Light Gold and Afterglow White, each on dark and on light, at 48 px._

The [ReactOS pointers](reactos-desktop-pointers.md) as three Linux pointer themes, which work on any desktop:

- **Afterglow-Dark-Gold:** dusk navy with a gold rim.
- **Afterglow-Light-Gold:** the same shapes in warm cream with a deep gold rim.
- **Afterglow-White:** the same shapes in white with a black edge.

All three come in 24, 32, 48, 64 and 96 px, each drawn at its own size and not enlarged. The 24 px arrow is pixel for pixel the ReactOS one. The busy and working pointers are animated, with a rose arc that travels round the ring in eight frames of a tenth of a second.

`cinnamon/pointers/gen_xcursor.py` draws them from the shapes in `desktop/pointers/gen-cursors.py`, so change a shape there. It adds what ReactOS has no slot for: an open hand, text and divider pointers on their side, zoom in and out, and a context menu. Its `NAMES` table gives each drawing every name that Linux apps use: the CSS names, the older X11 and Qt ones, and the hashes that old toolkits look up. The files are binary, so they are drawn when they are installed or released, and never committed. That needs Python 3 with numpy and Pillow.

## The text editor

`cinnamon/editor/` holds two colour schemes, **Afterglow Dark** and **Afterglow Light**, for Linux Mint's text editor (xed) and other editors built on GtkSourceView. `scripts/cinnamon-editor.mjs` takes every colour from the [VS Code themes](vscode-theme.md), so a file looks the same in both. The highlight on the current line is half as strong as in VS Code, which keeps the code on it at 4.5:1.

A scheme is chosen in the editor, in Preferences > Theme, and does not change with the desktop theme.

## The sounds

`cinnamon/sounds/Afterglow/` is a sound theme with 26 sounds, in [Ogg Vorbis](https://xiph.org/vorbis/), a free and open format. They are the [ReactOS sounds](reactos-desktop-sounds.md) made again for Linux: warm, glassy notes in D major, which rise when something arrives and fall when it leaves.

- **For Cinnamon:** login and logout, switching workspaces, new, closed, minimized, maximized, restored and tiled windows, a device plugged in or removed, notifications, and the volume.
- **For apps that use the system sounds:** information, question, warning and error dialogs, the bell, a finished task, the emptied trash, a screenshot, an alarm and an incoming call. Anything else falls back to the freedesktop.org sounds.
- **Levels:** what you hear all day is the quietest, with windows at −22 to −24 dBFS, and only the alarm and the call are loud, at −9 dBFS.

Cinnamon has a setting for each sound and none for a whole theme, so `use-sounds.sh` in the theme's folder sets them all. It chooses the sounds only, so an event that is silent stays silent: turn events on and off in **System Settings > Sound > Sounds**. `use-sounds.sh --undo` goes back to the system's own sounds.

`cinnamon/sounds/gen_sounds.py` makes every sound with the instruments in `desktop/sounds/render.py`, at 48 kHz, so there is no recording and no sample. It needs `ffmpeg` for the encoding. `cinnamon/sounds/SHA256SUMS` records each file, and each sound's samples from before the encoding, so that `gen_sounds.py --check` gives the same answer with any version of `ffmpeg`.

## Day and night

![The same desktop by day in Afterglow Dusk Light and by night in Afterglow Aurora, with a sun and a moon in the panel, and the applet's settings window.](images/afterglow-day-night.png)

_By day, by night, and the applet's settings._

**Afterglow Day and Night** is a panel applet in `cinnamon/applets/day-night@liminalhq.ca/`. It changes from a light theme to a dark one 30 minutes after sunset, and back at sunrise. Its settings choose the palette for each, a different delay, fixed times, or no schedule at all.

- **What it changes:** the theme of the applications and of the desktop, the light or dark preference that `libadwaita` apps and web pages follow, and the text editor's scheme if that is already an Afterglow one. Icons and pointers stay.
- **The wallpaper** stays too, unless you choose otherwise in the settings: the [Afterglow scene](desktop-wallpapers.md) for each theme, by day and at dusk, or two pictures of your own. Choose **Leave it alone** again and the wallpaper from before comes back, with its options for each monitor. A slideshow is never changed. This needs Cinnamon 6.8 or later.
- **A click** on the sun or the moon changes to the other theme, which then stays until the next scheduled change.
- **A theme chosen by hand** in System Settings also stays until the next change.
- **The place** is the one that Cinnamon's Night Light last found, or else the city of the time zone, or one set by hand. The applet works out the sun itself and never uses the network. Without a place it uses the fixed times. Where the sun does not rise or set that day, the theme stays dark or light all day.

![The same desktop by day, with a high sun over lilac hills, and at dusk, with a low sun under a dark sky.](images/afterglow-day-night-wallpaper.png)

_The Dusk scene by day and by night._

The icon is `icon.svg`. System Settings > Applets reads only `icon.png`, a 96 px render of it, so render that again after a change to the drawing. An alternative, one disc that is half sun and half moon, is kept in `assets/day-night-disc.svg` and is not used.

`sun.js` works out the times and `applet.js` does the rest. It looks at the clock once a minute, which also covers a computer that was asleep, a new time zone and a changed clock.

## Installing

Download `afterglow-cinnamon-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unpack it into `~/.themes`, or run `bun run install:cinnamon` from a checkout:

```sh
mkdir -p ~/.themes ~/.icons ~/.local/share/icons
unzip afterglow-cinnamon-v*.zip 'Afterglow-*' -d ~/.themes
unzip afterglow-icons-v*.zip 'Afterglow*' -d ~/.local/share/icons
unzip afterglow-linux-pointers-v*.zip 'Afterglow-*' -d ~/.icons
mkdir -p ~/.local/share/sounds
unzip afterglow-linux-sounds-v*.zip 'Afterglow/*' -d ~/.local/share/sounds
mkdir -p ~/.local/share/cinnamon/applets
unzip afterglow-day-night-applet-v*.zip 'day-night@*' -d ~/.local/share/cinnamon/applets
mkdir -p ~/.local/share/backgrounds/afterglow
unzip afterglow-wallpapers-v*.zip '*.svg' -d ~/.local/share/backgrounds/afterglow
```

The folders matter. System Settings shows the preview of the current theme only from `~/.themes`, and pointers load only from `~/.icons`. The installer uses the same folders, and removes the copies that it made in `~/.local/share/themes` before.

For the text editor, copy the two files in the zip's `editor` folder into `~/.local/share/gtksourceview-4/styles`, or `gtksourceview-5` for a GTK 4 editor; the installer copies them to both. Then choose a theme, such as **Afterglow-Dusk**, in System Settings > Themes, for both the applications and the desktop, and **Afterglow** or a folder colour for the icons, and **Afterglow-Dark-Gold**, **Afterglow-Light-Gold** or **Afterglow-White** for the mouse pointer. Apps that are already open may keep the old pointer until they restart. To use the applet, add **Afterglow Day and Night** to the panel in System Settings > Applets. For the sounds, run `~/.local/share/sounds/Afterglow/use-sounds.sh`. The installer copies files and never changes the current theme, the sounds or the panel. To install for every user, unpack into `/usr/share/themes` and `/usr/share/icons`.

## Checking changes

`bun run validate:themes` checks that the imports are there, that every class name is one Cinnamon has, that each picture exists and is used, that selector lists are in order, and at least 64 contrast pairs per theme. It also checks the editor schemes' colours, on the page and on the current line. The class names are in `scripts/cinnamon-theme-names.json`, read from Cinnamon 6.8.7; refresh the list when Cinnamon changes.

The validator cannot see how a theme looks. Check changes by eye in a nested session, never in your own: run `cinnamon` under `dbus-run-session` inside a `Xephyr` window, with a scratch `HOME`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME` and `XDG_RUNTIME_DIR`. Start `csd-xsettings` in it too, or GTK apps ignore the theme setting.

## What was verified

Both Dusk themes were checked by eye in a nested Cinnamon 6.8.7 session with GTK 3.24.52: the panel, main menu, calendar, notifications and Run dialog, focused and unfocused window borders and header bars, Nemo and its context menu, the icons in the menu, Nemo and System Settings, a message dialog, and a window of common widgets.

The other eight were checked by eye in the same kind of session: the panel, main menu, calendar, focused and unfocused title bars and header bars, Nemo and the window of common widgets.

`libadwaita` 1.9.1 apps were checked by eye in the same way: Calculator, Document Scanner, Zenity and Ghostty in Dusk and Dusk Light, with focused title bars in Calculator and Ghostty and Ghostty's tabs, Calculator in Graphite, Indigo and Ember Light, a dark Ghostty window on the Ember Light desktop, and a change from Dusk to Aurora while Calculator and Ghostty were open. Both editor schemes were checked in xed with a Python file.

The pointers were checked in a nested Cinnamon session by reading back what the display shows: the arrow, text, hand and open hand, and all eight frames of the two busy pointers.

The applet was checked in a nested Cinnamon 6.8.7 session: a change at a fixed time, clicks, a theme chosen by hand that stays through a restart of Cinnamon, a theme that is not installed, its settings window, and the wallpaper setting with a scene, two pictures, a picture chosen by hand, a slideshow, a missing scene, and turned off again. The sunrise and sunset times are checked against published ones by `scripts/day-night.test.mjs`.

The sounds were measured for level, clipping and harsh high tones, decoded with `ffmpeg` and with `libvorbisfile`, which Cinnamon's player uses, and the script was run against scratch settings.

Not checked yet: the sounds by ear in a running session, the applet through a real sunset or with more than one monitor, the pointers on a real screen, in a Wayland session or at sizes above 24 px, `libadwaita` apps in Ember, Aurora Light, Graphite Light and Indigo Light, the editor schemes in a GTK 4 editor, Alt-Tab, Expo and Scale, the on-screen keyboard, desklets, panels on the other three edges, high-density displays, and right-to-left layouts. GTK 4 apps that do not use `libadwaita` are not themed, because GTK 4's own stylesheet has its colours written in.
