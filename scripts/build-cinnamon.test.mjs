// Unit tests for the Cinnamon theme generator and validator, including bad-input cases
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { cinnamonFiles, cinnamonIconFiles, iconThemes } from './build-cinnamon.mjs';
import { FOLDER_TONES, folderColours, iconFiles, recolourFolder } from './cinnamon-icons.mjs';
import { cinnamonVariants, RAMPS, retint } from './cinnamon-roles.mjs';
import { contrast, toRgb } from './colour.mjs';
import { orderSelectors, specificity } from './cinnamon-shell.mjs';
import { validateCinnamon, validateIcons } from './validate-cinnamon.mjs';

const names = Object.keys(cinnamonVariants);
const SHELL = 'cinnamon/cinnamon.css';
const errorsFor = (name, file, edit) => {
	const files = cinnamonFiles(name);
	return validateCinnamon(name, { ...files, [file]: edit(files[file]) }).errors.join('\n');
};

test('there are five palettes, each dark and light, and all pass the validator', () => {
	const palettes = ['Dusk', 'Ember', 'Aurora', 'Graphite', 'Indigo'];
	assert.deepEqual(
		names,
		palettes.flatMap((palette) => [`Afterglow-${palette}`, `Afterglow-${palette}-Light`]),
	);
	for (const name of names) assert.deepEqual(validateCinnamon(name).errors, []);
});

test('the title bar ramps are the ones the ReactOS visual style draws', () => {
	const source = readFileSync(new URL('../desktop/style/agdraw.py', import.meta.url), 'utf8');
	const colours = source
		.toLowerCase()
		.match(/#?[\da-f]{6}\b/g)
		.join(' ')
		.replaceAll('#', '');
	for (const [id, ramp] of Object.entries(RAMPS)) {
		assert.ok(colours.includes(ramp.join(' ').replaceAll('#', '')), id);
	}
});

test('the focused title bar holds every step of the ramp and the unfocused one holds none of them', () => {
	for (const name of names) {
		const css = cinnamonFiles(name)['gtk-3.0/gtk.css'];
		const rule = (selector) => css.split('\n').find((line) => line.startsWith(selector));
		for (const step of cinnamonVariants[name].ramp) {
			assert.ok(!rule('headerbar:backdrop').includes(step), `${name} ${step} unfocused`);
			assert.ok(rule('headerbar, .titlebar').includes(step), `${name} ${step}`);
		}
		for (const step of cinnamonVariants[name].idleRamp ?? []) {
			assert.ok(rule('headerbar:backdrop').includes(step), `${name} ${step} faint`);
		}
	}
});

test('a light desktop gives an app that asks for a dark window the dark theme', () => {
	for (const name of names.filter((id) => id.endsWith('-Light'))) {
		assert.equal(
			cinnamonFiles(name)['gtk-3.0/gtk-dark.css'],
			cinnamonFiles(name.replace('-Light', ''))['gtk-3.0/gtk.css'],
			name,
		);
	}
});

test('a retinted colour keeps its lightness and takes the new hue', () => {
	assert.equal(retint('#808080', 200, 1.5), '#808080');
	const [r, g, b] = toRgb(retint('#1a1828', 14, 1));
	assert.ok(r > g && g > b);
	assert.equal(r + b, 0x28 + 0x18);
});

test('selector lists are written weakest first', () => {
	assert.ok(specificity('#Tooltip') > specificity('.a .b:hover'));
	assert.ok(specificity('.a .b') > specificity('.a StBin'));
	assert.equal(orderSelectors('.a .b, .b { color: red; }'), '.b, .a .b { color: red; }');
});

test('the validator rejects bad stylesheets', () => {
	const [name] = names;
	const cases = [
		[SHELL, (css) => css.replace('.calendar-today,', '.calendar-tody,'), /\.calendar-tody/],
		[SHELL, (css) => css.replace(/@import.*\n/, ''), /does not import Cinnamon/],
		[SHELL, (css) => css.replace('horizon.svg', 'sunrise.svg'), /sunrise\.svg is missing/],
		[SHELL, (css) => `${css}.menu, .label { color: undefined; }\n`, /never set/],
		[SHELL, (css) => `${css}.popup-menu .menu, .menu { color: #fff; }\n`, /out of order/],
		['gtk-3.0/gtk.css', (css) => css.replace('#1f2554', '#1f255'), /malformed colour #1f255/],
		['gtk-3.0/gtk.css', (css) => css.replace('}', ''), /unbalanced/],
		['gtk-3.0/gtk.css', (css) => css.replace(/@import.*\n/, ''), /does not import GTK/],
	];
	for (const [file, edit, expected] of cases) {
		assert.match(errorsFor(name, file, edit), expected);
	}
});

test('the icon theme is complete, and each icon is a master or a folder with a glyph', () => {
	const files = cinnamonIconFiles();
	assert.deepEqual(validateIcons('Afterglow', files).errors, []);
	const master = readFileSync(new URL('../desktop/icons/svg/folder.svg', import.meta.url), 'utf8');
	assert.equal(files['places/scalable/folder.svg'], master);
	const download = files['places/scalable/folder-download.svg'];
	assert.ok(download.startsWith(master.trim().slice(0, -'</svg>'.length).trim()));
	assert.notEqual(download, master);
});

test('the icon checks reject a missing master, an unlisted folder and outside content', () => {
	assert.throws(() => iconFiles(() => null), /does not exist/);
	const files = cinnamonIconFiles();
	const folder = files['places/scalable/folder.svg'];
	const errorsWith = (extra) =>
		validateIcons('Afterglow', { ...files, ...extra }).errors.join('\n');
	assert.match(
		errorsWith({ 'emotes/scalable/face.svg': folder }),
		/emotes\/scalable is not listed/,
	);
	assert.match(errorsWith({ 'places/16/folder.svg': folder }), /not a 16 px drawing/);
	const linked = folder.replace('</svg>', '<image href="https://example.com/a.png"/></svg>');
	assert.match(errorsWith({ 'places/scalable/folder.svg': linked }), /from outside/);
});

test('each folder colour recolours every gold, keeps its badges and reads clearly', () => {
	assert.equal(iconThemes.length, 1 + Object.keys(folderColours).length);
	for (const [name, colour] of Object.entries(folderColours)) {
		const files = cinnamonIconFiles(name);
		assert.deepEqual(validateIcons(name, files).errors, []);
		assert.match(files['index.theme'], /^Inherits=Afterglow,/m);
		for (const [file, svg] of Object.entries(files)) {
			for (const gold of Object.keys(FOLDER_TONES))
				assert.ok(!svg.includes(gold), `${name} ${file}`);
		}
		// The Public folder's violet badge is not part of the folder
		assert.ok(files['places/scalable/folder-publicshare.svg'].includes('#a78bfa'));
		const [front, glyph] = ['#ffc980', '#a56f2b'].map((tone) => recolourFolder(tone, colour));
		assert.ok(contrast(glyph, front) >= 3, `${name} glyph ${contrast(glyph, front).toFixed(2)}`);
	}
});
