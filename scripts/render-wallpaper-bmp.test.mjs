// Tests for the wallpaper BMPs' Python renderer: the twenty scenes and their names, hashes, size and depth, repeatable bytes, and the same bytes as the Node renderer
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const folder = join(root, 'desktop', 'wallpapers');
const palettes = ['dusk', 'ember', 'aurora', 'graphite', 'indigo'];
const scenes = palettes.flatMap((palette) =>
	['dark', 'light'].flatMap((mode) =>
		['smooth', 'stepped'].map((style) => `${palette}-${mode}-${style}`),
	),
);
// The name a person sees in Display Properties: "Dusk", "Dusk Light", "Dusk Stepped", "Dusk Light Stepped"
const friendly = (scene) => {
	const [palette, mode, style] = scene.split('-');
	return [
		palette[0].toUpperCase() + palette.slice(1),
		...(mode === 'light' ? ['Light'] : []),
		...(style === 'stepped' ? ['Stepped'] : []),
	].join(' ');
};
const file = (scene) => `${friendly(scene)}.bmp`;
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

// The renderers need rsvg-convert and Python with Pillow and numpy; the Node one also needs ImageMagick
const haveTools =
	spawnSync('rsvg-convert', ['--version'], { stdio: 'ignore' }).status === 0 &&
	spawnSync('python3', ['-c', 'import PIL, numpy'], { stdio: 'ignore' }).status === 0;
const needTools = haveTools
	? {}
	: { skip: 'rsvg-convert and python3 with Pillow and numpy are not installed' };
const haveMagick =
	haveTools && spawnSync('magick', ['--version'], { stdio: 'ignore' }).status === 0;

const sums = (file) =>
	Object.fromEntries(
		readFileSync(join(folder, file), 'utf8')
			.trim()
			.split('\n')
			.map((line) => {
				const [, hash, name] = /^(\w{64}) [ *](.+)$/.exec(line);
				return [name, hash];
			}),
	);

function render(...only) {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-wallpaper-'));
	execFileSync('python3', ['-I', join(folder, 'render.py'), out, ...only], { stdio: 'ignore' });
	return out;
}

test('the twenty names are what Display Properties shows', () => {
	assert.equal(new Set(scenes).size, 20);
	assert.deepEqual(scenes.slice(0, 4).map(file), [
		'Dusk.bmp',
		'Dusk Stepped.bmp',
		'Dusk Light.bmp',
		'Dusk Light Stepped.bmp',
	]);
});

test('the masters and the renderer match their recorded hashes', () => {
	const recorded = sums('SHA256SUMS.masters');
	assert.deepEqual(
		Object.keys(recorded).sort(),
		[
			...scenes.map((scene) => `../../assets/wallpapers/afterglow-${scene}.svg`),
			'render.py',
		].sort(),
	);
	for (const [name, hash] of Object.entries(recorded)) {
		assert.equal(sha256(readFileSync(join(folder, name))), hash, `${name} changed`);
	}
	assert.match(
		readFileSync(join(folder, 'render.py'), 'utf8'),
		/SPDX-License-Identifier: Apache-2\.0 OR MIT/,
	);
});

test(
	'all twenty renders are 1024 x 768 24-bit bottom-up BMPs matching the recorded hashes',
	needTools,
	() => {
		const out = render();
		try {
			const recorded = sums('SHA256SUMS');
			assert.deepEqual(Object.keys(recorded).sort(), scenes.map(file).sort());
			for (const scene of scenes) {
				const bytes = readFileSync(join(out, file(scene)));
				assert.equal(bytes.toString('latin1', 0, 2), 'BM');
				assert.equal(bytes.length, 54 + 1024 * 768 * 3);
				assert.equal(bytes.readUInt32LE(14), 40);
				assert.equal(bytes.readInt32LE(18), 1024);
				assert.equal(bytes.readInt32LE(22), 768, 'positive height: rows are bottom-up');
				assert.equal(bytes.readUInt16LE(28), 24);
				assert.equal(bytes.readUInt32LE(30), 0, 'uncompressed');
				assert.equal(sha256(bytes), recorded[file(scene)], `${file(scene)} drifted`);
			}
		} finally {
			rmSync(out, { recursive: true, force: true });
		}
	},
);

test('rendering one scene twice gives the same bytes', needTools, () => {
	const [first, second] = [render('indigo-light-smooth'), render('indigo-light-smooth')];
	try {
		assert.deepEqual(
			readFileSync(join(first, 'Indigo Light.bmp')),
			readFileSync(join(second, 'Indigo Light.bmp')),
		);
	} finally {
		rmSync(first, { recursive: true, force: true });
		rmSync(second, { recursive: true, force: true });
	}
});

// The scenes where a plain float pipeline rounds one pixel differently from ImageMagick: a bright edge, a dither and a stepped light scene
const nodeScenes = [
	'ember-light-stepped',
	'graphite-light-stepped',
	'graphite-dark-smooth',
	'dusk-dark-smooth',
];
test(
	"the Python render is byte for byte the Node renderer's BMP",
	{ skip: !haveMagick && 'ImageMagick is not installed' },
	() => {
		const scratch = join('dist', `wallpaper-test-${process.pid}`);
		const out = render(...nodeScenes);
		try {
			for (const scene of nodeScenes) {
				execFileSync(
					'node',
					['scripts/render-wallpapers.mjs', '--out', scratch, '--only', `afterglow-${scene}`],
					{ cwd: root, stdio: 'ignore' },
				);
				assert.deepEqual(
					readFileSync(join(out, file(scene))),
					readFileSync(join(root, scratch, 'bmp', `afterglow-${scene}-1024x768.bmp`)),
					scene,
				);
			}
		} finally {
			rmSync(out, { recursive: true, force: true });
			rmSync(join(root, scratch), { recursive: true, force: true });
		}
	},
);
