// Recolour LibreOffice's Colibre icons into the Afterglow icon themes, and pack the extension
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { execFileSync } from 'node:child_process';
import {
	cpSync,
	mkdirSync,
	mkdtempSync,
	readdirSync,
	readFileSync,
	rmSync,
	writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const upstream = join(root, 'libreoffice', 'upstream');

// Colibre draws nearly everything in these colours: an outline, paper, a grey, and a deep, middle and
// pale tone of each hue. Afterglow keeps the roles. Blue, the main hue, becomes violet, orange becomes
// gold, red becomes rose, and Colibre's own purple becomes plum so it stays apart from the violet.
export const ICON_COLOURS = {
	'#0063b1': '#4a3a9e',
	'#1e8bcd': '#8163dc',
	'#83beec': '#c3b2fb',
	'#ed8733': '#e07a1a',
	'#fb983b': '#ffaa40',
	'#f8db8f': '#ffd59a',
	'#d42314': '#be123c',
	'#ed3d3b': '#f0476a',
	'#ff9198': '#fda4b4',
	'#309048': '#15803d',
	'#18ab50': '#22a55a',
	'#a1ddaa': '#9be3b6',
	'#922e9b': '#9c2f6e',
	'#a846b2': '#b8478a',
	'#d492d8': '#eda6cb',
	'#797774': '#77738a',
	'#c8c6c4': '#c6c2d2',
	'#3a3a38': '#2f2b45',
	'#fafafa': '#fbfaf6',
};

// theme: Colibre's file. LibreOffice reads `images_<name>.zip`, and an `_svg` ending
// says that it holds drawings. Icons for a dark program have their outline in the light colour.
export const ICON_THEMES = {
	afterglow_svg: 'images_colibre_svg.zip',
	afterglow_dark_svg: 'images_colibre_dark_svg.zip',
};

// Every colour that has an Afterglow one, and no other: pictures of a colour choice keep theirs
export const recolour = (svg) =>
	svg.replace(/#[\da-f]{6}\b/gi, (hex) => ICON_COLOURS[hex.toLowerCase()] ?? hex);

const walk = (folder) =>
	readdirSync(folder, { recursive: true, withFileTypes: true })
		.filter((entry) => entry.isFile())
		.map((entry) => join(entry.parentPath, entry.name));

// Write one icon theme's folder
const writeIcons = (name, folder) => {
	mkdirSync(folder, { recursive: true });
	execFileSync('unzip', ['-q', join(upstream, ICON_THEMES[name]), '-d', folder]);
	for (const path of walk(folder).filter((file) => file.endsWith('.svg'))) {
		writeFileSync(path, recolour(readFileSync(path, 'utf8')));
	}
};

// Pack the whole extension: the themes, and both icon themes under iconsets/
export const packExtension = (oxt) => {
	const scratch = mkdtempSync(join(tmpdir(), 'afterglow-libreoffice-'));
	try {
		const stage = join(scratch, 'extension');
		cpSync(join(root, 'libreoffice', 'extension'), stage, { recursive: true });
		mkdirSync(join(stage, 'iconsets'));
		for (const name of Object.keys(ICON_THEMES)) {
			const folder = join(scratch, name);
			writeIcons(name, folder);
			execFileSync('zip', ['-q', '-r', join(stage, 'iconsets', `images_${name}.zip`), '.'], {
				cwd: folder,
			});
		}
		for (const licence of ['LICENSE-APACHE', 'LICENSE-MIT'])
			cpSync(join(root, licence), join(stage, licence));
		cpSync(join(upstream, 'NOTICE.md'), join(stage, 'iconsets', 'NOTICE.md'));
		rmSync(oxt, { force: true });
		execFileSync('zip', ['-q', '-r', oxt, '.'], { cwd: stage });
	} finally {
		rmSync(scratch, { recursive: true, force: true });
	}
};
