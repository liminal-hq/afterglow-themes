# ReactOS desktop icons

![The Afterglow icon sheet: the construction keylines and materials, proof strips at 48, 32 and 16 px on a dark, a cream and a dusk ground, the hinted 16 px redraws, then all 252 icons in their sixteen groups.](images/afterglow-icons.png)

_The contact sheet, rendered from the vector masters._

The Afterglow icon set for ReactOS: 252 icons in sixteen groups (desktop and shell, programs, Control Panel applets, Explorer toolbar, drives and folders, file types, dialogs, dialog pictures, screen savers, namespaces and the registry, Folder Options pictures, devices, toolbar glyphs, Mouse Keys, system tray and the Start menu) and the shortcut arrow, drawn on a 48 px grid as vector masters and rendered down by script to 16, 32 and 48 px. The whole set is drawn in the language of the folder (variant E, after the folder called G-M1). Quill's own icons are not part of it.

## Design rules

**The language.** Every icon has a flat two-tone base from the Afterglow tokens (a deeper tone behind, a lighter one in front), a very gentle top-to-bottom ramp, a 1 px lit band on the top and left, a thin inner edge in a darker tone of the same hue, a soft contact shadow and generous rounded corners. There is no ink outline and no extrusion: depth comes from a front face over a back face, and the edge is clipped inside the face so the silhouette never grows. Apps and applets sit on the same softly raised dusk plate as Folder Options. Gold is the one accent, rose is for delete, error and shut down, and shape rather than colour separates the dialog badges. The bottom-left corner (16 × 16 at 48, 11 × 11 at 32, 8 × 8 at 16) is plain on every icon, because ReactOS draws the shortcut arrow there.

**Devices and media.** The drive slots and My Computer show the device, not what goes in it, and each device is drawn as the object people know, seen from a little above like the hard disk:

- **CD drive** says optical drive. It is a slim 5.25 in drive: the faceplate with its light and eject button, and the black tray run out of it with a silver disc seated on it. The disc on the open tray is what tells it from the hard disk.
- **Floppy** says 3.5 in floppy drive. It is the faceplate with its slot, light and eject button, and a violet floppy disk going into the slot shutter end first, in front of the faceplate, with its leading edge lost in the slot.
- **Removable drive** says a drive you plug in and pull out. It is a USB flash drive laid on the diagonal, plug up and to the right: a gold body with a label, a lit activity light and a key ring hole, and the steel USB plug with its two windows. On the slant and in gold it is a different object from the upright, light `usb-key`, and nothing about it is a drive box.
- **RAM disk** says a drive held in memory. It is one black memory chip with its legs, the part people know as memory, with a gold disk platter printed on its lid, its lit sector the usage pie Windows draws for a drive. One chip with a platter is not the `ram-module` stick of three chips, and it needs no drive box around it.
- **My Computer** says this computer: the monitor with its system unit beside it.

The art that shows the medium or the part on its own is kept under its own ids, for media, storage and hardware lists: `cd-disc` (CD disc), `floppy-disk` (floppy disk), `monitor` (monitor alone), `usb-key` (USB key) and `ram-module` (RAM module). They are in `map.json` as `unmapped`, because no drive, floppy, removable, RAM disk or My Computer slot uses them. Each of the five device icons has a hand-tuned 16 px frame.

**The keyline on the drives.** ReactOS shows the drives and My Computer on light windows (the white file list of My Computer, cream dialogs), where set E's light faces and soft inner edge left them pale: Local Disk read at 1.4:1 against cream. So Hard disk, Floppy, Removable drive, RAM disk and My Computer ship with the keyline (`KEYLINED_DRIVES` in `gen_e.py`): set E's own inner edge, made opaque and retuned in each material's own hue to a luminance of about 0.137, about 1.5 screen pixels wide at 32 and 16 px. It is not an ink outline: the steel body keeps a steel edge, the gold a deeper gold. Removable drive's hand-tuned 16 px frame gives its edge pixels the same tone; the other 16 px frames already reach 3:1. CD drive does not need it, because its black tray carries it. Contrast of the main silhouette's edge (WCAG 2, measured as `desktop/icons/alternatives/README.md` describes), at 48, 32 and 16 px:

| Icon            | Cream before     | Cream now        | Dusk now         | White now        |
| --------------- | ---------------- | ---------------- | ---------------- | ---------------- |
| Hard disk       | 1.40, 1.48, 3.04 | 3.63, 3.64, 3.04 | 6.78, 5.27, 14.8 | 5.58, 5.60, 4.68 |
| Floppy          | 1.36, 1.57, 4.04 | 3.63, 3.64, 4.04 | 6.46, 4.70, 4.90 | 5.58, 5.60, 6.21 |
| Removable drive | 1.60, 1.81, 2.48 | 3.48, 3.65, 3.65 | 4.16, 4.16, 10.0 | 5.35, 5.61, 5.61 |
| RAM disk        | 2.12, 2.97, 6.72 | 3.63, 3.63, 6.72 | 3.40, 3.40, 5.89 | 5.58, 5.58, 10.3 |
| My Computer     | 1.49, 1.79, 4.04 | 3.63, 3.63, 4.04 | 6.28, 4.59, 4.05 | 5.58, 5.58, 6.21 |
| CD drive        | 6.50, 5.78, 9.46 | unchanged        | 3.14, 5.17, 4.05 | 10.0, 8.76, 14.5 |

**The keyline on light grounds.** The same keyline then went to the rest of the icons ReactOS shows on light grounds, where set E's soft edge left them at 1.3 to 2.6:1 against cream (`KEYLINED_PAGES`, `KEYLINED_TOOLBAR` and `KEYLINED_LIGHT` in `gen_e.py`):

- **The 14 icons drawn on a page**: Document, Documents, Text, Image, Library, Archive, Font, Rich text, Audio, Video, Batch, Registry, Settings and Web page files. Their hand-tuned 16 px frames give their edge pixels the keyline tone too, because the paper edge alone was 2.8:1.
- **The 17 Explorer toolbar glyphs** on the cream toolbar, at every size the strips use: Back, Forward, Up, Search, Folders, Move to, Copy to, Cut, Copy, Paste, Delete, Undo, Views, Properties, Favourites, Map network drive and Disconnect network drive. The 24 px frames keep the strips' cells as they were. Views gains a hand-tuned 16 px frame, because the scripted one blurred its three bars into one block at 1.9:1. The Folders glyph is M1's drawing with the keyline laid on its strokes, and the light core of its tree takes the keyline tone, because a line that thin cannot carry an edge at 24 and 16 px.
- **The light objects of the white file windows**: both Recycle Bins, Program, Network drive and Network drive (not connected), and the media and hardware art (CD disc, Floppy disk, USB key and Monitor). Their hand-tuned 16 px frames already reach 3:1, so they are unchanged.

