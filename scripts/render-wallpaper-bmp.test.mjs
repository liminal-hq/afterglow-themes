// Tests for the Dusk wallpaper BMP's Python renderer: hashes, size and depth, repeatable bytes, and the same bytes as the Node renderer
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
const NAME = 'afterglow-dusk-dark-smooth-1024x768.bmp';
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
				const [hash, name] = line.split(/\s+/);
				return [name, hash];
			}),
	);

function render() {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-wallpaper-'));
	execFileSync('python3', ['-I', join(folder, 'render.py'), out], { stdio: 'ignore' });
	return out;
}

test('the Dusk master and the renderer match their recorded hashes', () => {
	const recorded = sums('SHA256SUMS.masters');
	assert.deepEqual(Object.keys(recorded).sort(), [
		'../../assets/wallpapers/afterglow-dusk-dark-smooth.svg',
		'render.py',
	]);
	for (const [name, hash] of Object.entries(recorded)) {
		assert.equal(sha256(readFileSync(join(folder, name))), hash, `${name} changed`);
	}
	assert.match(
		readFileSync(join(folder, 'render.py'), 'utf8'),
		/SPDX-License-Identifier: Apache-2\.0 OR MIT/,
	);
});

test(
	'the render is a 1024 x 768 24-bit bottom-up BMP, the same bytes twice, matching the recorded hash',
	needTools,
	() => {
		const [first, second] = [render(), render()];
		try {
			const bytes = readFileSync(join(first, NAME));
			assert.equal(bytes.toString('latin1', 0, 2), 'BM');
			assert.equal(bytes.length, 54 + 1024 * 768 * 3);
			assert.equal(bytes.readUInt32LE(14), 40);
			assert.equal(bytes.readInt32LE(18), 1024);
			assert.equal(bytes.readInt32LE(22), 768, 'positive height: rows are bottom-up');
			assert.equal(bytes.readUInt16LE(28), 24);
			assert.equal(bytes.readUInt32LE(30), 0, 'uncompressed');
			assert.deepEqual(bytes, readFileSync(join(second, NAME)));
			assert.equal(sha256(bytes), sums('SHA256SUMS')[NAME]);
		} finally {
			rmSync(first, { recursive: true, force: true });
			rmSync(second, { recursive: true, force: true });
		}
	},
);

test(
	"the Python render is byte for byte the Node renderer's BMP",
	{ skip: !haveMagick && 'ImageMagick is not installed' },
	() => {
		const scratch = join('dist', `wallpaper-test-${process.pid}`);
		const out = render();
		try {
			execFileSync(
				'node',
				['scripts/render-wallpapers.mjs', '--out', scratch, '--only', 'afterglow-dusk-dark-smooth'],
				{
					cwd: root,
					stdio: 'ignore',
				},
			);
			assert.deepEqual(
				readFileSync(join(out, NAME)),
				readFileSync(join(root, scratch, 'bmp', NAME)),
			);
		} finally {
			rmSync(out, { recursive: true, force: true });
			rmSync(join(root, scratch), { recursive: true, force: true });
		}
	},
);
