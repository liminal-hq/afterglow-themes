// Unit tests for the Cinnamon theme generator and validator, including bad-input cases
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { inflateSync } from 'node:zlib';
import { cinnamonFiles, cinnamonIconFiles, editorFiles, iconThemes } from './build-cinnamon.mjs';
import { editorSchemes, editorStyles } from './cinnamon-editor.mjs';
import {
	FOLDERS,
	FOLDER_TONES,
	folderColours,
	iconFiles,
	iconMap,
	recolourFolder,
} from './cinnamon-icons.mjs';
import { cinnamonVariants, RAMPS, retint } from './cinnamon-roles.mjs';
import { contrast, toRgb } from './colour.mjs';
import { orderSelectors, specificity } from './cinnamon-shell.mjs';
import { png } from './cinnamon-thumbnails.mjs';
import { validateCinnamon, validateEditor, validateIcons } from './validate-cinnamon.mjs';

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

test('libadwaita apps get the palette, and its dark theme when they ask for a dark window', () => {
	const file = 'libadwaita-1.9/gtk.css';
	for (const name of names) {
		const css = cinnamonFiles(name)[file];
		const [own, dark] = css.split('@media (prefers-color-scheme: dark)');
		assert.ok(own.includes(`--accent-bg-color: ${cinnamonVariants[name].gold};`), name);
		assert.equal(dark !== undefined, name.endsWith('-Light'), name);
		if (dark) assert.ok(dark.includes(cinnamonVariants[name.replace('-Light', '')].ramp[0]), name);
	}
	assert.match(
		errorsFor(names[0], file, (css) => css.replace(/@import.*\n/, '')),
		/does not import libadwaita/,
	);
});

test('the editor schemes read clearly, and the checks reject a faint or malformed colour', () => {
	assert.deepEqual(Object.keys(editorFiles()), ['afterglow-dark.xml', 'afterglow-light.xml']);
	for (const id of Object.keys(editorSchemes)) {
		const styles = editorStyles(id);
		assert.deepEqual(validateEditor(id, styles).errors, []);
		const { background } = Object.fromEntries(styles).text;
		const errorsWith = (style) => validateEditor(id, [...styles, ['extra', style]]).errors.join();
		assert.match(errorsWith({ foreground: background }), /extra is 1\.00:1/);
		assert.match(errorsWith({ foreground: '#60a5fa4d' }), /malformed foreground/);
	}
});

test('a retinted colour keeps its lightness and takes the new hue', () => {
	assert.equal(retint('#808080', 200, 1.5), '#808080');
	const [r, g, b] = toRgb(retint('#1a1828', 14, 1));
	assert.ok(r > g && g > b);
	assert.equal(r + b, 0x28 + 0x18);
});

// Undo the picture's compression and its difference from the row above
const decode = (file) => {
	const [width, height] = [file.readUInt32BE(16), file.readUInt32BE(20)];
	const data = file.subarray(41, 41 + file.readUInt32BE(33));
	const rows = inflateSync(data);
	const stride = width * 3;
	const pixels = Buffer.alloc(stride * height);
	for (let y = 0; y < height; y++) {
		for (let x = 0; x < stride; x++) {
			const above = y ? pixels[(y - 1) * stride + x] : 0;
			pixels[y * stride + x] = rows[y * (stride + 1) + 1 + x] + above;
		}
	}
	return { width, height, pixels };
};

test('the PNG writer round-trips every length of repeat', () => {
	const parts = Array.from({ length: 300 }, (_, n) => Buffer.alloc(n, n * 7));
	const all = Buffer.concat(parts);
	const pixels = all.subarray(0, all.length - (all.length % 3));
	const width = pixels.length / 3;
	assert.deepEqual(decode(png(width, 1, pixels)), { width, height: 1, pixels });
});

test('every theme has its own pictures for System Settings, in its own colours', () => {
	const seen = new Set();
	for (const name of names) {
		const t = cinnamonVariants[name];
		const files = cinnamonFiles(name);
		for (const [part, colours] of [
			['cinnamon', [t.panelBase, t.gold, t.select]],
			['gtk-3.0', [t.raised, t.control, t.gold]],
		]) {
			const { width, height, pixels } = decode(files[`${part}/thumbnail.png`]);
			assert.equal(pixels.length, width * height * 3);
			const found = new Set();
			for (let i = 0; i < pixels.length; i += 3) found.add(pixels.toString('hex', i, i + 3));
			for (const colour of colours) assert.ok(found.has(colour.slice(1)), `${name} ${colour}`);
			seen.add(pixels.toString('base64'));
		}
	}
	assert.equal(seen.size, names.length * 2);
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
		['gtk-3.0/gtk.css', (css) => `${css}check, .radio { color: red; }\n`, /check or radio class/],
		['gtk-3.0/thumbnail.png', () => undefined, /thumbnail\.png is missing/],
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

test('every icon named after a folder or a file manager follows the folder colour', () => {
	for (const [context, masters] of Object.entries(iconMap)) {
		const follows = (FOLDERS[context] ?? '').split(' ');
		for (const [master, icons] of Object.entries(masters)) {
			// Home is a house under each of its names
			if (master === 'home' || !/folder|directory|file-?manager/.test(icons)) continue;
			assert.ok(follows.includes(master), `${context} ${master}`);
		}
	}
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
		// The taskbar and System Settings follow the folders, and the file manager keeps its dusk tile
		const manager = files['apps/scalable/system-file-manager.svg'];
		assert.ok(manager.includes('#1f2554') && manager.includes(recolourFolder('#ffc980', colour)));
		assert.ok(files['categories/scalable/cs-workspaces.svg']);
		// The Public folder's violet badge is not part of the folder
		assert.ok(files['places/scalable/folder-publicshare.svg'].includes('#a78bfa'));
		const [front, glyph] = ['#ffc980', '#a56f2b'].map((tone) => recolourFolder(tone, colour));
		assert.ok(contrast(glyph, front) >= 3, `${name} glyph ${contrast(glyph, front).toFixed(2)}`);
	}
});