Every one reaches 3:1 on cream, white and Dusk at every size. Contrast at 48, 32, 24 (toolbar glyphs) and 16 px:

| Icon                            | Cream before           | Cream now              | Dusk now               | White now              |
| ------------------------------- | ---------------------- | ---------------------- | ---------------------- | ---------------------- |
| Document and 11 more page icons | 1.36, 1.79, 2.80       | 3.64, 3.64, 3.65       | 8.27, 6.12, 16.6       | 5.60, 5.60, 5.61       |
| Documents                       | 1.36, 1.79, 2.80       | 3.64, 3.64, 3.65       | 7.74, 5.77, 14.8       | 5.60, 5.60, 5.61       |
| Web page                        | 1.36, 1.79, 2.80       | 3.64, 3.64, 3.65       | 8.27, 5.69, 16.6       | 5.60, 5.60, 5.61       |
| Back                            | 1.64, 1.70, 1.60, 2.34 | 3.65, 3.65, 3.65, 3.65 | 6.03, 4.34, 4.70, 3.38 | 5.61, 5.61, 5.61, 5.61 |
| Copy                            | 1.36, 1.49, 1.35, 2.79 | 3.64, 3.64, 3.64, 3.64 | 7.74, 5.68, 4.26, 4.35 | 5.60, 5.60, 5.60, 5.60 |
| Copy to                         | 1.37, 1.48, 1.43, 1.98 | 3.64, 3.64, 3.64, 3.64 | 6.81, 4.70, 4.23, 3.38 | 5.60, 5.60, 5.60, 5.60 |
| Cut                             | 1.41, 1.72, 1.97, 2.48 | 3.57, 3.65, 3.65, 3.53 | 4.62, 4.06, 3.84, 3.91 | 5.48, 5.61, 5.61, 5.43 |
| Delete                          | 2.39, 2.45, 2.55, 2.86 | 3.42, 3.54, 3.62, 3.61 | 3.61, 3.48, 3.87, 3.42 | 5.25, 5.44, 5.55, 5.54 |
| Disconnect network drive        | 1.47, 1.88, 2.02, 2.74 | 3.63, 3.63, 3.63, 3.48 | 6.42, 3.98, 4.15, 3.89 | 5.58, 5.58, 5.58, 5.35 |
| Favourites                      | 1.50, 1.75, 1.82, 2.22 | 3.63, 3.65, 3.63, 3.58 | 4.56, 4.13, 4.27, 3.85 | 5.58, 5.61, 5.58, 5.50 |
| Folders                         | 1.51, 1.54, 1.51, 1.55 | 3.65, 3.65, 3.65, 3.55 | 4.25, 3.84, 4.04, 3.49 | 5.61, 5.61, 5.61, 5.37 |
| Forward                         | 1.53, 1.77, 1.60, 2.34 | 3.65, 3.65, 3.65, 3.65 | 6.03, 4.34, 4.07, 3.44 | 5.61, 5.61, 5.61, 5.61 |
| Map network drive               | 1.46, 1.80, 1.97, 2.49 | 3.63, 3.63, 3.63, 3.61 | 6.46, 4.29, 4.15, 3.89 | 5.58, 5.58, 5.58, 5.53 |
| Move to                         | 1.37, 1.41, 1.32, 2.35 | 3.64, 3.64, 3.64, 3.64 | 6.79, 4.70, 4.23, 3.48 | 5.60, 5.60, 5.60, 5.60 |
| Paste                           | 1.32, 1.51, 1.66, 2.16 | 3.64, 3.65, 3.64, 3.65 | 7.30, 4.91, 6.00, 3.68 | 5.60, 5.61, 5.60, 5.61 |
| Properties                      | 1.56, 1.79, 2.07, 3.05 | 3.64, 3.64, 3.64, 3.64 | 5.97, 4.56, 5.67, 4.35 | 5.60, 5.60, 5.60, 5.60 |
| Search                          | 1.74, 2.17, 2.93, 4.04 | 3.58, 3.63, 3.63, 4.04 | 4.43, 4.08, 3.71, 10.2 | 5.51, 5.58, 5.58, 6.21 |
| Undo                            | 1.37, 1.43, 1.46, 1.77 | 3.65, 3.65, 3.65, 3.65 | 5.85, 4.97, 4.96, 5.99 | 5.61, 5.61, 5.61, 5.61 |
| Up                              | 1.52, 1.53, 1.84, 2.48 | 3.64, 3.64, 3.64, 3.64 | 6.12, 4.70, 4.75, 3.49 | 5.60, 5.60, 5.60, 5.60 |
| Views                           | 1.31, 1.45, 1.45, 1.93 | 3.64, 3.64, 3.64, 3.65 | 7.56, 4.59, 5.67, 5.89 | 5.60, 5.60, 5.60, 5.61 |
| CD disc                         | 1.26, 1.56, 3.04       | 3.35, 3.64, 3.04       | 5.39, 4.68, 14.8       | 5.15, 5.60, 4.68       |
| Floppy disk                     | 2.64, 2.86, 4.89       | 3.65, 3.65, 4.89       | 4.22, 3.38, 4.90       | 5.61, 5.61, 7.52       |
| Monitor                         | 1.38, 1.91, 3.04       | 3.64, 3.64, 3.04       | 7.55, 5.82, 14.8       | 5.60, 5.60, 4.68       |
| Network drive                   | 1.41, 1.76, 3.04       | 3.63, 3.64, 3.04       | 6.46, 3.98, 10.0       | 5.58, 5.60, 4.68       |
| Network drive (not connected)   | 1.47, 1.88, 4.04       | 3.63, 3.63, 4.04       | 6.42, 4.42, 10.0       | 5.58, 5.58, 6.21       |
| Program                         | 1.56, 1.98, 3.04       | 3.64, 3.64, 3.04       | 7.55, 5.15, 14.8       | 5.60, 5.60, 4.68       |
| Recycle Bin (empty)             | 1.40, 1.89, 4.04       | 3.63, 3.63, 4.04       | 5.48, 4.58, 10.2       | 5.58, 5.58, 6.21       |
| Recycle Bin (full)              | 1.36, 1.75, 4.04       | 3.63, 3.63, 4.04       | 4.98, 4.56, 10.2       | 5.58, 5.58, 6.21       |
| USB key                         | 1.44, 1.62, 3.04       | 3.64, 3.64, 3.04       | 7.55, 4.70, 14.8       | 5.60, 5.60, 4.68       |

