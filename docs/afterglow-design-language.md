# The Afterglow design language

Afterglow is the look Liminal HQ gives the tools it lives in: editor and terminal themes, browser themes, a whole ReactOS desktop, screen savers, small programs and the art around them. This page states the language in one place, for someone building a new Afterglow thing. It describes what the repositories already do; it does not add rules of its own.

**How to read it.** Each statement is marked. **(read: `file`)** means it was read from that file, in this repository unless another repository is named. **(by eye)** means it is a judgement from looking at the rendered art, and could be wrong. Paths outside this repository name the repository first: [afterglow-for-reactos](https://github.com/liminal-hq-labs/afterglow-for-reactos) (the ReactOS remaster), [afterglow-savers](https://github.com/liminal-hq-labs/afterglow-savers), [afterglow-porchlight](https://github.com/liminal-hq-labs/afterglow-porchlight) and [afterfetch](https://github.com/liminal-hq-labs/afterfetch).

## The idea

An afterglow is the light left in the sky after the sun has set. The themes are "the soft orange, rose and purple that linger on the horizon after the light goes, set against a near-black void" **(read: `README.md`)**. The desktop wallpapers say where the name comes from: at dusk "a low sun sets in the lower right third, half behind the back horizon, and its afterglow fades out across a dark sky with a few stars", and "the setting sun is where the Afterglow name comes from" **(read: `docs/desktop-wallpapers.md`)**.

So the language has three parts that recur everywhere: a calm, near-black ground; a warm glow that fades out from one place rather than covering everything; and a small gold sun on a horizon line. The light mode is "the same place at two times of day": by day the sun stands high in a pale sky over softly tinted hills **(read: `docs/desktop-wallpapers.md`)**.

## The palette

![The Afterglow palette: the eleven brand colours, the eight deep light-mode variants, the void, indigo and paper neutral ramps, and the role hues of the five desktop palettes in dark and light.](images/afterglow-palette.png)

_Drawn by `scripts/draw-palette.mjs` from `scripts/palette.mjs` and `WALLPAPER_PALETTES`; the SVG is [`images/afterglow-palette.svg`](images/afterglow-palette.svg)._

Every colour starts in [`scripts/palette.mjs`](../scripts/palette.mjs), which was "distilled from the liminal-hq GitHub organisation" by counting the colour tokens that recur across its repositories **(read: `scripts/palette.mjs`, `README.md`)**.

- **The brand colours** are liminalhq.ca's: the void `#050507`, text `#e0e0e0`, muted text `#b4bfce`, orange `#ffaa40`, rose `#f43f5e` (named `red` in code), purple `#a78bfa`, cyan `#22d3ee` and blue `#60a5fa`, with green `#2ec66a`, yellow `#fbbf24` and grey `#94a3b8` from the app and TUI repositories **(read: `scripts/palette.mjs`)**.
- **The deep variants** are the same hues made darker so they hold 4.5:1 on warm paper, for the light themes: orange `#b45309`, rose `#be123c`, purple `#5e44cc`, cyan `#0e7490`, blue `#2563eb`, green `#15803d`, yellow `#a16207` and grey `#5a6a80` **(read: `scripts/palette.mjs`)**.
- **Three neutral ramps** carry the grounds and text: `void` (the signature near-black), `indigo` (a softer indigo-black, `#0f0e1a` at 900) and `paper` (warm light paper, `#fbfaf6` at 900). Step 100 is the strongest contrast with the ground and 900 is the ground itself **(read: `scripts/palette.mjs`)**.
- **Every hue is a nine-step ramp with the brand colour on step 200**, built by `scripts/hues.mjs`: in dark mode 100 is the colour lifted 45% towards white and 300 to 900 fade towards the ground, so `200` means "the colour at full strength" in every theme **(read: `scripts/hues.mjs`, `docs/theme-format.md`)**.
- **Three theme variants** use them: `afterglow` (void ground, orange accent, purple interactive, and a transparent background where the app allows it), `afterglow-dark` (indigo ground, purple accent, blue interactive) and `afterglow-light` (paper ground, purple accent, blue interactive) **(read: `scripts/hues.mjs`)**.

### What each colour family means

- **Warm accents are the brand and the glow.** Orange, rose and purple are the sunset itself: the glow hues of the signature Dusk scene run orange near the sun, then rose, then purple across the open sky **(read: `docs/desktop-wallpapers.md`)**. Orange is the brand and the accent of `afterglow` **(read: `scripts/hues.mjs`)**.
- **Cool cyan and blue are for information.** The palette pattern is "a warm orange-to-rose-to-purple family of accents, and cool cyan and blue for information" **(read: `README.md`)**.
- **The roles are shared by every target:** purple for keywords, rose for control flow and errors, orange for functions and the brand, green for strings and success, yellow for numbers and warnings, cyan for types and information, blue for constants, variables and links **(read: `README.md`)**.
- **Gold is the sun.** In the wallpapers the sun hue is yellow `#fbbf24` for Dusk and Ember **(read: `scripts/build-wallpapers.mjs`)**; on the ReactOS desktop the gold `#ffaa40` is the accent of the Start button, the default ring and the tick, and the sun of the boot logo and Start orb **(read: `docs/reactos-desktop-colour-schemes.md`, `docs/reactos-desktop-start.md`)**.
- **On the desktop, colour is a role, not decoration.** In the icon set "gold is the one accent, rose is for error, delete and shut down, violet for question, information, security, network and globes" **(read: `docs/reactos-desktop-icons.md`)**.

### The five desktop palettes

The wallpapers, the ReactOS colour schemes, the Setup gallery and the savers share five palettes, each in a dark (dusk) and a light (day) mode **(read: `scripts/build-wallpapers.mjs`, `docs/reactos-desktop-colour-schemes.md`; savers: `afterglow-savers/docs/art.md`)**:

| Palette          | Dusk (dark)                                        | Day (light)                                       | ReactOS caption ramp and accent        |
| ---------------- | -------------------------------------------------- | ------------------------------------------------- | -------------------------------------- |
| Dusk (signature) | Void ground; orange, rose, purple glow; yellow sun | Gold sun high over warm paper and lilac hills     | `#1f2554` navy to `#7a4562` rose; gold |
| Ember            | Void ground; yellow, orange, rose glow; yellow sun | Hot gold sky over rose hills                      | Aubergine to coral; pale gold          |
| Aurora           | Indigo ground; green, cyan, blue, purple; cyan sun | Pale sun in cyan and blue over green hills        | Teal-navy to violet; mint              |
| Graphite         | Void ground; orange and grey glow; orange sun      | Soft warm sun in a pale slate sky over grey hills | Charcoal to warm grey; gold            |
| Indigo           | Indigo ground; purple and blue glow; orange sun    | Gold sun in a lavender sky over blue hills        | Indigo to blue `#3d58a6`; peach-orange |

Dusk is the default everywhere it is offered **(read: `docs/reactos-desktop-colour-schemes.md`; afterglow-for-reactos `docs/decisions.md` SETUP-36)**. The ReactOS style's hand-picked surface steps (`#0c0c10`, `#111116` and the rest) and its gold and rose ramps come from the Liminal Installer's Studio tokens, not from `palette.mjs`, because they need exact steps the nine-step ramps do not contain **(read: `desktop/PROVENANCE.md`)**.

### Contrast rules the validators enforce

These are checks in code, not promises:

- **Text, syntax and Markdown colours keep 4.5:1** in the OpenCode themes; muted text may dip to 3:1 only on the higher raised surfaces, which appear behind hover and selection **(read: `scripts/validate-themes.mjs`)**.
- **3:1 is for non-text elements only** (icons, borders, the selected-tab line, the caret, the gutter, deliberately dim elements); text is 4.5:1 **(read: `scripts/validate-firefox.mjs`, `scripts/validate-tmtheme.mjs`, `scripts/validate-vscode.mjs`, `AGENTS.md` for Claude Code)**.
- **Wallpapers keep the calm centre calm.** Icon labels keep 4.5:1 everywhere in the central 60% of the canvas, and taskbar text keeps 4.5:1 over the front horizon **(read: `scripts/validate-wallpapers.mjs`, `docs/desktop-wallpapers.md`)**.
- **ReactOS title text reaches 4.5:1 on every step of every caption ramp**, and the build stops otherwise; console text is held to 4.5:1 the same way **(read: `desktop/PROVENANCE.md`, `docs/reactos-desktop-colour-schemes.md`)**.
- **Icons shown on light grounds reach 3:1 on cream, white and Dusk at every size**, through a keyline of the shape's own hue rather than an ink outline **(read: `docs/reactos-desktop-icons.md`)**.

## The sun and the horizon

The sun on a horizon is the one motif. It appears as:

- **The wallpapers:** three layered paper horizons with the sun low in the lower right at dusk and high in the upper right by day; the centre stays calm for icons and the bottom stays even for a taskbar **(read: `docs/desktop-wallpapers.md`)**. The sources are [`assets/wallpapers/`](../assets/wallpapers/).
- **The boot logo:** "concentric bands from night blue through dusk violet to rose, a gold sun half set on a pale gold horizon line" with the word Afterglow above "FOR REACTOS" **(read: `docs/reactos-desktop-boot.md`)**. See [`images/afterglow-boot-logo.png`](images/afterglow-boot-logo.png).
- **The Afterglow mark:** the boot logo's composition reduced to an icon, "stepped arcs from dusk to rose around a gold half-sun with a pale cap, on a cream horizon line, dark water below", in flat fills with no blur or gloss. It fills the slots that held the ReactOS logo **(read: `desktop/icons/gen_sweep_mark.py`)**. The master is [`desktop/icons/svg/afterglow-mark.svg`](../desktop/icons/svg/afterglow-mark.svg).
- **The Start orb:** "a navy disc with a gold sun half set on its horizon", and the Start menu banner of the same dusk **(read: `docs/reactos-desktop-start.md`)**. See [`images/afterglow-start.png`](images/afterglow-start.png).
- **The logon and About banners, the Setup art, the Shut Down mark and the card backs** each carry a sun on a horizon or the dusk sky **(read: `docs/reactos-desktop-logon.md`, `docs/reactos-desktop-dialogs.md`, `docs/reactos-desktop-setup.md`, `docs/reactos-desktop-cards.md`)**.
- **The icons use it sparingly.** The Dusk sun (a gold half-disc on a pale horizon inside a sky screen) appears only where the object is a screen or the system itself, and only the mark draws the arcs **(read: `docs/reactos-desktop-icons.md`)**.
- **Afterfetch** prints "an Afterglow sun for every system" beside its facts **(read: afterfetch `README.md`)**.
- **The savers do not draw sunsets.** Their scenes use "stepped bands, round suns, soft horizons", but no saver is a sunset or sunrise scene and no sun bounces; the logon saver is the one deliberate exception (it draws the Start orb's mark) **(read: afterglow-savers `docs/scenes.md`, `docs/art.md`)**.

In the rendered wallpapers the glow stays close to the sun and most of the dusk sky stays near the ground colour, and by day the light comes from the sun in the upper right **(by eye: the 1920 × 1080 renders of every palette)**. The caption bars of the running ReactOS desktop carry the same ramp, deep navy at the left warming to rose at the right **(by eye: a QEMU frame of the remaster's Display Properties)**.

Stepped bands are part of the motif: the wallpapers come in a stepped style of flat bands as well as smooth gradients, the boot logo's sky is ten flat bands, and the savers' shapes are "stepped bands and round suns" **(read: `docs/desktop-wallpapers.md`, `docs/reactos-desktop-boot.md`, afterglow-savers `docs/art.md`)**.

## Shape, light and line

The rules are written down for the icons and the desktop art; other pieces follow them where they draw the same things.

- **Light comes from the upper left.** "The depth language is the house one: light comes from the upper left (the sun's lit cap sits up and left), the edge is a thin tinted line and there is no black ink line" **(read: `docs/reactos-desktop-start.md`)**. Icons have "a 1 px lit band on the top and left" **(read: `docs/reactos-desktop-icons.md`)**.
- **No ink outline, no gloss, no extrusion.** Depth comes from a lighter front face over a deeper back face, a very gentle top-to-bottom ramp and a soft contact shadow; the edge is a thin inner line in a darker tone of the same hue, clipped inside the shape so the silhouette never grows **(read: `docs/reactos-desktop-icons.md`, `desktop/icons/gen_e.py`)**.
- **Generous rounded corners.** The icon plate is a 38 px rounded square on the 48 px grid with an 8 px corner (about 21%); the generator's default rounded rectangle has a 3 px corner on that grid, and pages have 3 px corners with a sharper fold **(read: `desktop/icons/gen_e.py` `plate()`, `RR()` and `page_d()`)**. The visual style's buttons are drawn with a 2 or 3 px corner **(read: `desktop/style/agart.py`)**.
- **Edge weight by size.** The icon edge is 1 px at 30% at 48 px, one screen pixel at 45% at 32 px and a baked solid tone at 16 px, where the ramp, lit band and shadow are dropped; bodies cast a 30% shadow and symbols a 20% one **(read: `desktop/icons/gen_e.py` `PROFILE` and `SHADOW`, `docs/reactos-desktop-icons.md`)**.
- **Small sizes are drawn, not shrunk.** Icons people see at 16 px get a frame placed pixel by pixel **(read: `docs/reactos-desktop-icons.md`)**.
- **Two shapes by kind.** Programs, applets, games and the mark sit on the dusk plate; folders, pages, drives, devices and toolbar symbols stand free **(read: `docs/reactos-desktop-icons.md`)**.

## Windows

- **Chrome is Afterglow, client areas are classic.** The ReactOS style has "dusk captions, a near-black taskbar with a gold Start button, rose and gold accents, classic cream client areas and classic Windows scroll bars" **(read: `desktop/README.md`)**. "In every scheme the system colours an application paints with stay the classic cream scheme" **(read: `docs/reactos-desktop-colour-schemes.md`)**.
- **The caption is 30 px tall** in every scheme (a 4 px frame and a 26 px caption), with the caption buttons' 17 px face and its 2 px clear ring centred in a 21 px box **(read: `docs/reactos-desktop-colour-schemes.md`)**. The caption is a seven-step ramp with a lighter top highlight and no accent colour on the frame's outline **(read: `desktop/PROVENANCE.md`)**.
- **Dark is chrome only.** The dark palettes draw dark chrome over the classic cream window body; real dark interiors are deferred **(read: afterglow-for-reactos `docs/decisions.md` ART-40, `docs/deferred.md`)**.
- **Selection stays visible on cream.** The light schemes use their dark scheme's selection colour, with white text at 6.9:1 or better **(read: `docs/reactos-desktop-colour-schemes.md`)**.

## Type

- **The ReactOS UI face is "Afterglow UI"**, Microsoft's Selawik (SIL Open Font License) scaled and renamed, because Selawik's Reserved Font Name may not be used by a derivative; it is sized to measure like Tahoma 8 pt **(read: afterglow-for-reactos `assets/afterglow/fonts.toml`, `docs/decisions.md` SHELL-80, SHELL-89)**.
- **Adwaita Sans is the possible second face.** It is planned as a second family table, not built **(read: afterglow-for-reactos `assets/afterglow/fonts.toml`)**.
- **Light hinting and greyscale smoothing by default.** New users start with light hinting and greyscale smoothing; RGB and BGR subpixel text works but is a choice, off by default **(read: afterglow-for-reactos `docs/decisions.md` SHELL-77, SHELL-82, SHELL-111)**.
- **Wordmarks are a light face, outlined.** The word Afterglow is set "in a light face" and outlined from Noto Sans Light (boot logo, Start banner) or DejaVu Sans (logon, dialog and Setup art), so no render needs a font **(read: `docs/reactos-desktop-logon.md`, `desktop/PROVENANCE.md`)**.

## Motion and sound

- **Motion is slow and steady.** The working and busy pointers turn a travelling arc in eight steps of 0.1 s **(read: `docs/reactos-desktop-pointers.md`)**. The boot palette fades in over 12 steps of 15 ms **(read: `docs/reactos-desktop-boot.md`)**.
- **The savers are calm and keep a screen safe.** Six ship with the ReactOS remaster (Collection, Cracktro, Ink, Logon, Maze and Twilight) and replace ReactOS's own **(read: afterglow-for-reactos `docs/decisions.md` SHELL-100, SHELL-101)**. Their rules: most of the frame stays near the ground, colours run through ramps rather than rainbows, nothing bright holds still for more than 8 seconds, and the logon saver's `Calm` setting slows its motion and holds its sun still **(read: afterglow-savers `docs/art.md`, `docs/decisions.md` SAV-D12, SAV-D97)**.
- **Banners respect reduced motion.** Repository hero banners animate with SMIL only and carry a static copy of every animated part for `prefers-reduced-motion` **(read: afterglow-porchlight `assets/hero.svg`, afterglow-savers `art/gen-hero.py`)**.
- **Sound is a dusk palette in sound:** "a warm, glassy pluck … in D major. Arriving sounds rise …, leaving sounds fall …, and the things you do all day … are short, round ticks and glides. Warnings are low and gentle, never shrill." Every sound is synthesized from sine partials by a script, with no recording or third-party sample **(read: `docs/reactos-desktop-sounds.md`)**.

## Words

- **Canadian English** in every string, comment and document (`colour`, `centre`, `licence`) **(read: `AGENTS.md`; afterglow-for-reactos `AGENTS.md`)**, and the ReactOS remaster starts in English (Canada) with 24-hour time and ISO dates **(read: afterglow-for-reactos `docs/decisions.md` SETUP-27, SETUP-28)**.
- **Plain and factual.** Write the result for the reader who meets it later, not the story of how it was made **(read: `AGENTS.md` "Authoring Voice")**.
- **Say what is ours.** Afterglow's copyright line reads "Afterglow additions © 2026 Liminal HQ": "additions" says what is Afterglow's, and it names no licence **(read: `docs/reactos-desktop-boot.md`, `docs/reactos-desktop-dialogs.md`)**.

## Do and don't

- **Do** start every colour from `scripts/palette.mjs` or a palette table built on it, and keep the meanings: gold the accent and the sun, rose for error and delete, cool hues for information **(read: as above)**.
- **Do** keep the ground calm and let the glow come from one place **(read: `docs/desktop-wallpapers.md`)**.
- **Do** say "unofficial" wherever a user could be misled, and use "ReactOS" only descriptively ("FOR REACTOS", "not endorsed by the ReactOS project") **(read: afterglow-for-reactos `AGENTS.md`, `docs/decisions.md` AF-5; `docs/reactos-desktop-setup.md`)**.
- **Don't** put the ReactOS logo, orb or wordmark art in Afterglow art; the mark fills the slots that held it **(read: `docs/reactos-desktop-setup.md`, `desktop/icons/gen_sweep_mark.py`)**.
- **Do** keep ReactOS's credits: no ReactOS copyright text is removed or edited, and Afterglow's line is added beside it **(read: afterglow-for-reactos `docs/decisions.md` REL-20; `docs/reactos-desktop-dialogs.md`)**.
- **Don't** use a Microsoft file, or copy, trace or recolour another visual style, icon set or pointer set **(read: afterglow-for-reactos `AGENTS.md`; `desktop/PROVENANCE.md`)**. Selawik is the one Microsoft-made source, used under its open font licence and renamed **(read: afterglow-for-reactos `assets/afterglow/fonts.toml`)**.
- **Do** give each repository's hero banner a scene and palette of its own: Porchlight's is a hanging lantern in a "dusk lantern" violet and gold, the savers' a plum, magenta, peach and aqua collage, and afterfetch's the Afterglow sun in the Dusk colours **(read: afterglow-porchlight `docs/new-project.md`, `docs/decisions.md` WLC-56; afterglow-savers `art/gen-hero.py`; afterfetch `assets/hero.svg`)**.
- **Do** treat Christmas as the one seasonal variant: the boot logo with the sun in a red Santa hat, shown from 20 to 31 December, drawn through the same 16-colour palette with one entry changed **(read: `docs/reactos-desktop-boot.md`; afterglow-for-reactos `docs/decisions.md` BOOT-24, BOOT-25)**. No other seasonal art was found in the repositories.
- **Do** draw from a generator and commit its output; never edit a generated file by hand **(read: `AGENTS.md`, `desktop/PROVENANCE.md`)**.

## The family

These Liminal HQ repositories share the language:

- **This repository** holds the palette and the themes for OpenCode, VS Code, Midnight Commander, Claude Code, Forgejo, the Codex CLI with bat and delta, and Firefox, Chrome and Edge, plus the wallpapers and every piece of ReactOS desktop art **(read: `README.md`)**.
- **[afterglow-for-reactos](https://github.com/liminal-hq-labs/afterglow-for-reactos)**, the unofficial ReactOS remaster, takes the rendered desktop art from here and adds the font, the defaults and the Setup choices **(read: its `AGENTS.md`)**.
- **[afterglow-savers](https://github.com/liminal-hq-labs/afterglow-savers)**: "Four screensavers and a collection in the Afterglow colours", with the palettes copied from `palette.mjs` and `WALLPAPER_PALETTES` **(read: its `README.md`, `docs/art.md`)**.
- **[afterglow-porchlight](https://github.com/liminal-hq-labs/afterglow-porchlight)**: the welcome program of the ReactOS remaster **(read: its `README.md`)**.
- **[afterfetch](https://github.com/liminal-hq-labs/afterfetch)**: "A tiny system-information command with an Afterglow sun for every system" **(read: its `README.md`)**.

## What this page does not verify

It summarises the repositories as they are at the time of writing. The palette sheet is checked against nothing but its generator; the two **(by eye)** judgements are one person's reading of renders and one QEMU frame; and how a theme looks in a particular terminal, editor or browser is verified only where that theme's own document says so.
