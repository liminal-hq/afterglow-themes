// Generate the Afterglow themes for the Cinnamon desktop: the shell stylesheet and its art, and the GTK 3 stylesheet
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ADWAITA_FOLDERS, adwaitaCss } from './cinnamon-adwaita.mjs';
import { editorScheme, editorSchemes } from './cinnamon-editor.mjs';
import { gtk3Css } from './cinnamon-gtk3.mjs';
import { folderColours, folderFiles, ICON_THEME, iconFiles } from './cinnamon-icons.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';
import { shellArt, shellCss } from './cinnamon-shell.mjs';
import { thumbnails } from './cinnamon-thumbnails.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

const indexTheme = (name, t) => `[Desktop Entry]
Type=X-GNOME-Metatheme
Name=${name}
Comment=${t.label}, a Liminal HQ theme for Cinnamon
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme=${name}
MetacityTheme=${name}
IconTheme=${ICON_THEME}
ButtonLayout=:minimize,maximize,close
`;

// Every file of one theme, keyed by its path inside the theme folder
export const cinnamonFiles = (name) => {
	const t = cinnamonVariants[name];
	const dark = t.mode === 'light' ? cinnamonVariants[name.replace('-Light', '')] : null;
	const art = Object.entries(shellArt(t)).map(([file, svg]) => [`cinnamon/${file}`, svg]);
	return {
		'index.theme': indexTheme(name, t),
		'cinnamon/cinnamon.css': shellCss(t),
		...Object.fromEntries(art),
		'gtk-3.0/gtk.css': gtk3Css(t),
		...thumbnails(t),
		// GTK loads this one for an app that asks for a dark window, so a light desktop gives it the
		// dark theme of the same palette
		...(dark && { 'gtk-3.0/gtk-dark.css': gtk3Css(dark) }),
		...Object.fromEntries(
			ADWAITA_FOLDERS.map((folder) => [`${folder}/gtk.css`, adwaitaCss(t, dark)]),
		),
	};
};

const readMaster = (name) => {
	const path = join(root, 'desktop', 'icons', 'svg', `${name}.svg`);
	return existsSync(path) ? readFileSync(path, 'utf8') : null;
};

// The icon theme and its folder colours, copied from the ReactOS desktop's icon masters
export const iconThemes = [ICON_THEME, ...Object.keys(folderColours)];
export const cinnamonIconFiles = (name = ICON_THEME) =>
	name === ICON_THEME ? iconFiles(readMaster) : folderFiles(name, readMaster);

// The text editor's colour schemes, which are chosen in the editor and not in System Settings
export const editorFiles = () =>
	Object.fromEntries(Object.keys(editorSchemes).map((id) => [`${id}.xml`, editorScheme(id)]));

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	const write = (folder, files) => {
		// Start clean so a renamed or removed file never lingers in the output
		rmSync(join(root, folder), { recursive: true, force: true });
		for (const [file, text] of Object.entries(files)) {
			mkdirSync(dirname(join(root, folder, file)), { recursive: true });
			writeFileSync(join(root, folder, file), text);
		}
		console.log(`wrote ${folder}`);
	};
	for (const kind of ['themes', 'icons']) {
		rmSync(join(root, 'cinnamon', kind), { recursive: true, force: true });
	}
	for (const name of Object.keys(cinnamonVariants)) {
		write(`cinnamon/themes/${name}`, cinnamonFiles(name));
	}
	for (const name of iconThemes) write(`cinnamon/icons/${name}`, cinnamonIconFiles(name));
	write('cinnamon/editor', editorFiles());
}