The rest of the set does not ship the keyline: 43 icons are below 3:1 on cream and 51 on Dusk. They are the tray glyphs (Volume, Clock, the batteries), which sit on the near-black taskbar; the plated apps and applets, which fail only on Dusk, where the glyph on the plate carries them; the M1 folders and ReactOS Explorer, which keep the chosen M1 design; and the dialog badges and Start menu items. Their keyline variants are review-only alternatives in `desktop/icons/alternatives/`, with a sheet of the 24 furthest below it.

**The tiers and sizes.** Body objects (folders, documents, drives, monitors, bins) get a 30 % contact shadow. Symbols, dialog badges and toolbar glyphs only lift, with a 20 % shadow, and Delete, Undo and Shut Down are flat stroke marks. The edge is 1 px at 30 % at 48, 1 screen pixel at 45 % at 32 and a baked solid tone at 16, where the ramp, lit band and shadow are dropped. 24 px is not drawn because ReactOS never asks for it.

## The folders

Folder, Folder (open), My Documents, My Pictures, My Music, My Videos, Desktop, My Network Places, Folder Options and Folders are exactly G-M1: one sheet with a sloped tab and a separate flap. `gen_e.py` imports `folders_g.py` and renders it with M1's own tags, so they cannot drift from the chosen design. The special folders (My Documents, My Pictures, My Music, My Videos, Desktop and My Network Places) are the closed folder with an embossed emblem. The open folder is delivered but ReactOS 0.4.16 rarely shows it: only the file dialog's Look in list and regedit ask for it. The Recycle Bin is two icons, empty and full, because it is the one icon ReactOS changes with its contents.

## The shortcut arrow

`arrow.ico` is the overlay ReactOS draws over a shortcut's icon. It is the original A1 paper coin: a paper disc with a tinted indigo edge, a dusk-navy straight diagonal arrow and a slim soft shadow at 48 and 32. The owner chose it after exploring other badges, obtuse arrow heads and bent elbows (`arrows.py` keeps those options, but nothing shipped uses them). The stock overlay, shell32 group 30, has only 16 and 32 px frames, so at Shell Icon Size 48 ReactOS stretches the 32 px frame and blurs it; `arrow.ico` has real 16, 32 and 48 px frames, with each size's shadow baked in and none at 16. The 16 px frame is drawn pixel by pixel. All the art sits inside the stock boxes (16 × 16, 11 × 11 and 8 × 8, bottom-left), so no icon loses more than it does today, and a test checks it.

![The shortcut arrow over a folder, document, My Computer, hard disk, Recycle Bin and program at 48, 32 and 16 px, on the dark desktop and on cream, enlarged three times.](images/afterglow-arrow.png)

_The arrow composited the way ReactOS does it: at the top left of a frame of the same size._

The arrow reads at 13.9:1 on its coin. The coin is light, so its separation comes from the tinted edge: 1.9:1 against the gold back of the folder, 2.5:1 against the gold front and 3.5:1 against paper. That edge is the weak point on light and gold icons, where the coin is almost the same tone as what it sits on, and at 16 px the edge is a single pixel ring. On the dark desktop and on the dusk app plate the paper coin stands out strongly.

To use it, replace shell32 group 30, which is the `Shell Icons` registry value `29` (`HKLM\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Icons`), with `ico/arrow.ico`. ReactOS composites the overlay at paint time over the icon at the same size, so it has to be 32-bit at every size.

## Sizes and the render

Every icon ships at 16, 32 and 48 px, drawn from the master built for that size:

| Size  | Drawn from                                                                                    |
| ----- | --------------------------------------------------------------------------------------------- |
| 48 px | `svg/ID.svg`, the master                                                                      |
| 32 px | `svg/32/ID.svg`, the 32 px profile (still a 48 viewBox, with its own edge)                    |
| 24 px | `svg/24/ID.svg`, the 24 px profile, for the 18 Explorer toolbar glyphs and the Go button only |
| 16 px | `svg/ID-16.svg`, the hinted redraw, for the 95 icons that have one; otherwise `svg/16/ID.svg` |

The hinted 16 px redraws are pixel drawings: Folder, Folder (open), My Documents, My Pictures, My Music, My Videos, Desktop, My Network Places, Document, Documents, Warning, Error, Search, Hard disk, My Computer, Monitor, both Recycle Bins, Favourites, Recent, the Programs folder, NT Object Namespace and System Registry, and the 86 hand-tuned frames below. `desktop/icons/render.py OUT_DIR` runs `rsvg-convert` on each, which bakes each size's own blur for the shadows, and writes `png/ID-SIZE.png` (834 files), one `ico/ID.ico` per icon (253 files with the arrow), for each icon with a 24 px profile `ico24/ID.ico` with its one 24 px frame (75 files), `bmp/go.bmp`, the Go button's 20 × 20 bitmap, and the toolbar strips and panels of v6 as `bmp/NAME.bmp` (75 files). An `.ico` holds the three frames, smallest first, as uncompressed 32-bit BGRA DIB frames with alpha and an all-zero AND mask: the classic layout that old icon loaders read, with no PNG-compressed frames. The output has no dates, so the same masters and the same `rsvg-convert` give the same bytes. The `.ico` bytes were identical with `rsvg-convert` 2.58 and 2.63; the PNG files are written as `rsvg-convert` makes them and are not hashed. The files are named by the icon ids, so a build recipe can pick `ico/folder.ico` by id. The `.ico` and `.bmp` hashes are in `desktop/icons/SHA256SUMS`, and `bun run check:desktop` renders them again and compares.

```sh
python3 desktop/icons/render.py desktop/build/icons    # ico/, ico24/, png/, afterglow-icons-sheet.png and afterglow-arrow-preview.png
python3 desktop/icons/contact.py desktop/build/icons docs/images/afterglow-icons-contact.png
```

## Hand-tuned 16 px frames

