// Copy the Afterglow Cinnamon themes and icons into the user's data folder, without switching to them
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { cpSync, existsSync, mkdirSync, readFileSync, rmSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { iconThemes } from './build-cinnamon.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

// `--data <dir>` installs somewhere else, such as /usr/share for every user
const at = process.argv.indexOf('--data');
const data =
	at === -1
		? process.env.XDG_DATA_HOME || join(homedir(), '.local', 'share')
		: process.argv[at + 1];
if (!data) {
	console.error('Pass a folder after --data.');
	process.exit(1);
}

// [kind, theme, a file in it, text that shows the folder was written by Afterglow]
const themes = [
	...Object.keys(cinnamonVariants).map((name) => [
		'themes',
		name,
		'cinnamon/cinnamon.css',
		'afterglow-themes',
	]),
	...iconThemes.map((name) => ['icons', name, 'index.theme', 'Liminal HQ']),
];

// Look at every target before changing any, and never replace a folder that is not ours
for (const [kind, name, file, marker] of themes) {
	const target = join(data, kind, name);
	const proof = join(target, file);
	if (existsSync(target) && !(existsSync(proof) && readFileSync(proof, 'utf8').includes(marker))) {
		console.error(`${target} exists and was not written by Afterglow, so nothing was installed.`);
		process.exit(1);
	}
}
for (const [kind, name] of themes) {
	const target = join(data, kind, name);
	// Replace an older copy whole, so no stale file stays
	rmSync(target, { recursive: true, force: true });
	mkdirSync(join(data, kind), { recursive: true });
	cpSync(join(root, 'cinnamon', kind, name), target, { recursive: true });
	console.log(`installed ${target}`);
}

console.log(
	'Choose an Afterglow theme, such as Afterglow-Dusk, and an Afterglow icon theme in System Settings > Themes.',
);
