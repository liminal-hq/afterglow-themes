# Afterglow

<p align="center">
  <img src="assets/hero.svg" alt="Afterglow — Liminal HQ colour themes for the tools you live in" width="100%">
</p>

<p align="center">
  <a href="https://github.com/liminal-hq/afterglow-themes/actions/workflows/ci.yml"><img src="https://github.com/liminal-hq/afterglow-themes/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/liminal-hq/afterglow-themes/releases"><img src="https://img.shields.io/github/v/release/liminal-hq/afterglow-themes?include_prereleases&color=f97316" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/OpenCode-V2%20themes-1f6feb" alt="OpenCode V2 themes">
  <img src="https://img.shields.io/badge/VS%20Code-themes-a78bfa" alt="VS Code themes">
  <img src="https://img.shields.io/badge/Midnight%20Commander-skins-ffaa40" alt="Midnight Commander skins">
  <img src="https://img.shields.io/badge/Claude%20Code-themes-d97757" alt="Claude Code themes">
  <img src="https://img.shields.io/badge/Forgejo-themes-fb923c" alt="Forgejo themes">
  <img src="https://img.shields.io/badge/Cinnamon%20%C2%B7%20GTK%203-themes-ffaa40" alt="Cinnamon and GTK 3 themes">
  <img src="https://img.shields.io/badge/Codex%20%C2%B7%20bat%20%C2%B7%20delta-tmThemes-f43f5e" alt="Codex, bat and delta TextMate themes">
  <img src="https://img.shields.io/badge/Firefox%20%C2%B7%20Chrome%20%C2%B7%20Edge-themes-4285f4" alt="Firefox, Chrome and Edge themes">
  <img src="https://img.shields.io/badge/licence-Apache--2.0%20OR%20MIT-3fb950" alt="Licence: Apache-2.0 OR MIT">
</p>

