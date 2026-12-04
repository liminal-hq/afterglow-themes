// Tests for the ten ReactOS .theme files: names, sections, colour names that exist in the style, wallpaper names and repeatable bytes
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const themes = join(root, 'desktop', 'themes');
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

const haveTools = spawnSync('python3', ['-c', 'import numpy'], { stdio: 'ignore' }).status === 0;
const needTools = haveTools ? {} : { skip: 'python3 with numpy is not installed' };

const palettes = ['Dusk', 'Ember', 'Aurora', 'Graphite', 'Indigo'];
const colours = palettes.flatMap((name) => [name, `${name} Light`]);
const stem = (colour) => colour.toLowerCase().replace(' ', '-');

const recorded = (file) =>
	Object.fromEntries(
		readFileSync(join(themes, file), 'utf8')
			.trim()
			.split('\n')
			.map((line) => {
				const [hash, name] = line.split(/\s+/);
				return [name, hash];
			}),
	);

// The colour names the schemes' registry files give the theme manager, which are the ones afterglow.msstyles carries
const schemeNames = readdirSync(join(root, 'desktop', 'schemes'))
	.filter((f) => f.endsWith('.reg'))
	.map(
		(f) => /"ColorName"="(.+)"/.exec(readFileSync(join(root, 'desktop', 'schemes', f), 'utf8'))[1],
	);

const parse = (text) => {
	const sections = {};
	let current;
	for (const line of text.split('\r\n')) {
		if (!line || line.startsWith(';')) continue;
		const header = /^\[(.+)\]$/.exec(line);
		if (header) current = sections[header[1]] = {};
		else {
			const [key, ...rest] = line.split('=');
			current[key] = rest.join('=');
		}
	}
	return sections;
};

function render() {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-themes-'));
	execFileSync('python3', [join(themes, 'render.py'), out], { stdio: 'ignore' });
	return out;
}

test('the generator and renderer match their recorded hashes', () => {
	const sums = recorded('SHA256SUMS.masters');
	assert.deepEqual(Object.keys(sums).sort(), ['gen_themes.py', 'render.py']);
	for (const [name, hash] of Object.entries(sums)) {
		assert.equal(sha256(readFileSync(join(themes, name))), hash, `${name} changed`);
	}
});

test('ten themes are written, with the recorded hashes and the same bytes twice', needTools, () => {
	const first = render();
	const second = render();
	try {
		const files = readdirSync(first).sort();
		assert.deepEqual(files, colours.map((c) => `${stem(c)}.theme`).sort());
		const sums = recorded('SHA256SUMS');
		for (const file of files) {
			const bytes = readFileSync(join(first, file));
			assert.equal(sha256(bytes), sums[file], `${file} drifted`);
			assert.ok(bytes.equals(readFileSync(join(second, file))));
		}
	} finally {
		rmSync(first, { recursive: true, force: true });
		rmSync(second, { recursive: true, force: true });
	}
});

test(
	'each theme names a colour scheme that the style has, its own wallpaper and the Afterglow pointers',
	needTools,
	() => {
		const out = render();
		try {
			for (const colour of colours) {
				const text = readFileSync(join(out, `${stem(colour)}.theme`), 'latin1');
				assert.ok(text.includes('\r\n') && !/[^\r]\n/.test(text), 'CRLF line ends');
				assert.match(text, /SPDX-License-Identifier: Apache-2\.0 OR MIT/);
				const ini = parse(text);
				assert.equal(ini['Theme'].DisplayName, `Afterglow ${colour}`);
				assert.ok(
					schemeNames.includes(ini['VisualStyles'].ColorStyle),
					`${colour}: no such scheme`,
				);
				assert.equal(ini['VisualStyles'].ColorStyle, colour);
				assert.equal(ini['VisualStyles'].Size, 'Normal');
				assert.equal(
					ini['VisualStyles'].Path,
					'%WINDIR%\\Resources\\Themes\\Afterglow\\afterglow.msstyles',
				);
				assert.equal(
					ini['Control Panel\\Desktop'].Wallpaper,
					`%SystemRoot%\\Web\\Wallpaper\\${colour}.bmp`,
				);
				assert.equal(ini['Control Panel\\Desktop'].WallpaperStyle, '10');
				assert.equal(ini['Control Panel\\Desktop'].TileWallpaper, '0');
				assert.equal(ini['Control Panel\\Cursors'].DefaultValue, 'Afterglow Default');
			}
		} finally {
			rmSync(out, { recursive: true, force: true });
		}
	},
);
