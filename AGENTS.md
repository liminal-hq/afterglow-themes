# AGENTS.md

## Table of Contents

- [Project Status](#project-status)
- [Localization and Spelling](#localization-and-spelling)
- [Markdown Formatting](#markdown-formatting)
- [Authoring Voice](#authoring-voice)
- [Commit Messages](#commit-messages)
- [Pull Request Titles](#pull-request-titles)
- [Pull Request Content](#pull-request-content)
- [Pull Request Labels](#pull-request-labels)
- [Git Workflow](#git-workflow)
- [Local Tooling](#local-tooling)
- [Themes](#themes)
- [CI and Release](#ci-and-release)
- [Repository Layout](#repository-layout)
- [Licence and Copyright](#licence-and-copyright)

## Project Status

Afterglow is the Liminal HQ colour theme family for the OpenCode terminal UI. It ships three themes (`afterglow`, `afterglow-dark` and `afterglow-light`) for OpenCode, in the V2 theme format, the same three as a VS Code extension, as Midnight Commander skins, as Claude Code custom themes, as Forgejo themes, as Cinnamon desktop and GTK 3 themes (five palettes, each dark and light, such as `Afterglow-Dusk` and `Afterglow-Dusk-Light`, with an `Afterglow` icon theme, a `libadwaita` stylesheet, text editor schemes and the ReactOS pointers as Linux pointer themes), as a LibreOffice extension with the same palettes, as a Linux sound theme, as TextMate `.tmTheme` files for the Codex CLI, bat and delta, and as Firefox and Chrome and Edge browser themes, all generated from one palette. The repository is in **early development**.

## Localization and Spelling

**REQUIREMENT:** All code variables, comments, commit messages, pull request descriptions and documentation MUST use **Canadian English** spelling.

Examples: `colour` instead of `color`, `centre` instead of `center`, `behaviour` instead of `behavior`, `licence` (noun) instead of `license`.

Keep American spellings where an external format or API requires them, such as the `color-scheme` property or published topic names. OpenCode's own theme keys and identifiers are fixed by OpenCode.

## Markdown Formatting

**REQUIREMENT:** Do not hard-wrap markdown prose. Write each paragraph or bullet as a single unwrapped line in the source and let the renderer reflow it. This applies to PR descriptions, docs under `docs/`, README files and this file. Commit message bodies are the one exception: hard-wrap those at 100 columns.

## Authoring Voice

**Requirement:** Ship the result, not how the conversation arrived at it. Write every outward-facing line (code comments, workflow comments, docs, PR descriptions) as the author of the artifact, for the reader who will encounter it later, not as a record of the debugging or review process that produced it.

- Do not reference "this PR", "the review", a reviewer's name or a commit SHA inside comments or PR prose. State the fact or the reasoning directly.
- Commit messages are the exception: they are a legitimate place to record why a change happened. The `## Test plan` section of a PR description is a similar exception.

## Commit Messages

**Requirement:** Use Conventional Commits format (for example `feat: ...`, `fix: ...`, `docs: ...`, `test: ...`, `ci: ...`, `build: ...`, `chore: ...`).

- Use `feat:` or `fix:` for palette and theme changes, and `docs:` for documentation.
- Use `ci:` or `build:` when the primary change is workflow or tooling behaviour.
- Keep each commit focused on the specific unit of work completed in that commit.

Body requirements:

- Explain what changed and why. Keep subject and body lines under 100 characters.
- Use markdown where helpful: `code`, **bold** and flat bullets. Do not use markdown headings inside commit bodies.

Shell safety:

- Do not pass markdown-heavy commit bodies through `git commit -m "..."` when they contain backticks, `$()` or other shell-sensitive characters.
- Prefer writing the message to a file and committing with `git commit -F <file>`.
- Verify the stored commit message with `git log -1 --pretty=fuller` and amend immediately if shell interpolation altered it.

## Pull Request Titles

- Start with a capital letter.
- Do not use Conventional Commit prefixes in PR titles.
- Describe the outcome or behaviour change, not the implementation process.

## Pull Request Content

Use this default structure:

- `## Summary`
- optional `### Theme changes`
- optional `### Maintainer-facing changes`
- optional `### Workflow and infrastructure`
- optional `### Documentation`
- optional `### Known limitations`
- `## Test plan`

Under `## Summary`, use flat bullets with **bold** lead-ins. Under `## Test plan`, use checklist bullets (`- [x]` / `- [ ]`) with concrete commands. A colour change cannot be fully verified by the validator, so say plainly when a change has not been checked by eye in a real terminal, and include a screenshot when you have.

## Pull Request Labels

**Requirement:** Add labels to every PR when it is created or updated.

- Add at least one primary category label: `enhancement`, `bug`, `documentation`, `testing`, `ci`, `build` or `chore`.
- Add shared operational labels where they help: `infrastructure`, `internal`, `release`, `blocked` or `skip-changelog`.
- Add scope labels where helpful: `afterglow`, `dark` or `light` for a specific theme, `vscode` for the VS Code extension, `midnight-commander` for the mc skins, `claude-code` for the Claude Code themes, `forgejo` for the Forgejo themes, `cinnamon` for the Cinnamon, GTK and icon themes, `codex` for the TextMate themes used by Codex, bat and delta, `firefox` for the Firefox themes, `chromium` for the Chrome and Edge themes, `reactos` for the ReactOS desktop assets, `palette`, `accessibility`, `transparency`, `opencode`, `tooling`, `developer-experience` or `security`.
- Prefer the broader Liminal HQ label style over Conventional Commit terms. Use `enhancement` and `bug`, not `feat` or `fix`.
- Use `skip-changelog` only when a change should be excluded from generated release notes (the categories are defined in `.github/release.yml`).

## Git Workflow

**Requirement:** Do not push changes (especially force pushes), push tags or dispatch workflows unless explicitly requested.

- **Default branch:** `main`. Work on a topic branch and open a PR; do not commit directly to `main` once the repository is established.
- **Branch naming:** `<type>/<short-description>`, where `<type>` matches the Conventional Commit type (for example `feat/softer-warning-gold`). Use `fix/issue-<number>-<short-description>` when a branch addresses a filed issue, and `chore/release-v<version>` for release prep.
- **GitHub tooling:** Prefer the `gh` CLI for repository, pull request, label, review and GitHub Actions work.

## Local Tooling

- **JS runtime and package manager:** **Bun** (not pnpm or npm), with the Node version pinned in `.node-version`. Installs use `--frozen-lockfile` in CI.
- **Formatting:** Prettier (`.prettierrc`: tabs, single quotes, 100 columns). `.editorconfig` is authoritative (tabs, LF, UTF-8). The generated `themes/`, `mc/skins/`, `claude/themes/`, `forgejo/themes/`, `cinnamon/themes/`, `cinnamon/icons/`, `cinnamon/editor/`, `libreoffice/extension/`, `tmtheme/`, `firefox/themes/` and `chromium/themes/` directories are excluded from Prettier.
- **Validation gate:** `bun run validate` is the single local gate that mirrors CI and must pass before opening or updating a PR. It runs the format check, the licence-header check, Markdown lint, the theme build and the theme validator.
- **Release assets:** `bun run bundle` builds `dist/release` with the OpenCode theme files, a zip bundle, the VS Code `.vsix`, the Midnight Commander skins zip (`afterglow-mc-skins-vX.Y.Z.zip`), the Claude Code themes zip (`afterglow-claude-code-themes-vX.Y.Z.zip`), the Forgejo themes zip (`afterglow-forgejo-vX.Y.Z.zip`), the Cinnamon themes zip (`afterglow-cinnamon-vX.Y.Z.zip`), the icon theme zip (`afterglow-icons-vX.Y.Z.zip`), the Linux pointers zip (`afterglow-linux-pointers-vX.Y.Z.zip`), the Linux sounds zip (`afterglow-linux-sounds-vX.Y.Z.zip`), the day and night applet zip (`afterglow-day-night-applet-vX.Y.Z.zip`), the LibreOffice extension (`afterglow-libreoffice-vX.Y.Z.oxt`), the TextMate themes zip (`afterglow-tmthemes-vX.Y.Z.zip`), a Firefox `.xpi` per theme (`<id>-firefox-vX.Y.Z.xpi`), the Chrome and Edge themes zip (`afterglow-chromium-themes-vX.Y.Z.zip`) and `SHA256SUMS`. `zip` must be installed.

## Themes

- **Edit the generator, not the JSON.** `themes/*.json` (OpenCode) and `vscode/themes/*.json` (VS Code) are generated by `scripts/build.mjs` and `scripts/build-vscode.mjs` from `scripts/palette.mjs`. Run `bun run build` and commit the regenerated files with the change. CI fails if the committed files drift from what the palette generates.
- **Stay within the V2 format.** `scripts/validate-themes.mjs` mirrors the schema bundled in OpenCode. Run `bun run validate:themes` after every palette or token change. Text, syntax and Markdown colours must keep 4.5:1 contrast.
- **Keep step meanings consistent.** The brand colour sits on step `200`, and each token uses the same step in all three themes (see `docs/theme-format.md`). Override a token in a single theme only when a trade-off needs it, and explain the trade-off in a comment.
- **Verify in a terminal.** The validator checks structure and contrast, not appearance. Check palette changes by eye in OpenCode, ideally over a transparent terminal for `afterglow`.
- **Target the V2 theme format only.** Do not add V1-format themes (`defs` and `theme` keys).
- **VS Code themes keep Dark+ and Light+ scope coverage.** `vscode/upstream/` holds unmodified copies of the upstream themes (with their MIT notice) and the generator recolours them by role. Do not edit those files. If a new literal has no role, map it in `scripts/build-vscode.mjs` rather than letting it through. `scripts/validate-vscode.mjs` checks every colour key against `scripts/vscode-colour-keys.json`, so refresh that list when VS Code adds keys. See `docs/vscode-theme.md`.
- **Midnight Commander skins are generated too.** `mc/skins/*.ini` come from `scripts/build-mc.mjs`, each variant as a truecolour skin and a `-256` fallback. `scripts/validate-mc.mjs` checks every section and key against `scripts/mc-skin-keys.json` (extracted from the skins shipped with mc), the colour syntax and contrast. Only `afterglow` may use the terminal `default` background. Refresh the key list when mc adds keys, and check changes in a real mc inside `tmux` with a scratch `XDG_DATA_HOME`, never your own mc config. See `docs/mc-skin.md`.
- **Claude Code themes are generated too.** `claude/themes/*.json` come from `scripts/build-claude.mjs` and set every token in `scripts/claude-theme-tokens.json`, which was extracted from the Claude Code binary. `scripts/validate-claude.mjs` checks the file schema (`name`, `base`, `overrides`), that no token is missing or unknown, the colour syntax and the contrast against the variant's neutral 900 surface (3:1 only for deliberately dim elements). Claude Code has no page background to make transparent, and the format is not versioned, so refresh the token list when it changes and check the themes load with a scratch `CLAUDE_CONFIG_DIR`, never your own `~/.claude`. See `docs/claude-code-theme.md`.
- **Forgejo themes are generated too.** `forgejo/themes/*.css` come from `scripts/build-forgejo.mjs`: each file imports one of Forgejo's own themes (`theme-forgejo-dark.css` or `theme-forgejo-light.css`) and overrides the grey ramp (`--steel-*` for dark, `--zinc-*` for light), the page colours the light base paints white, and the `--color-primary` ramp. `afterglow` is the signature dark theme as everywhere else, so it never follows the system; `afterglow-auto` is the one that does. `scripts/validate-forgejo.mjs` checks every variable name against `scripts/forgejo-theme-variables.json` (read from the Forgejo binary, refresh it when Forgejo changes), that the imports are right, that values are hex so contrast can be measured, and about 60 contrast pairs per theme, resolved through the base theme. The instance avatar `forgejo/avatar/forgejo-instance.svg` is authored art, not generated. Check theme changes by eye on a real Forgejo (inject the stylesheet into the sign-in page, importing the instance's own base theme by absolute path). See `docs/forgejo-theme.md`.
- **Cinnamon themes are generated too.** `cinnamon/themes/<name>/` comes from `scripts/build-cinnamon.mjs`: the shell stylesheet and its SVG art (`scripts/cinnamon-shell.mjs`) and the GTK 3 stylesheet (`scripts/cinnamon-gtk3.mjs`), which also draws the window borders. `scripts/cinnamon-thumbnails.mjs` draws the previews that System Settings shows, writing the PNG itself so the bytes never vary. In the GTK stylesheet, style check boxes and radio buttons by node name and never by the `.check` or `.radio` class, which GTK also gives to whole buttons. Every colour is in `scripts/cinnamon-roles.mjs`, and the title bar ramps must match `desktop/style/agdraw.py`. `scripts/cinnamon-adwaita.mjs` writes `libadwaita-1.9/gtk.css`, which Linux Mint's patched `libadwaita` loads from the theme by version, so add a folder to `ADWAITA_FOLDERS` when Mint moves to a new one. `scripts/cinnamon-editor.mjs` writes the text editor schemes in `cinnamon/editor/` from the VS Code themes, so change a syntax colour there. Every stylesheet imports the stock one at run time; never copy rules from Cinnamon, Mint, GTK or `libadwaita` themes, which are under the GPL or LGPL. `scripts/validate-cinnamon.mjs` checks class names against `scripts/cinnamon-theme-names.json`, so refresh that list when Cinnamon changes. Check changes by eye in a nested `Xephyr` session with scratch directories, never your own desktop. The icon theme in `cinnamon/icons/Afterglow/` is copied from the masters in `desktop/icons/svg/` by the map in `scripts/cinnamon-icons.mjs`, so change a drawing in its master and a name in the map. The folder colours (`Afterglow-Red` and so on) are recoloured from the same folders by the tone table in that file. The Linux pointers are drawn by `cinnamon/pointers/gen_xcursor.py` from the shapes in `desktop/pointers/gen-cursors.py` (change a shape there) when they are installed or bundled, and are never committed. The sound theme in `cinnamon/sounds/Afterglow/` is written by `cinnamon/sounds/gen_sounds.py` from the instruments in `desktop/sounds/render.py`, as Ogg Vorbis, and is committed; run the script again after a change to either (it needs `ffmpeg`). The day and night applet in `cinnamon/applets/` is authored, not generated: `sun.js` holds the times and has no Cinnamon imports, so `scripts/day-night.test.mjs` can run it. Cinnamon's settings window fails to open on a schema option that its widget does not take, so open it after changing `settings-schema.json`. See `docs/cinnamon-theme.md`.
- **The LibreOffice themes are generated too.** `libreoffice/extension/` comes from `scripts/build-libreoffice.mjs`, one theme for each palette in `scripts/cinnamon-roles.mjs`, with code colours from the VS Code themes. `scripts/validate-libreoffice.mjs` checks each against `scripts/libreoffice-theme-keys.json`, so refresh that list when LibreOffice adds colours. The icons are Colibre (CC0) recoloured by `scripts/libreoffice-icons.mjs` when the extension is packed: change a colour in its `ICON_COLOURS` table, and never edit the zips in `libreoffice/upstream/`. Check changes with a scratch profile, never your own. See `docs/libreoffice-theme.md`.
- **The TextMate themes derive from the VS Code themes.** `tmtheme/*.tmTheme` come from `scripts/build-tmtheme.mjs`, which converts the recoloured VS Code `tokenColors`, so change a syntax colour in `scripts/build-vscode.mjs` and never in the plist. Keep them standard TextMate (no Codex-only keys), and check changes with a scratch `CODEX_HOME` or bat config directory. `scripts/validate-tmtheme.mjs` parses the plist and checks the scopes and contrast. See `docs/tmtheme.md`.
- **The browser themes share one role map.** `scripts/browser-roles.mjs` maps the ramps onto roles, and `scripts/build-firefox.mjs` (WebExtension manifests in `firefox/themes/<id>/`) and `scripts/build-chromium.mjs` (Manifest V3 themes in `chromium/themes/<id>/`, read by Chrome and Edge) both use it, so change a colour there and never in a manifest. `scripts/validate-firefox.mjs` and `scripts/validate-chromium.mjs` check every key against `scripts/firefox-theme-keys.json` and `scripts/chromium-theme-keys.json` and the contrast, so refresh those lists when a browser adds keys. The Firefox ids (`<id>@liminalhq.ca`) must never change. The dark Firefox themes also carry two generated SVG glows (`glow-right.svg` and `glow-left.svg`), and their `toolbar` and `tab_selected` are translucent so the glow shows through, so keep the validator's contrast measured through that fill. Chromium takes PNG theme images only, so it stays flat. Check changes with a scratch Firefox profile and a scratch Chrome `--user-data-dir`, never your own. See `docs/browser-themes.md`.
- **The desktop wallpapers are generated too.** `assets/wallpapers/*.svg` come from `scripts/build-wallpapers.mjs`, one scene filled from the `WALLPAPER_PALETTES` table, so add or change a palette there and never in an SVG. `scripts/validate-wallpapers.mjs` checks the drift, the colours, the structure and the icon label and taskbar contrast. The renders from `scripts/render-wallpapers.mjs` (needs `rsvg-convert` and `magick`) go to `dist/wallpapers/` and are never committed. Check changes by eye in the contact sheet. See `docs/desktop-wallpapers.md`.
- **Keep the version in sync.** `package.json` and `vscode/package.json` must share a version, and the generated browser manifests and LibreOffice extension carry it too, so run `bun run build` and commit the regenerated files when you bump it. The validators fail otherwise.

## CI and Release

CI and release follow the Liminal HQ house pipeline.

- **Workflows** live in `.github/workflows/`: `ci.yml` (format, licence headers, theme checks, the desktop style check and the release bundle on every PR and push to `main`), `ci-lint.yml` (actionlint and markdownlint on PRs), `security-audit.yml` (zizmor, non-blocking) and `release.yml` (tag-driven releases).
- **Generated-file drift is a CI failure.** CI rebuilds the themes and diffs them against the committed copy.
- **Desktop tools.** The `Desktop style` job, the release bundle job and the release workflow install llvm-rc, lld-link, clang, numpy and Pillow 13.0.0 with the `.github/actions/desktop-tools` composite action. The bundler requires them; `AFTERGLOW_SKIP_REACTOS=1` skips the ReactOS zip for a local run. See `docs/desktop-release-assets.md`.
- **Licence headers** are enforced by `scripts/check-headers.sh`.
- **Releases** are tagged `vX.Y.Z` on `main`, and the tag must match the `version` in `package.json`. To release: bump `version` on a `chore/release-v<version>` branch, merge to `main`, then push the matching tag (or run the Release workflow with `workflow_dispatch`, optionally as a draft). The workflow validates, bundles and attaches the OpenCode themes, a zip, the VS Code `.vsix`, the Midnight Commander skins zip, the Claude Code themes zip, the Cinnamon themes zip, the icons zip, the Linux pointers zip, the Linux sounds zip, the day and night applet zip, the LibreOffice extension, the TextMate themes zip, the Firefox `.xpi` files, the Chrome and Edge themes zip, the wallpapers zip, the ReactOS desktop zip and `SHA256SUMS` to a GitHub release with generated notes. Publishing to the VS Code Marketplace or Open VSX is a separate manual step.
- **Release notes** are hand-written in `docs/releases/<version>.md` (the tag `vX.Y.Z` reads `X.Y.Z.md`): a bold lead sentence, then `## Downloads` (a table of every asset, plus the ReactOS desktop notice), `## What is new`, `## Fixes` and `## Known limits`. `bun run release:prepare <X.Y.Z>` sets the version in `package.json` and `vscode/package.json` and starts the file without overwriting one, `bun run check:release-notes` (part of `bun run validate`) checks the shape, and the release workflow puts the file ahead of GitHub's generated list. A missing file is a warning, not a failure. See `docs/releasing.md`.
- **Dependabot** version-update pull requests are off (`open-pull-requests-limit: 0` in `.github/dependabot.yml`, which keeps both ecosystems, the `build` and `ci` labels and the cooldown). Dependency and workflow-action updates are rolled up by hand into one pull request. To turn Dependabot's pull requests back on, raise the limit on each ecosystem. Security updates are a separate repository setting and are not controlled by this file.
- Never push tags, trigger releases or dispatch workflows unless explicitly asked.

## Repository Layout

- `scripts/`: the palette (`palette.mjs`), colour helpers (`colour.mjs`), the theme generator (`build.mjs`), the shared hue ramps (`hues.mjs`), the VS Code generator and validator (`build-vscode.mjs`, `validate-vscode.mjs`), the Midnight Commander generator, validator, key list and installer (`build-mc.mjs`, `validate-mc.mjs`, `mc-skin-keys.json`, `install-mc.mjs`), the Claude Code generator, validator, token list and installer (`build-claude.mjs`, `validate-claude.mjs`, `claude-theme-tokens.json`, `install-claude.mjs`), the Forgejo generator, validator, variable list and installer (`build-forgejo.mjs`, `validate-forgejo.mjs`, `forgejo-theme-variables.json`, `install-forgejo.mjs`), the Cinnamon role map, stylesheet writers, generator, validator, class list and installer (`cinnamon-roles.mjs`, `cinnamon-icons.mjs`, `cinnamon-shell.mjs`, `cinnamon-gtk3.mjs`, `cinnamon-adwaita.mjs`, `cinnamon-editor.mjs`, `cinnamon-thumbnails.mjs`, `build-cinnamon.mjs`, `validate-cinnamon.mjs`, `cinnamon-theme-names.json`, `install-cinnamon.mjs`), the LibreOffice generator, validator, colour list and installer (`build-libreoffice.mjs`, `validate-libreoffice.mjs`, `libreoffice-theme-keys.json`, `install-libreoffice.mjs`, `libreoffice-icons.mjs`), the TextMate generator, validator and installer (`build-tmtheme.mjs`, `validate-tmtheme.mjs`, `install-tmtheme.mjs`), the browser role map, generators, validators and key lists (`browser-roles.mjs`, `build-firefox.mjs`, `build-chromium.mjs`, `validate-firefox.mjs`, `validate-chromium.mjs`, `firefox-theme-keys.json`, `chromium-theme-keys.json`), the OpenCode validator (`validate-themes.mjs`), a JSONC parser (`jsonc.mjs`), the desktop wallpaper generator, validator and renderer (`build-wallpapers.mjs`, `validate-wallpapers.mjs`, `render-wallpapers.mjs`), the release bundler (`bundle.mjs`), the local installer (`install.mjs`) the release notes check and release preparation (`release-notes.mjs`, `release-prepare.mjs`) and the licence-header check (`check-headers.sh`)
- `themes/`: the generated OpenCode theme files, committed so releases and manual installs work without a build
- `vscode/`: the VS Code extension: its manifest, README, `images/`, the generated `themes/`, and `upstream/` (the unmodified Dark+ and Light+ files with their `NOTICE.md`)
- `mc/`: the generated Midnight Commander skins in `skins/`, committed so releases and manual installs work without a build
- `claude/`: the generated Claude Code themes in `themes/`, committed so releases and manual installs work without a build
- `forgejo/`: the generated Forgejo themes in `themes/`, committed so releases and manual installs work without a build, and the authored instance avatar in `avatar/`
- `cinnamon/`: the generated Cinnamon and GTK 3 themes in `themes/<name>/` and the icon theme and its folder colours in `icons/<name>/`, and the text editor schemes in `editor/`, committed so releases and manual installs work without a build, the Linux pointer generator in `pointers/`, the sound theme and its generator in `sounds/`, and the day and night applet in `applets/`
- `libreoffice/`: the generated LibreOffice extension in `extension/`, committed so its changes can be reviewed, and `upstream/` (the unmodified Colibre icon zips with their `NOTICE.md`)
- `tmtheme/`: the generated TextMate themes, committed so releases and manual installs work without a build
- `firefox/` and `chromium/`: the generated browser theme manifests in `themes/<id>/`, committed so releases and manual loads work without a build
- `assets/`: authored visual assets (`hero.svg`, and `day-night-disc.svg`, an unused alternative icon for the day and night applet) and the generated desktop wallpapers in `wallpapers/`, committed so they can be used without a build
- `desktop/cd-media/`: the Afterglow for ReactOS CD media: the generator (`gen_media.py`, edit it and never a master), the SVG masters in two styles with the same names, `stepped/` (flat bands) and `smooth/` (gradients), each holding three disc compositions, the label, the front insert (single sheet, and the folded booklet's outside and inside), the tray card and the mock-up, and `render.py` (needs rsvg-convert and qpdf), which writes the print PDFs (with a complete PDF per style and one with every page of both styles) and previews of both styles to `dist/cd-media/stepped/` and `dist/cd-media/smooth/`, never committed. `scripts/render-cd-media.test.mjs` checks the geometry, colours, wording, type sizes and that the styles differ only in the sky. See `docs/cd-media.md`
- `docs/`: `cd-media.md` (the CD media: specifications, printing, regenerating and the branding wording), `theme-format.md` (the OpenCode V2 format, token conventions and design decisions), `vscode-theme.md` (how the VS Code themes are built, validated and packaged) `mc-skin.md` (how the Midnight Commander skins are built, validated and tested), `claude-code-theme.md` (the Claude Code theme format, token roles and what was verified), `forgejo-theme.md` (the Forgejo themes, installation, the instance avatar and what was verified), `cinnamon-theme.md` (the Cinnamon and GTK 3 themes, Cinnamon's CSS limits, nested testing and what was verified), `libreoffice-theme.md` (the LibreOffice themes, how they are built and what was verified), `tmtheme.md` (the TextMate themes for Codex, bat and delta), `browser-themes.md` (the Firefox, Chrome and Edge themes) `desktop-wallpapers.md` (the desktop wallpapers, their renders and how to set them) and `desktop-release-assets.md` (the wallpapers and ReactOS desktop zips, how they are built and what pins their hashes) and `releasing.md` (the release steps and the release notes shape)
- `docs/releases/`: the hand-written release notes, one `<version>.md` per release
- `.github/`: workflows, the `desktop-tools` composite action, `dependabot.yml`, `release.yml` (changelog categories) and `zizmor.yml`

## Licence and Copyright

**REQUIREMENT:** Source files (`.mjs` and `.sh`) MUST include a licence and copyright header as the first content in the file (after a shebang, for scripts).

```js
// Brief one-line summary of what this file does
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT
```

Shell scripts use the same format with `#` comments. Do not add headers to generated theme JSON, lockfiles, config files or Markdown. The repository is dual-licensed under Apache-2.0 or MIT (`LICENSE-APACHE` and `LICENSE-MIT`).