ReactOS shows most icons at 16 px: the Explorer tree, the List and Details views, Start menu submenus, the tray and the Control Panel list. A scripted downscale of a 48 px drawing blurs there, so 62 icons have a 16 px frame drawn on the pixel grid in `desktop/icons/hint16_v2.py`: the drives (CD, floppy, network, removable, RAM disk, not connected), the file types (text, image, program, library, archive, font, rich text, audio, video, batch, registry, settings, web page), the Start menu (Programs, Settings, Help, Run, Shut Down, Log Off), the Control Panel list (the 19 applets of set E with Folder Options, the Control Panel itself and the three added in v2), the tray (volume, muted, clock, keyboard layout), the Information and Question dialogs, Command Prompt, Internet Browser and the Views toolbar glyph. My Computer and the media art (CD disc, floppy disk, USB key and RAM module) have one as well, and four more are drawn in `gen_v4.py` and added to the same table: the three User Accounts list icons and the Show Desktop button, which ReactOS asks for only at 16 px.

Each frame is one 16 x 16 grid of characters written out pixel by pixel, with the same silhouette and palette as the master: a material's base tone, its baked 16 px edge, the plate's sky ramp and horizon rim, and the set's flat detail colours. It is written as one whole-pixel rect per pixel with crisp edges, so there is no anti-aliasing, blur, ramp or shadow. `gen_e.py` writes it as `svg/ID-16.svg`, and `render.py` uses it for the 16 px frame like the other hinted redraws.

![The 62 hand-tuned 16 px frames at eight times: in each cell, the scripted downscale and the hand-tuned frame on the Dusk desktop, then the same pair on cream.](images/afterglow-icons-16px-before-after.png)

_Before and after at 8x, drawn by `desktop/icons/compare16.py docs/images/afterglow-icons-16px-before-after.png`._

## The map

