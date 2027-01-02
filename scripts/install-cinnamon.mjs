// Copy the Afterglow Cinnamon themes, icons, pointers, sounds, editor schemes and applet into the user's folders, without switching to them
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { execFileSync, spawnSync } from 'node:child_process';
import {
	cpSync,
	existsSync,
	mkdirSync,
	mkdtempSync,
	readFileSync,
	readdirSync,
	rmSync,
} from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { editorFiles, iconThemes } from './build-cinnamon.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

// `--data <dir>` installs somewhere else, such as /usr/share for every user
const at = process.argv.indexOf('--data');
const shared = at === -1 ? null : process.argv[at + 1];
if (at !== -1 && !shared) {
	console.error('Pass a folder after --data.');
	process.exit(1);
}
const data = shared ?? (process.env.XDG_DATA_HOME || join(homedir(), '.local', 'share'));
// In a home folder, System Settings looks for the preview of the current theme in ~/.themes only, and
// the library that loads pointers looks in ~/.icons only
const themesFolder = shared ? join(data, 'themes') : join(homedir(), '.themes');
const pointersFolder = shared ? join(data, 'icons') : join(homedir(), '.icons');

const scratch = mkdtempSync(join(tmpdir(), 'afterglow-pointers-'));
process.on('exit', () => rmSync(scratch, { recursive: true, force: true }));
const pointerThemes = ['Afterglow-Dark-Gold', 'Afterglow-Light-Gold', 'Afterglow-White'];
const applets = readdirSync(join(root, 'cinnamon', 'applets'));
const canDraw = spawnSync('python3', ['-c', 'import PIL, numpy'], { stdio: 'ignore' }).status === 0;

// [source, target, a file in it, text that shows the folder was written by Afterglow]
const names = Object.keys(cinnamonVariants);
const stylesheet = ['cinnamon/cinnamon.css', 'afterglow-themes'];
const folders = [
	...names.map((name) => [
		join(root, 'cinnamon', 'themes', name),
		join(themesFolder, name),
		...stylesheet,
	]),
	...iconThemes.map((name) => [
		join(root, 'cinnamon', 'icons', name),
		join(data, 'icons', name),
		'index.theme',
		'Liminal HQ',
	]),
	[
		join(root, 'cinnamon', 'sounds', 'Afterglow'),
		join(data, 'sounds', 'Afterglow'),
		'index.theme',
		'afterglow-themes',
	],
	...applets.map((name) => [
		join(root, 'cinnamon', 'applets', name),
		join(data, 'cinnamon', 'applets', name),
		'metadata.json',
		'afterglow-themes',
	]),
	[
		join(root, 'assets', 'wallpapers'),
		join(data, 'backgrounds', 'afterglow'),
		'afterglow-dusk-dark-smooth.svg',
		'scripts/build-wallpapers.mjs',
	],
	...(canDraw ? pointerThemes : []).map((name) => [
		join(scratch, name),
		join(pointersFolder, name),
		'index.theme',
		'afterglow-themes',
	]),
];

// GtkSourceView keeps a folder per version: Linux Mint's text editor uses 4, and GTK 4 editors use 5
const schemes = ['gtksourceview-4', 'gtksourceview-5'].flatMap((version) =>
	Object.keys(editorFiles()).map((file) => [file, join(data, version, 'styles', file)]),
);

// Look at every target before changing any, and never replace a folder that is not ours
const refuse = (target) => {
	console.error(`${target} exists and was not written by Afterglow, so nothing was installed.`);
	process.exit(1);
};
const isOurs = (folder, file, marker) =>
	existsSync(join(folder, file)) && readFileSync(join(folder, file), 'utf8').includes(marker);
for (const [, target, file, marker] of folders) {
	if (existsSync(target) && !isOurs(target, file, marker)) refuse(target);
}
for (const [, target] of schemes) {
	if (existsSync(target) && !readFileSync(target, 'utf8').includes('afterglow-themes'))
		refuse(target);
}

if (canDraw) {
	execFileSync('python3', [join(root, 'cinnamon', 'pointers', 'gen_xcursor.py'), scratch]);
} else {
	console.warn(
		'The pointers need python3 with numpy and Pillow to draw them, so they are left out.',
	);
}
for (const [source, target] of folders) {
	// Replace an older copy whole, so no stale file stays. The pointers hold links, which stay relative.
	rmSync(target, { recursive: true, force: true });
	mkdirSync(dirname(target), { recursive: true });
	cpSync(source, target, { recursive: true, verbatimSymlinks: true });
	console.log(`installed ${target}`);
}
for (const [file, target] of schemes) {
	mkdirSync(dirname(target), { recursive: true });
	cpSync(join(root, 'cinnamon', 'editor', file), target);
	console.log(`installed ${target}`);
}
// A second copy in the other themes folder would show every theme twice
for (const name of shared ? [] : names) {
	const older = join(data, 'themes', name);
	if (!isOurs(older, ...stylesheet)) continue;
	rmSync(older, { recursive: true });
	console.log(`removed ${older}, now in ${themesFolder}`);
}

console.log(
	'Choose an Afterglow theme, such as Afterglow-Dusk, an Afterglow icon theme and a mouse pointer, such as Afterglow-Dark-Gold, in System Settings > Themes. The text editor has its own setting: Preferences > Theme. To change from light to dark with the sun, add Afterglow Day and Night in System Settings > Applets.',
);
console.log(
	`For the sounds, run ${join(data, 'sounds', 'Afterglow', 'use-sounds.sh')}, and with --undo to go back.`,
);