Afterglow is the Liminal HQ colour theme for the [OpenCode](https://opencode.ai) terminal UI, for VS Code, for [Midnight Commander](https://midnight-commander.org), for [Claude Code](https://code.claude.com), for [Forgejo](https://forgejo.org), and for the [Codex](https://developers.openai.com/codex) CLI, [bat](https://github.com/sharkdp/bat) and [delta](https://github.com/dandavison/delta) through TextMate themes, for Firefox, Chrome and Edge, and for the [Cinnamon](https://github.com/linuxmint/cinnamon) desktop: the soft orange, rose and purple that linger on the horizon after the light goes, set against a near-black void. Most come in three variants, and the OpenCode and Midnight Commander ones have a see-through variant so your terminal's own background and blur show through.

> **Status:** early development. The themes are complete and pass the schema and contrast checks in CI. The OpenCode themes target the V2 theme format and are tested against OpenCode v2.0.21. The VS Code extension is not yet published to the Marketplace; install it from a release. The Claude Code themes follow Claude Code's custom theme format, which Anthropic documents but does not version, and the TextMate themes have not been loaded in Codex, bat or delta yet (see the docs for what was verified). The Firefox, Chrome and Edge themes are unsigned and unpublished, so they load temporarily or unpacked (see the install steps).

## The OpenCode themes

| Theme             | Mode  | What it is                                                                                                                                                                                |
| ----------------- | ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `afterglow`       | Dark  | The signature theme. The liminalhq.ca void with brand orange and purple accents and a transparent background, so your terminal's opacity or blur shows through. Dialogs stay near-opaque. |
| `afterglow-dark`  | Dark  | A solid, deep indigo-black theme with purple and blue accents, for terminals without transparency or when you want a calmer, flatter surface.                                             |
| `afterglow-light` | Light | A warm paper theme with deeper accents that hold 4.5:1 contrast on light backgrounds.                                                                                                     |

All three cover every OpenCode surface: text and actions, backgrounds and raised panels, borders, diffs, syntax highlighting and Markdown.

## The VS Code themes

| Theme             | Mode  | What it is                                                                |
| ----------------- | ----- | ------------------------------------------------------------------------- |
| `Afterglow`       | Dark  | The `#050507` void with orange accents, for a deep, high-contrast editor. |
| `Afterglow Dark`  | Dark  | A softer deep indigo-black with purple accents.                           |
| `Afterglow Light` | Light | A warm paper theme with deeper accents that hold 4.5:1 contrast.          |

The syntax colouring keeps every TextMate scope rule and semantic token override from VS Code's built-in **Dark+** and **Light+** themes, recoloured with the Afterglow palette, so languages colour the way you expect. The editor, tabs, side bar, status bar, panels and terminal are all coloured deliberately rather than inherited from VS Code's defaults. See [docs/vscode-theme.md](docs/vscode-theme.md).

## The Midnight Commander skins

| Skin              | Mode  | What it is                                                                                                                                                                                                   |
| ----------------- | ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `afterglow`       | Dark  | The `#050507` void with orange accents. The panels, viewer and editor use the terminal's own background, so transparency and blur show through (contrast is guaranteed on a near-black terminal background). |
| `afterglow-dark`  | Dark  | Solid deep indigo-black with purple accents.                                                                                                                                                                 |
| `afterglow-light` | Light | Warm paper with deeper accents that hold 4.5:1 contrast.                                                                                                                                                     |

Every section of the skin is coloured deliberately: the file list and file types, the cursor and marked files, menus, dialogs, errors, the button bar, the help, viewer, editor and diff viewer. Each skin also has a `-256` fallback (for example `afterglow-dark-256`) for terminals that report 256 colours but not truecolour. See [docs/mc-skin.md](docs/mc-skin.md).

## The Claude Code themes

| Theme             | Mode  | What it is                                                                              |
| ----------------- | ----- | --------------------------------------------------------------------------------------- |
| `Afterglow`       | Dark  | The `#050507` void with the orange accent, on Claude Code's `dark` preset.              |
| `Afterglow Dark`  | Dark  | A softer deep indigo-black with the purple accent, on the `dark` preset.                |
| `Afterglow Light` | Light | A warm paper theme with deeper accents that hold 4.5:1 contrast, on the `light` preset. |

Each theme sets all 72 colour tokens Claude Code defines, from the same role hues as the other themes: the spinner and brand, modes and dialogs, status colours, diffs, transcript backgrounds, subagent colours and the usage meter. Claude Code draws on your terminal's own background, so there is no transparency to set, and fenced code blocks use Claude Code's own syntax colours. See [docs/claude-code-theme.md](docs/claude-code-theme.md).

## The Forgejo themes

| Theme             | Mode       | What it is                                                                                   |
| ----------------- | ---------- | -------------------------------------------------------------------------------------------- |
| `afterglow`       | Dark       | The `#050507` void for the header with orange as the primary colour.                         |
| `afterglow-dark`  | Dark       | Deep indigo-black with purple as the primary colour.                                         |
| `afterglow-light` | Light      | Warm paper with a deeper purple primary colour.                                              |
| `afterglow-auto`  | Follows OS | `afterglow-light` in light mode and `afterglow` in dark mode, like Forgejo's own auto theme. |

Each theme imports one of Forgejo's own themes and recolours its grey ramp and primary colour from the Afterglow palette, so everything else (syntax highlighting, diffs, alerts) stays as Forgejo draws it. There is also an Afterglow avatar for the instance's own commit signature. See [docs/forgejo-theme.md](docs/forgejo-theme.md).

## The Cinnamon themes

| Palette              | What it is                                                                    |
| -------------------- | ----------------------------------------------------------------------------- |
| `Afterglow-Dusk`     | Indigo-black, with a navy-to-rose title bar and gold accents.                 |
| `Afterglow-Ember`    | Warm brown-black, with an aubergine-to-coral title bar and pale gold accents. |
| `Afterglow-Aurora`   | Blue-black, with a teal-to-violet title bar and mint accents.                 |
| `Afterglow-Graphite` | Near-neutral grey, with a charcoal title bar and gold accents.                |
| `Afterglow-Indigo`   | Violet-blue black, with an indigo-to-blue title bar and peach accents.        |

Each palette also has a light theme, with `-Light` on the end of its name. Each theme covers the Cinnamon shell, the window borders, GTK 3 apps, and the `libadwaita` apps on Linux Mint (such as Calculator and Ghostty), with the character of Afterglow's ReactOS desktop. The `Afterglow` icon theme goes with all of them, with gold folders, or red, purple, blue, cyan, green or grey ones as `Afterglow-Red` and so on. There are two colour schemes for the text editor as well. The ReactOS pointers come along as `Afterglow-Dark-Gold`, `Afterglow-Light-Gold` and `Afterglow-White`, with animated busy pointers. There is a sound theme too, with 26 soft, glassy sounds in Ogg Vorbis. A panel applet, **Afterglow Day and Night**, changes from the light theme to the dark one after sunset and back at sunrise, and the wallpaper with it if you like. See [docs/cinnamon-theme.md](docs/cinnamon-theme.md).

## The LibreOffice themes

An extension for LibreOffice 26.2 and later with the same ten palettes, for the page, the desk around it, Calc's grid and the code editors. It brings Afterglow icons too, in a light and a dark version. See [docs/libreoffice-theme.md](docs/libreoffice-theme.md).

## The Firefox, Chrome and Edge themes

| Theme             | Mode  | What it is                                                       |
| ----------------- | ----- | ---------------------------------------------------------------- |
| `Afterglow`       | Dark  | The `#050507` void with the orange accent.                       |
| `Afterglow Dark`  | Dark  | A softer deep indigo-black with the purple accent.               |
| `Afterglow Light` | Light | A warm paper theme with deeper accents that hold 4.5:1 contrast. |

Firefox gets all 38 colours its theme manifest defines, and Chrome and Edge share one Manifest V3 theme with the 16 colours Chromium reads: the tab strip, toolbar, address bar, menus and sidebar (Firefox) and the new tab page. The dark Firefox themes also carry a faint SVG glow of the accent hues behind the tab strip and toolbars, like the liminalhq.ca background (Chromium only takes PNG theme images, so Chrome and Edge stay flat). Web pages keep their own colours, and neither browser has a see-through variant. See [docs/browser-themes.md](docs/browser-themes.md).

## The Codex, bat and delta themes

| Theme             | Mode  | What it is                                                             |
| ----------------- | ----- | ---------------------------------------------------------------------- |
| `afterglow`       | Dark  | The `#050507` void with an orange caret, for deep, high-contrast code. |
| `afterglow-dark`  | Dark  | A softer deep indigo-black with the purple accent.                     |
| `afterglow-light` | Light | A warm paper theme with deeper accents that hold 4.5:1 contrast.       |

These are standard TextMate `.tmTheme` files, with the same syntax colours as the VS Code themes. The Codex CLI uses them to highlight fenced code blocks and diffs, and bat and delta read the same format. See [docs/tmtheme.md](docs/tmtheme.md).

## Desktop wallpapers

The same landscape of layered paper horizons in wallpaper form, at two times of day: dusk in the dark wallpapers, a low sun setting with its glow fading across a calm sky, and full day in the light ones, the sun high in a bright sky. It comes in five palettes (`dusk`, `indigo`, `ember`, `aurora` and `graphite`), each in dark and light, with flat stepped bands for 16-bit and 256-colour displays or smooth gradients for 24-bit and 32-bit ones. The SVG sources are in `assets/wallpapers/`, and `bun run render:wallpapers` renders PNGs at 3840×2160, 2560×1440 and 1920×1080 and 1024×768 BMPs for ReactOS. See [docs/desktop-wallpapers.md](docs/desktop-wallpapers.md).

## Desktop pointers

A matching set of 14 mouse pointers for ReactOS, drawn procedurally in navy with a gold rim so they read on the dark desktop and on a white page. A scheme file adds them to the Mouse control panel, and a patch tool makes them the system pointers in your own copy of `user32.dll`. See [docs/reactos-desktop-pointers.md](docs/reactos-desktop-pointers.md).

![The Afterglow pointers on a dark and on a cream background: enlarged four times, then at true size. In order: arrow, help, working, busy, crosshair, text, unavailable, vertical resize, horizontal resize, two diagonal resizes, move, up arrow, hand, then a second frame of working and of busy.](docs/images/afterglow-pointers.png)

_The Afterglow pointers at 4× and at true size, on the dark desktop and on cream._

## ReactOS logon banner

The banner and bar at the top of the ReactOS logon boxes, drawn as vector masters and rendered to the exact 413 × 72 and 413 × 5 24-bit bitmaps `msgina.dll` uses. It is Afterglow art with no ReactOS logo, and the release zip carries the masters and the BMPs. See [docs/reactos-desktop-logon.md](docs/reactos-desktop-logon.md).

![The Afterglow logon banner and bar at twice their size.](docs/images/afterglow-logon-banner.png)

## ReactOS boot logo

The logo on the ReactOS kernel boot screen, drawn as a vector master and rendered to the exact 414 × 366 16-colour bitmap the kernel resource needs, in both uncompressed and RLE4 form (11,288 bytes in a 16,504-byte slot). It is Afterglow art with no ReactOS logo, and the release zip carries the master, the palette and the bitmaps. See [docs/reactos-desktop-boot.md](docs/reactos-desktop-boot.md).

![The Afterglow boot logo at twice its size.](docs/images/afterglow-boot-logo.png)

## ReactOS Start orb and menu banner

The Start button orb and the strip down the left of the Start menu, drawn as vector masters (the dusk badge and a dusk banner with the Afterglow name) and rendered to the 25 × 20 32-bit and 21 × 233 24-bit images `explorer.exe` uses. The release zip carries the masters and the DIBs. See [docs/reactos-desktop-start.md](docs/reactos-desktop-start.md).

![The Afterglow Start orb and menu banner.](docs/images/afterglow-start.png)

## Desktop icons

A set of 73 icons and a shortcut arrow for the ReactOS desktop (shell objects, Control Panel applets, drives, file types, dialogs and the Start menu), drawn as vector masters in the language of the Afterglow folder and rendered by script to 16, 32 and 48 px as one `.ico` per icon, with a map from each icon id to the ReactOS icon it replaces. See [docs/reactos-desktop-icons.md](docs/reactos-desktop-icons.md).

## Install

### OpenCode

Download the latest bundle from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases), then unpack it into OpenCode's global themes directory:

```sh
mkdir -p ~/.config/opencode/themes
unzip afterglow-themes-v*.zip -d ~/.config/opencode/themes
```

Restart OpenCode, run `/themes` and pick an Afterglow theme. To make it the default, set it in `~/.config/opencode/cli.json`:

```json
{
	"theme": { "name": "afterglow", "mode": "dark" }
}
```

A project's `.opencode/themes/` directory works too, if you only want Afterglow for one project. Each release also lists a `SHA256SUMS` file so you can check the download.

### VS Code

Download `afterglow-vscode-vX.Y.Z.vsix` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and install it:

```sh
code --install-extension afterglow-vscode-v*.vsix
```

Then run **Preferences: Color Theme** (`Ctrl+K Ctrl+T`) and pick an Afterglow theme.

### Midnight Commander

Download `afterglow-mc-skins-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unpack it into mc's skins directory:

```sh
mkdir -p ~/.local/share/mc/skins
unzip afterglow-mc-skins-v*.zip -d ~/.local/share/mc/skins
```

Then start mc with `mc -S afterglow`, or pick a skin under **Options > Appearance** and save the setup. The skins need mc 4.8.19 or newer built against S-Lang 2.3.1 or newer on a 64-bit system, and truecolour needs `COLORTERM=truecolor` (or `24bit`) in a terminal that supports it, with `TERM=xterm-256color`. If your terminal or session cannot offer that (over SSH, for example), use the `-256` skin: `mc -S afterglow-256`. Without `COLORTERM`, mc rounds the truecolour skins down to 16 colours, which looks wrong. The mc editor's syntax colours come from your terminal's own palette rather than the skin.

### Claude Code

Download `afterglow-claude-code-themes-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unpack it into Claude Code's themes directory:

```sh
mkdir -p ~/.claude/themes
unzip afterglow-claude-code-themes-v*.zip '*.json' -d ~/.claude/themes
```

Then run `/theme` in Claude Code and pick **Afterglow**, **Afterglow Dark** or **Afterglow Light** from the custom themes at the end of the list. If you keep your Claude Code configuration somewhere else, use `$CLAUDE_CONFIG_DIR/themes` instead. Restart Claude Code once if the `themes` directory did not exist when it started.

### Forgejo

Download `afterglow-forgejo-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unpack the `.css` files into `public/assets/css/` of Forgejo's custom directory (`/data/gitea` in the container image). Then list the themes in `app.ini` and restart Forgejo:

```ini
[ui]
THEMES = forgejo-auto,forgejo-light,forgejo-dark,afterglow-auto,afterglow,afterglow-dark,afterglow-light
```

Choose one under **Settings > Appearance**. `bun run install:forgejo -- --custom <dir> --signing-email <address>` does the copying from a checkout and also installs the instance avatar. See [docs/forgejo-theme.md](docs/forgejo-theme.md).

### Cinnamon

Download `afterglow-cinnamon-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unpack it into `~/.themes`:

```sh
mkdir -p ~/.themes
unzip afterglow-cinnamon-v*.zip 'Afterglow-*' -d ~/.themes
```