[`map.json`](../desktop/icons/map.json) lists every icon id, and the arrow, with its label, its group and what it replaces in ReactOS. A `status` of `named` means a ReactOS object is named; `unmapped` means none is yet (Clock, Show desktop and Network in the tray, which ReactOS 0.4.16 does not draw from a resource, and the media and hardware art; the taskbar's Show Desktop button is `showdesktop`, drawn for its own resource). A `resource` names the module and icon group to replace, or for the Explorer toolbar the four `browseui.dll` bitmap strips (214 and 215 at 24 px, 216 and 217 at 16 px) and the cell index; `also` lists more groups or cells that take the same icon, each with what uses it. Every id carries its evidence: `source` (the ReactOS 0.4.16 source at tag `0.4.16-release`: the resource headers and `.rc` files, `hivecls.inf`, `shortcuts.inf` and the `*ImageIndex` constants in `browseui/toolsband.cpp`) and `binary` (the stock 0.4.16 i386 file holds that group). 176 icons carry a resource, and no group or cell is claimed by two icons; a test checks both. A group is a number, or a string where the module names it by string (`telnet.exe` and `logon.scr`). The `picture` kind is a picture a dialog shows, `device-class` a class icon Device Manager lists, and the `bitmaps` list names the bitmaps that `desktop/dialogs`, `desktop/cards` and the logon bar replace ([dialog art](reactos-desktop-dialogs.md), [card art](reactos-desktop-cards.md)); `colours` records the one colour compiled into code the art is drawn to match, the card table's felt. Which of these the image already shows, and every other icon and bitmap of the stock files, is in [the stock art survey](reactos-stock-art-survey.md). The build that applies the icons is the reactos-liminal one.

## Icons v2

The second pass draws the icons ReactOS still showed in its stock art once set E was applied, from the reactos-liminal icon survey's lists of missing art and from what the 0.4.16 Start menu installs (`shortcuts.inf`). They are drawn in `desktop/icons/gen_v2.py` with set E's own Pen, materials, profiles, dusk plate and shadows, so nothing about the language changes; the three new special folders add their emblems to the M1 folder's emblem tables. Set E's 73 masters and `.ico` files are byte for byte what they were.

- **Programs (23).** Calculator, Paint, Registry Editor, Task Manager, WordPad, Character Map, Clipboard Viewer, Minesweeper, Solitaire, Spider Solitaire, On-Screen Keyboard, Magnifier, Remote Desktop Connection, Media Player, Sound Recorder, Event Viewer, System Configuration, ReactX Diagnostic, Service Manager, Device Manager, Utility Manager, the update installer and ReactOS Explorer. Applications Manager, Internet Browser and Read Me were in set E and now carry their ids.
- **Control Panel applets (3).** Game Controllers, Phone and Modem, User Accounts.
- **Shell and Start menu (4).** Favourites, Recent and the Programs folder (M1 folders with a star, clock and grid emblem, each with a hinted 16 px redraw) and Log Off.
- **Drives (3).** Removable drive (a USB flash drive), RAM disk (a memory chip with a disk platter) and the network drive that is not connected.
- **File types (6).** Audio, video, batch, registry, settings (`.ini`, `.inf`) and web page files.
- **Explorer toolbar (7).** Cut, Copy, Paste, Properties, Favourites, Map network drive and Disconnect network drive: every cell `toolsband.cpp` uses now has an Afterglow glyph. All 18 toolbar glyphs also get a 24 px profile, because the large strips are 24 px.
- **Tray (16).** Volume muted, the six battery levels, the five charging levels, battery fault, mains power, and safely remove hardware with its problem state, from `stobject.dll`.

Existing icons were also given the ids the survey and the stock files verify: the drives, the Start menu items, the applets, the file types, the dialog icons in `user32.dll` (101 to 104) and the toolbar cells.

**Left out, and why.** No Afterglow art goes in `user32.dll` group 105 (`IDI_WINLOGO`, the ReactOS logo), or in the Mouse Keys tray states (`stobject.dll` 440 to 449: 16 px, 8-bit only, so they have no 32-bit frame id to reuse). History and full screen are not drawn: no 0.4.16 toolbar button uses them, and their strip cells are not named in `toolsband.cpp`. The 24 px hot strips take the same cells as the normal ones, because Afterglow draws no hot state. Help Viewer, Volume Control, the Keyboard Layout Switcher, `control.exe`, `netshell.dll` and the CSIDL_DRIVES, NetHood and Entire Network folders take existing icons (Help, Sound and Audio, Keyboard layout, Control Panel, Network Connections, My Computer and My Network Places) through `also`.

**Design choices.** One variant of each was drawn; the review of the first pass changed two. ReactX Diagnostic first had a white cross on a violet disc, which read as Close or Error, so it became a gold four-point sparkle on the disc with a lens. Paint's brush first ran past the plate's top-right corner; it was turned so the tip points at the canvas and the handle stays inside. Cut's blades and rings were drawn heavier after the first render, because at 16 px the thin strokes left no solid pixel. The removable drive is a USB flash drive rather than a cartridge drive, the RAM disk a memory chip with a disk platter, and the network drive states share one drive with a gold plus (map), a rose minus (disconnect) or a rose cross (not connected).

![The Afterglow system icons: every icon at 48, 32 and 16 px at true size and its 16 px frame at four times, on the Dusk desktop colour and on the classic cream window colour.](images/afterglow-icons-contact.png)

_The system contact sheet, drawn by `desktop/icons/contact.py` from the render._

## Icons v3: dialog pictures

The third pass draws the pictures ReactOS's dialogs still showed in stock art once v2 was applied, found by [the stock art survey](reactos-stock-art-survey.md), which read every icon group and bitmap of the stock files. They are drawn in `desktop/icons/gen_v3.py` with set E's Pen, materials, profiles and plate, and every icon of set E and v2 is byte for byte what it was.

- **Mouse and keyboard settings (11).** The mouse with the left or the right button primary (`main.cpl` 109 and 110), the wheel, pointer speed, pointer trails, hide while typing, snap to the default button, show where the pointer is, ClickLock, and the keyboard's repeat delay and repeat rate.
- **System Properties (1).** Hardware profiles (`sysdm.cpl` 52). The Hardware tab's other two pictures take Device Manager and Add Hardware, and the User Profiles dialog User Accounts, through `also`.
- **Start menu (1).** The Start menu picture of Customize Classic Start Menu and the Start Menu tab (`explorer.exe` 257 and 107). The Clear picture beside it takes the Recycle Bin.
- **Network Connections (5).** A network connection, idle, unplugged (a rose cross) and with its send and receive lights for the tray (`netshell.dll` 105 to 109).
- **Programs (1).** The Font Substitutes Editor, FontSub in System Tools (`fontsub.exe` 1).

Existing icons were also given the dialog pictures that show the same thing: the test folder of the Mouse Button tab (`folder` and `folderopen`, `main.cpl` 605 and 606), the My Computer zone of the Explorer status bar (`mycomputer`, `shell32.dll` 181), Device Manager's window (`devmgr.dll` 20), and the logon boxes' pictures in `msgina.dll`: Log Off (21), Shut Down (22), the Welcome box's keyboard (`keyboard`, 109) and the Locked box's padlock (`shield`, 115, which had no resource before).

The pictures sit on the grey dialog face or a white list, so every bare one ships with the keyline (`register()` adds it to `KEYLINED`) and reaches 3:1 on cream and white at 48, 32 and 16 px; Hardware profiles and FontSub sit on the dusk plate like the applets. Many of their stock groups hold only one or two sizes (a 48 px mouse, a single 32 px Hardware tab picture), and `map.json` names the group either way; the patch writes the sizes the group holds.

## Icons v4: the full image

The fourth pass draws the art the full image (nothing trimmed) still showed in stock once the compact image's art was drawn, found by [the stock art survey's full image extras](reactos-stock-art-survey.md#full-image-extras). The programs and applets the compact trim removes mostly had art already (Solitaire, Spider Solitaire, Minesweeper, Paint, WordPad, Game Controllers, Phone and Modem, User Accounts and the rest): their files were simply not patched yet, and the survey lists them for the build. The new art is in `desktop/icons/gen_v4.py`, with set E's Pen, materials, profiles and plate, and every icon of set E, v2 and v3 is byte for byte what it was.

- **Programs (5).** Management Console (`mmc.exe` 101), Program Manager (`progman.exe` 1), SnapShot (`screenshot.exe` 1), Telnet (`telnet.exe` `IDI_APPICON`) and a console program: the default icon consrv gives a console window whose program has none (`winsrv.dll` 1), so `ftp`, `telnetd`, `tftpd`, `roshttpd`, `ncftp`, `regexpl` and the other console tools show it in their title bar and on the taskbar. Program Manager's groups take the Programs picture, and its console programs the console program icon, through `also`.
- **Control Panel applets (3).** OpenGL Configuration (a lit block), WineD3D Options (a block behind a wine glass) and the Bluetooth device class (`bthci.dll` 201, the rune on a violet shield), on the dusk plate.
- **Dialog pictures (7).** User Accounts' list icons: a user, a disabled user (greyed, with the rose cross) and a group (`usrmgr.cpl` 41 to 43), each with a hand-tuned 16 px frame, because the groups hold only 16 px frames. Remote Desktop Connection's logon, connection, display size and colours pictures (`mstsc.exe` 2001 to 2004).
- **Screen savers (10).** The icon each screen saver shows in a file list (`.scr` files take their own icon): a monitor at night with the saver's motif on its screen, for 3D Text, Blank screen, Butterflies, Circles, Cylinder fractal, Logon, Matrix, Maze, Space stars and Starfield. Maze is the screen saver's icon; `maze.exe` has none of its own and shows Program.
- **System tray (1).** The taskbar's Show Desktop button (`showdesktop`): a light-framed desktop with the sun on its horizon and a window slid aside. The button asks for `imageres.dll` icon 110 before it falls back to `shell32.dll` 35, the Desktop folder, so a resource-only `imageres.dll` gives it its own icon without touching the folder. It sits at 16 px on the dark taskbar, so it has a hand-tuned 16 px frame and no keyline.

The pictures and the screen savers sit on the grey dialog face or a white file list, so they ship with the keyline, like v3's pictures; the programs and applets sit on the plate. The mains-power plug in the tray, which looked off-palette in the full image, is `acpower`, already set E's gold and already patched. The card backs and the felt are not icons; they are in [the card art](reactos-desktop-cards.md).

## Icons v5: the first screens

The fifth pass draws what a visitor still met in stock art on the first screens they open once v4 was patched: My Computer, the folders inside it, the Explorer address bar, Registry Editor and the confirmation dialogs. They were found by the reactos-liminal icon survey of round 3, which set every icon group and bitmap of the stock 0.4.16 files against what the pinned map patches and ranked what is left by where a visitor meets it. The new art is in `desktop/icons/gen_v5.py`, with set E's Pen, materials, profiles and the M1 folder, and every icon of set E and v2 to v4 is byte for byte what it was.

- **My Computer (2).** NT Object Namespace (`ntobjshex.dll` 1, which its CLSID's `DefaultIcon` names as the module's first group) and System Registry (`ntobjshex.dll` 7, `IDI_REGISTRYKEY`, which also marks every registry key inside it): the M1 folder with an embossed emblem, a small hierarchy for the namespace and Registry Editor's three stacked cubes for the registry, each with its 16 px emblem in `folders_g.py`'s pixel form.
- **Inside the two folders (3).** An NT object of any other type (`ntobjshex.dll` 4): one cube seen from a corner, in Registry Editor's gold, light and violet. A device (5): a chip, its dark body on gold legs with a light die. A port (6): a socket, a light faceplate with a dark keyed opening and gold contacts. A directory takes `folder` and `folderopen` (2 and 3), and a registry value `regbinary` (8), through `also`.
- **Registry Editor (2).** A string value (`regedit.exe` 135, `IDI_STRING`) and a binary or other value (136, `IDI_BIN`): a light card with a gold or violet tab and the letters ab or the digits 01. Registry Editor asks for them only at 16 px, so their hand-tuned 16 px frames are the ones the list shows.
- **The Go button (1).** The button beside the Explorer address bar is not an icon but two 20 × 20 bitmaps, `browseui.dll` 230 and 231 (`IDB_SHELL_GO` and `_HOT`), 32-bit with straight alpha. `go` is a gold arrow on a violet disc, a button rather than a second Forward arrow, drawn with a 24 px profile like the toolbar glyphs; `render.py` renders that profile at 20 px as `bmp/go.bmp`, laid out like the stock resource, and the map lists it under `bitmaps` for both ids (Afterglow draws no hot state).
- **Dialogs (2).** None (`shell32.dll` 200, `IDI_SHELL_NO`): the (None) entry of the wallpaper list, a paper disc in a struck-through rose ring. Delete permanently (`shell32.dll` 161, `IDI_SHELL_CONFIRM_DELETE`): the confirmation before something is deleted for good, a paper shredder: a page feeding into the slot of a dusk housing with a rose light, and cut strips of uneven length coming out below. Group 161 holds only two 32 px frames, so the patch fits it to 32 and 16 px.

Existing icons were also given the pictures that show the same thing: the Run dialog's picture (`shell32.dll` 25) takes `run`, the confirmation before a file goes to the Recycle Bin (142) `recyclefull`, the confirmation before a file or folder is replaced (256) `folder`, Properties of several files (133) `documents`, and Task Manager's window without an icon (`taskmgr.exe` 137 and 138) `program`.

Every bare icon here sits on the white file list, the cream toolbar or a grey dialog, so it ships with the keyline and reaches 3:1 on cream and white at 48, 32 and 16 px; on Dusk, where none of them is shown, the chip, the shredder and the Go disc are at 2.7 to 2.9. The two folders are the M1 folder exactly, like the special folders, so they carry M1's edge and not the keyline. Contrast at 48, 32 and 16 px, measured as `desktop/icons/alternatives/README.md` describes:

| Icon                 | Cream            | White            | Dusk              |
| -------------------- | ---------------- | ---------------- | ----------------- |
| NT object            | 3.63, 3.64, 3.64 | 5.58, 5.60, 5.60 | 3.59, 3.38, 10.65 |
| NT device            | 3.65, 3.65, 3.65 | 5.61, 5.61, 5.61 | 2.72, 2.77, 2.73  |
| NT port              | 3.64, 3.64, 3.65 | 5.60, 5.60, 5.61 | 6.14, 4.53, 11.90 |
| Registry value, both | 3.64, 3.64, 3.65 | 5.60, 5.60, 5.61 | 6.43, 3.53, 13.38 |
| None                 | 3.63, 3.63, 3.64 | 5.58, 5.58, 5.60 | 3.40, 3.35, 4.15  |
| Delete permanently   | 3.64, 3.64, 3.65 | 5.60, 5.60, 5.61 | 4.06, 2.80, 2.73  |
| Go                   | 3.65, 3.65, 3.65 | 5.61, 5.61, 5.61 | 2.98, 2.91, 3.07  |

**Left for the next pass.** The survey's next tier was drawn in v6, below. Registry Editor's 12 px address button (`regedit.exe` 102, a size the icon render does not make) and the ReactOS logo art stay out.

## Icons v6: everything else the desktop loads

The sixth pass finishes the art ReactOS 0.4.16 still loaded in stock once v5 was patched: the next tier and the third tier of the reactos-liminal round-3 survey, with every resource checked against the 0.4.16 source (the code or dialog template that loads it, or the registry value that names it) before it is mapped; groups and bitmaps nothing in 0.4.16 loads are left alone. Where a resource shows something set E already draws, it takes that icon through `also`, so 57 new icons, a strip composer and one panel generator cover 179 icon groups and 75 bitmaps. The new art is in `desktop/icons/gen_v6.py`, `strips.py` and `gen_panels.py`; every icon of set E and v2 to v5 is byte for byte what it was.

- **Folder Options (9).** The General tab's six pictures (`shell32.dll` 182 to 187): a folder window with the gold task pane and the same window without it; one window whose folder opens back into itself and two cascaded windows; an item underlined like a link under the link hand, and an item under the arrow pointer with two click rings. The View tab's Folder views picture (`shell32.dll` 37) takes `programsfolder`. The File Types list's last stock types get `certificate` (a landscape page with a rose seal on gold ribbons: `.cer`), `eventlog` (a page of entries led by violet, gold and rose dots: `.evt` and every log in Event Viewer) and `xmlfile` (violet angle brackets round a gold slash: `.xml` and `.xsl`), and `archive`, `html`, `paste`, `wusa` and `display` for `.zip`, `.url` and `.hta`, `.clp`, `.msi` and `.theme`.
- **Devices (9).** Device Manager draws each class with the icon its class key or INF names (`setupapi.dll`): an expansion card (`devcard`, a dusk board on gold fingers with a steel bracket), a display adapter (with a fan and its ports) and a network adapter (with its socket), a mouse seen from above, a printer, and an unknown device (a grey box with a violet question badge). The problem overlays (500 to 502) are small badges in the bottom-left third, where Device Manager lays them over the class icon, each with a hand-tuned 16 px frame. Keyboards, monitors, drives, ports, controllers, USB, the computer and the rest take set E's own drawings through `also`.
- **Toolbar glyphs (29).** Refresh, Home, Redo, Print preview, Large icons, Small icons, List, Sort by name, New folder, Play, Stop, Pause, Add, Remove, Zoom in and out, Rotate both ways, Best fit, Check, Down, Key, Install and Uninstall (a gold parcel with a violet arrow or a rose minus), Science (a flask), the default mark, Portrait and Landscape, and Hibernate (a violet crescent with gold z). With the toolbar set they make up the strips and the Applications Manager's 24 px toolbar and categories.
- **Mouse Keys (10).** The tray states of `stobject.dll` 440 to 449: a mouse whose button is pale gold with a dotted rim when it is selected and solid gold when it is held, and a rose minus when Mouse Keys is off. ReactOS loads them only at 16 px, so each has a hand-tuned 16 px frame.

**Strips.** `strips.py` composes the toolbar strips and small bitmaps programs load from the rendered frames, cell by cell: comctl32's standard, view and history strips at 16 and 24 px (the strips WordPad, the Open and Save dialogs and the help viewer ask for), Device Manager's toolbar and root, the help viewer's toolbar and contents, Internet Explorer's toolbar, the Security tab's principals, the certificate dialog's pictures, and Service Manager's and the image viewer's one-button bitmaps. A strip whose image list keeps alpha is 32-bit with straight alpha; the others are 24-bit over the dialog face with each program's mask colour where the cell is empty.

**Panels.** `gen_panels.py` draws the larger pictures at their own pixel size, with the set's icons inlined and their few words outlined from DejaVu Sans: the 23 Taskbar and Start Menu Properties previews (the Dusk sky over the near-black taskbar with the gold Start button, dark task buttons and the sunken tray, and the two Start menus over the Dusk desktop), the wizard watermarks (the Dusk sky warming to a setting sun, with the wizard's icon in a light frame) and headers, the credential prompt's banner, Display Properties' monitor (its screen exactly where the applet paints the preview, the rest magenta) and Task Manager's tray meter ground.