For the icons, unpack `afterglow-icons-vX.Y.Z.zip` the same way into `~/.local/share/icons`, and for the mouse pointers, `afterglow-linux-pointers-vX.Y.Z.zip` into `~/.icons`. For the sounds, unpack `afterglow-linux-sounds-vX.Y.Z.zip` into `~/.local/share/sounds` and run `~/.local/share/sounds/Afterglow/use-sounds.sh`. The day and night applet, `afterglow-day-night-applet-vX.Y.Z.zip`, goes into `~/.local/share/cinnamon/applets`, and you add it to the panel in System Settings > Applets. Then choose a theme such as **Afterglow-Dusk**, and the **Afterglow** icons (or a folder colour such as **Afterglow-Red**), in System Settings > Themes. For the text editor, copy the two files in the zip's `editor` folder into `~/.local/share/gtksourceview-4/styles` and choose one in the editor's Preferences > Theme. `bun run install:cinnamon` does all the copying from a checkout.

### LibreOffice

Download `afterglow-libreoffice-vX.Y.Z.oxt` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases), add it in **Tools > Extensions**, then choose a theme such as **Afterglow Dusk** in **Tools > Options > LibreOffice > Appearance**. Clear **Use white document background** there to colour the page too, and choose the Afterglow icons under **Icons**. `bun run install:libreoffice` adds it from a checkout.

### Firefox

Afterglow's Firefox themes are unsigned, and Firefox only keeps signed add-ons, so load one temporarily: open `about:debugging#/runtime/this-firefox`, choose **Load Temporary Add-on** and pick the `manifest.json` in a theme's folder under `firefox/themes/` (or the release's `.xpi`). It lasts until Firefox restarts. Firefox Developer Edition, Nightly and ESR can install the `.xpi` for good once `xpinstall.signatures.required` is `false`.

### Chrome and Edge

Download `afterglow-chromium-themes-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases) and unzip it. Open `chrome://extensions` (or `edge://extensions`), turn on **Developer mode**, choose **Load unpacked** and pick `afterglow`, `afterglow-dark` or `afterglow-light`. See [docs/browser-themes.md](docs/browser-themes.md) for the details and limits.

### Codex, bat and delta

Download `afterglow-tmthemes-vX.Y.Z.zip` from the [releases page](https://github.com/liminal-hq/afterglow-themes/releases). For the Codex CLI (v0.105 or newer), unpack it into the Codex themes directory:

```sh
mkdir -p ~/.codex/themes
unzip afterglow-tmthemes-v*.zip '*.tmTheme' -d ~/.codex/themes
```

Then run `/theme` in Codex and pick `afterglow`, `afterglow-dark` or `afterglow-light`, or set it in `$CODEX_HOME/config.toml` (`~/.codex/config.toml` by default):

```toml
[tui]
theme = "afterglow-dark"
```

Codex uses the theme for syntax highlighting in code blocks and diffs only. For bat, copy the same files into bat's themes directory and rebuild its cache:

```sh
mkdir -p "$(bat --config-dir)/themes"
unzip afterglow-tmthemes-v*.zip '*.tmTheme' -d "$(bat --config-dir)/themes"
bat cache --build
bat --theme="Afterglow Dark" README.md
```

delta takes bat's themes, so set `syntax-theme = Afterglow Dark` under `[delta]` in your git config once bat knows them.

### From source

With [Bun](https://bun.sh) installed:

```sh
git clone https://github.com/liminal-hq/afterglow-themes.git
cd afterglow-themes
bun install
bun run install:themes
```

This builds the themes and copies them into `~/.config/opencode/themes/` (or `$XDG_CONFIG_HOME/opencode/themes/`). For Midnight Commander, run `bun run install:mc` to copy the skins into `~/.local/share/mc/skins/` (or `$XDG_DATA_HOME/mc/skins/`). `bun run install:claude` copies the Claude Code themes into `~/.claude/themes/` (or `$CLAUDE_CONFIG_DIR/themes/`), and `bun run install:tmtheme` copies the TextMate themes into `~/.codex/themes/` (or `$CODEX_HOME/themes/`).

## Transparency

The `afterglow` OpenCode theme sets the main background to `transparent` and keeps raised surfaces such as the prompt and tool blocks a solid dark tone (OpenCode does not appear to blend a box with your terminal background), so the effect depends on your terminal supporting background opacity (Kitty, Alacritty, WezTerm, Ghostty and Windows Terminal all do). If you would rather have a solid background, use `afterglow-dark`. The `afterglow` Midnight Commander skin works the same way, using the terminal's default background for the panels. Claude Code never paints a page background, so its themes already let your terminal show through. A `.tmTheme` has one opaque background, so the TextMate themes do not have a see-through variant.

## Where the colours come from

The palette was gathered by scanning the [Liminal HQ](https://github.com/liminal-hq) repositories for colour tokens and counting what recurs. The pattern is a calm near-black background, a warm orange-to-rose-to-purple family of accents, and cool cyan and blue for information.

- **The void and the accents** come from liminalhq.ca: `#050507` for the background, `#e0e0e0` for text, `#b4bfce` for muted text, and the orange `#ffaa40`, rose `#f43f5e`, purple `#a78bfa`, cyan `#22d3ee` and blue `#60a5fa` accents.
- **Greens and yellows** (`#2ec66a`, `#fbbf24`) recur across SMDU, Threshold and Flow.
- **The solid dark surfaces** (`#0f0e1a`, `#1a1828`) come from Jar and the indigo-black tones used across the apps.
- **The light paper theme** uses Jar's warm `#fbfaf6` and `#2b2a33`, Cadence's `#5e44cc` purple and surface tones, and Threshold's `#2563eb` blue.
- **The roles are shared by every target**: purple keywords, rose control flow and errors, orange functions and the brand, green strings and success, yellow numbers and warnings, cyan types and information, and blue constants, variables and links.

See [docs/theme-format.md](docs/theme-format.md) for how the palette becomes OpenCode tokens and the design decisions behind the themes.

The design language as a whole (the palette and what each colour means, the sun on the horizon, shapes and light, windows, type, motion and sound, words, and what to do and not do) is in [docs/afterglow-design-language.md](docs/afterglow-design-language.md), for anyone building a new Afterglow thing.

## Development

The themes are generated, so edit the palette and rebuild rather than editing the JSON by hand.

```sh
bun install
bun run build            # regenerate themes/, vscode/themes/, mc/skins/, claude/themes/, tmtheme/, forgejo/themes/, cinnamon/themes/, cinnamon/icons/, cinnamon/editor/, libreoffice/extension/, firefox/themes/ and chromium/themes/
bun run validate:themes  # check the schema rules and 4.5:1 text contrast
bun run validate         # the full local gate that mirrors CI
bun run bundle           # build the release assets (including the .vsix and the desktop zips) into dist/release; needs llvm-rc, lld-link, rsvg-convert and Pillow, or AFTERGLOW_SKIP_REACTOS=1
```

- `scripts/palette.mjs` holds the brand colours, the deeper light-mode variants and the neutral ramps.
- `scripts/build.mjs` turns them into OpenCode V2 themes. Each hue is a nine-step ramp with the brand colour on step `200`, matching how OpenCode's built-in themes are laid out.
- `scripts/build-vscode.mjs` builds the VS Code themes from the same palette, using the Dark+ and Light+ scope rules in `vscode/upstream/` as the structural base.
- `scripts/build-mc.mjs` builds the Midnight Commander skins (truecolour and 256-colour) from the same palette, and `scripts/validate-mc.mjs` checks every section and key against `scripts/mc-skin-keys.json`, the colour syntax and about 80 contrast pairs per skin.
- `scripts/build-claude.mjs` builds the Claude Code themes (all 72 tokens, listed in `scripts/claude-theme-tokens.json`) and `scripts/validate-claude.mjs` checks the file schema, the tokens, the colour syntax and about 80 contrast pairs per theme.
- `scripts/build-forgejo.mjs` builds the Forgejo themes (a grey ramp, a primary colour ramp and an `@import` of Forgejo's own theme each) and `scripts/validate-forgejo.mjs` checks every variable against `scripts/forgejo-theme-variables.json`, the imports and about 60 contrast pairs per theme.
- `scripts/build-cinnamon.mjs` builds the Cinnamon themes (the shell stylesheet and its art, and the GTK 3 stylesheet that also draws the window borders) from `scripts/cinnamon-roles.mjs`, and `scripts/validate-cinnamon.mjs` checks the class names against `scripts/cinnamon-theme-names.json`, the imports, the art and at least 64 contrast pairs per theme. `scripts/cinnamon-icons.mjs` maps the ReactOS icon masters onto Linux icon names for the `Afterglow` icon theme. `scripts/cinnamon-adwaita.mjs` writes the `libadwaita` stylesheet, and `scripts/cinnamon-editor.mjs` the text editor schemes, from the VS Code themes.
- `scripts/build-tmtheme.mjs` converts the recoloured VS Code token colours into `.tmTheme` files, so the syntax colours have one source, and `scripts/validate-tmtheme.mjs` checks the plist, the global settings, the scopes against the VS Code themes and the contrast.
- `scripts/browser-roles.mjs` maps the ramps onto the roles both browsers need. `scripts/build-firefox.mjs` and `scripts/build-chromium.mjs` build the Firefox and the Chrome and Edge theme manifests from it, and `scripts/validate-firefox.mjs` and `scripts/validate-chromium.mjs` check the keys (`scripts/firefox-theme-keys.json`, `scripts/chromium-theme-keys.json`), the colour syntax and the contrast.
- `scripts/build-wallpapers.mjs` draws the desktop wallpapers from a palette table, `scripts/validate-wallpapers.mjs` checks their colours, structure and contrast, and `scripts/render-wallpapers.mjs` renders and dithers the PNGs and BMPs.
- `scripts/validate-themes.mjs` mirrors the V2 theme schema bundled in OpenCode (the published JSON schema for V2 themes is not available yet), resolves every reference, and checks the contrast of text, syntax and Markdown colours. `scripts/validate-vscode.mjs` does the same for the VS Code themes (about 90 foreground and background pairs, with alpha composited first) and also checks every colour key against VS Code's published list.

CI runs the format check, the licence-header check, the theme build and validation (including a check that the committed JSON matches what the palette generates), Markdown and workflow linting, and a zizmor security audit of the workflows.

## Releases

Releases are tagged `vX.Y.Z` on `main`, and the tag must match the `version` in `package.json`. The release workflow runs the full validation, then attaches the three OpenCode theme files, a zip bundle, the VS Code `.vsix`, the Midnight Commander skins zip, the Claude Code themes zip, the Forgejo themes zip, the Cinnamon themes zip, the icons zip, the Linux pointers zip, the Linux sounds zip, the day and night applet zip, the LibreOffice extension, the TextMate themes zip, a Firefox `.xpi` per theme, the Chrome and Edge themes zip, the wallpapers zip (`afterglow-wallpapers-vX.Y.Z.zip`), the ReactOS desktop zip (`afterglow-reactos-desktop-vX.Y.Z.zip`: both styles, the eight colour schemes, the pointers, the logon banner, the boot logo, the Start orb and menu banner, the icon set and the shortcut arrow, with no patched binary) and a `SHA256SUMS` file to a GitHub release with generated notes.

## Contributing

Read [AGENTS.md](AGENTS.md) for the conventions: Canadian spelling, Conventional Commits, the pull request format and the labels. If a colour looks off in your terminal, open an issue with a screenshot and the OpenCode version.

## Licence

Dual-licensed under [Apache-2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT), at your option.