Every new bare icon ships with the keyline, as every icon shown on a light ground does. `map.json` names each resource, with its source name and what shows it, and lists the strips and panels under `bitmaps` with the stock size and depth.

**Not drawn, by rule.** Groups with frames of a size the render does not make (`regedit.exe` 102 at 12 px, the 64, 72, 76, 192 and 256 px groups), the ReactOS logo art (`user32.dll` 105, `sysdm.cpl` 55 and 56, `userinit.exe`, `welcome.exe`, `logon.scr`), functional colour samples (Display Properties' colour-depth spectra), the time zone map, the Korean and Japanese IME art, the checkbox images, and every group and bitmap no 0.4.16 code, dialog template or registry value loads.

### Explorer toolbar strips

`browseui.dll` 214 to 217, the Explorer toolbar's four strips (24 px and 16 px, normal and hot), are composed by `strips.py` as `explorer-lg.bmp` (1128 × 24) and `explorer-sm.bmp` (752 × 16): 47 cells in the order `toolsband.cpp` indexes them, 32-bit with straight alpha like the stock strips. The stock pair of each size is one picture (hot repeats normal), so the hot resources take the same file. 35 cells are existing masters (several repeat, as stock does: the three view cells are one glyph, Search is twice) and the other 12 are eleven new glyphs drawn in `gen_sweep_strips.py`: Add to Favourites, New window, Details view, Sort by type, size and date, Move or copy items, Portable device (and syncing), Import, Export and Text. All of them have the 24 px profile and the cream-toolbar keyline.

### Program toolbars

`desktop/icons/programs.py` draws the toolbar bitmaps of five programs pixel by pixel (one-bit silhouettes on a 16 × 16 grid, a gold body with a dark gold edge for objects, indigo ink for letters, rose for record and erase, no antialiasing so the programs' colour keys cannot catch a half-covered pixel), and `strips.py` calls it so `render.py` writes them as `bmp/NAME.bmp`: Paint's tool box (`paint-tools`, 256 × 16, sixteen tools) and text bar (`paint-fonts`, 64 × 16), both 24-bit over magenta; WordPad's format bar (`wordpad-format`, 128 × 16) and date button (`wordpad-date`), 4-bit with a 16-entry table whose grey RGB(192, 192, 192) the toolbar maps to the button face; Media Player's eight transport buttons (`mplay-NAME`, 16 × 16, 24-bit over white); and Sound Recorder's five buttons, normal and disabled (`sndrec-NAME[-dis]`, 59 × 29, 32-bit with no alpha, on the classic cream the buttons sit on). Language bar bitmaps 154 and 155 of `msutb.dll` are not drawn: the stock files are text placeholders ("(No Image)") that nothing loads.

### Minesweeper

`desktop/icons/games.py` draws Minesweeper's board pixel by pixel, in the 4-bit layout of the stock files with a 16-entry table, and `render.py` writes it as `minesweeper-faces` (24 × 120, five faces: pressed, cool, dead, surprised, smile), `minesweeper-leds` (13 × 276, twelve counter cells: 0 to 9, the minus sign and the blank, in gold segments on night blue) and `minesweeper-mines` (16 × 256, sixteen tiles: empty, 1 to 8, the raised tile, flag, question mark, exploded mine, wrong flag, mine and pressed question mark). The faces are gold discs on raised cream buttons. The numbers keep the stock hue order (blue, green, red, navy, maroon, teal, ink, grey) because players read the game by those colours. The game copies the cells with `BitBlt`, so there is no key colour.

## Vector masters

All the art is vector. `desktop/icons/gen_e.py` is the canonical source for the icons: it draws every icon and the sheet, and writes `icons/` (the 48 px masters, the `32/`, `24/` and `16/` profiles and the hinted `ID-16.svg` redraws, 939 files) and `sheet.svg`. It imports `folders_g.py` beside it for the folder family, and `gen_v2.py` to `gen_v6.py` for the icons added in v2 to v6. `desktop/icons/gen_panels.py` draws the panels (`desktop/icons/panels/`, 35 masters and their index `panels.json`), and `desktop/icons/strips.py` says which icon each cell of a toolbar strip takes. `desktop/icons/arrows.py` is the canonical source for the arrow (`arrows.py --variant A1 --out DIR` writes the three masters in `desktop/icons/arrow/`); the copy keeps its other variants and its own sheet code, which this repository does not use. The committed [`desktop/icons/svg/`](../desktop/icons/svg/), `desktop/icons/sheet.svg` and `desktop/icons/arrow/` are their output, kept so the masters can be opened and diffed without running anything. Edit the generators, not the SVGs: `bun run check:desktop` regenerates them and fails when they differ from the committed files, and `desktop/icons/SHA256SUMS.masters` records their hashes. Rasters are always rendered from the masters and never edited by hand.

```sh
python3 desktop/icons/gen_e.py OUT_DIR    # writes OUT_DIR/icons/ and OUT_DIR/sheet.svg
python3 -B desktop/icons/arrows.py --variant A1 --out OUT_DIR/arrow
cp -r OUT_DIR/icons/. desktop/icons/svg/ && cp OUT_DIR/sheet.svg desktop/icons/sheet.svg
cp OUT_DIR/arrow/arrow-48.svg OUT_DIR/arrow/arrow-32.svg OUT_DIR/arrow/arrow-16-hinted.svg desktop/icons/arrow/
python3 desktop/icons/gen_panels.py desktop/icons/panels    # needs DejaVu Sans, whose outlines it writes into the masters
(cd desktop/icons && find arrow svg panels -type f | LC_ALL=C sort | xargs sha256sum > SHA256SUMS.masters && sha256sum sheet.svg gen_e.py gen_v2.py gen_v3.py gen_v4.py gen_v5.py gen_v6.py hint16_v2.py folders_g.py arrows.py gen_panels.py strips.py programs.py games.py gen_sweep_*.py sweep_kit.py >> SHA256SUMS.masters)
```

The sheet's text uses whatever sans-serif the renderer finds, so the contact sheet PNG in `docs/images/` is a picture for the docs and is not compared byte for byte.

## The icon sweep

The set above covers the slots people see first. The icon sweep fills in the rest, so that no icon slot of a built ReactOS module is left in its stock picture: new masters are drawn in `desktop/icons/gen_sweep_*.py`, one file per area, and `gen_e.py` loads every file of that name beside it, in name order, through the same `register(gen)` contract as `gen_v2.py` to `gen_v6.py`. A new file needs no change in `gen_e.py`. `sweep_kit.py` is the shared kit those files draw with (it is not itself registered): the badge discs and glyphs, folder-with-badge icons, and a small pixel toolkit for hand-placed 16 px frames in `hint16_v2.py`'s alphabet. `map.json` carries a row for every new icon, and an icon that is the same object as an existing master (a second Recycle Bin, a fourth Control Panel) is not redrawn: its slot is one more `also` entry on the master.

The sweep keeps the rules of the set, and adds these:

- **Two tile shapes, chosen by kind.** The dusk plate (21% corner, sky ramp, lit horizon band) for programs, Control Panel applets, games and the Afterglow mark, with the glyph inside its 28 px live area. A free-standing object (a front face over a back face, a 30% contact shadow for bodies and 20% for symbols) for folders, pages, drives, devices and toolbar symbols. Folders are always the M1 folder, never redrawn.
- **Gold is the one accent**, rose is for error, delete and shut down, violet for question, information, security, network and globes. The lower right corner takes the badge (gold to do or to ask, rose for no, violet for network and information, paper for a clock), because the lower left quarter stays clear for the shortcut arrow.
- **The Dusk sun** (a gold half-disc on a pale horizon inside a sky screen) appears only where the object is a screen or the system itself. The Afterglow mark is the one icon with arcs: it draws the boot logo's composition and fills the slots that held the ReactOS logo.
- **No ReactOS logo, no Microsoft artwork, nothing traced.** Flags are our own geometry. A stock icon is a reference for which slot means what, and nothing more.
- **16, 32 and 48 px, 32-bit, BMP frames only.** ReactOS 0.4.16 reads PNG-compressed frames but scales them down blocky, so none is written. The icons people see small in lists, the tray and Control Panel get a hand-placed 16 px frame; the older DOS and dial-up icons use the generic 16 px profile.
- **The regional flags are kept and not used.** The Canada, France and United Kingdom flag variants (`regional-ca`, `regional-fr`, `regional-gb`) stay in `map.json` as unmapped alternates and the Afterglow for ReactOS fork does not ship them: Regional Options keeps the flagless globe `regional-formats` on every language, because a flag names one country and the default locale is en-CA. ReactOS has one `intl.cpl` icon and no flag art for languages or keyboard layouts, so using a flag later is a source change in the fork.
- **Empty placeholders stay empty.** The 30 icon files that draw nothing in ReactOS today are left as they are.

The sweep's generators, one per area: `gen_sweep_identity.py` (the Setup disc, the help file, the shared folder), `gen_sweep_mark.py` (the Afterglow mark), `gen_sweep_regional.py` (Regional formats and the Canada, France and United Kingdom flags), `gen_sweep_games.py` (Games and Fun and the games' 16 px frames), `gen_sweep_system.py` (Setup, system and Explorer leftovers), `gen_sweep_shell_a.py` and `gen_sweep_shell_b.py` (shell32: folder states, operations, printers, discs, devices, web), `gen_sweep_tools.py` (keyboard keys, Paint, input methods, sound, rosapps) and `gen_sweep_legacy.py` (the DOS machines and program library, modem and dial-up pictures). A badged icon is built from its base master and, where the base has a hand-placed 16 px frame, gets the base's frame with a seven pixel badge over it; the printer has a hand-placed base of its own for that. The legacy set uses the generic 16 px profile.

`desktop/icons/sweep-sheet.py --render OUT_DIR --batch desktop/icons/sweep/WAVE.json --reactos CHECKOUT OUT.png` writes the review sheet of one wave: the stock icon of each slot (read from a ReactOS checkout at run time; no stock file is kept here), the new icon at 48, 32 and 16 px on Dusk and on cream, and the 16 px frame at 4x. The batch files in `desktop/icons/sweep/` say which stock file each row replaces.

## Licence

The art, the generators and the renderer are original to this repository and licensed Apache-2.0 OR MIT, (c) Copyright 2026 Liminal HQ, Scott Morris, like the rest of it (`LICENSE-APACHE`, `LICENSE-MIT`); each SVG carries the header. No ReactOS, Windows or third-party icon was copied, traced or recoloured, and the arrow is not the stock bitmap. The design follows public guidance (Microsoft Learn's app icon design and construction pages, Fluent 2's iconography notes) for grids, radii, sizes and light direction, and nothing from them is reproduced. ReactOS itself is GPL and LGPL code: the icons are separate files, and this repository does not ship a patched ReactOS binary.
