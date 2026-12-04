// Tests for the ReactOS Appearance-page preview master and its renderer: hashes, size, depth, no key colour and repeatable bytes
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

const appearance = join(fileURLToPath(new URL('..', import.meta.url)), 'desktop', 'appearance');
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

// The renderer needs rsvg-convert and Python with Pillow; the Desktop style job has them, a plain test run may not
const haveTools =
	spawnSync('rsvg-convert', ['--version'], { stdio: 'ignore' }).status === 0 &&
	spawnSync('python3', ['-c', 'import PIL'], { stdio: 'ignore' }).status === 0;
const needTools = haveTools
	? {}
	: { skip: 'rsvg-convert and python3 with Pillow are not installed' };

const sums = (file) =>
	Object.fromEntries(
		readFileSync(join(appearance, file), 'utf8')
			.trim()
			.split('\n')
			.map((line) => {
				const [hash, name] = line.split(/\s+/);
				return [name, hash];
			}),
	);

function render() {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-appearance-'));
	execFileSync('python3', [join(appearance, 'render.py'), out], { stdio: 'ignore' });
	return out;
}

test('the master and renderer match their recorded hashes', () => {
	const recorded = sums('SHA256SUMS.masters');
	assert.deepEqual(Object.keys(recorded).sort(), ['render.py', 'theme-preview.svg']);
	for (const [name, hash] of Object.entries(recorded)) {
		assert.equal(sha256(readFileSync(join(appearance, name))), hash, `${name} changed`);
	}
});

test('the master is four times 180 x 163, keeps its licence header and is self-contained', () => {
	const svg = readFileSync(join(appearance, 'theme-preview.svg'), 'utf8');
	assert.match(svg, /SPDX-License-Identifier: Apache-2\.0 OR MIT/);
	assert.match(svg, /\(c\) Copyright 2026 Liminal HQ, Scott Morris/);
	assert.ok(svg.includes('width="720" height="652" viewBox="0 0 180 163"'));
	assert.ok(!/<text[\s>]/.test(svg), 'live text needs a font to render');
	assert.ok(!/<script|font-family|href=|<image|@import/.test(svg), 'not self-contained');
	assert.ok(!/#ff00ff/i.test(svg), 'the key colour is not used');
});

test(
	'the preview is a 180 x 163, 24-bit, bottom-up BMP with the recorded hash and no key colour',
	needTools,
	() => {
		const out = render();
		try {
			const bmp = readFileSync(join(out, 'afterglow-preview.bmp'));
			assert.equal(bmp.toString('latin1', 0, 2), 'BM');
			assert.equal(
				bmp.length,
				54 + 540 * 163,
				'rows of 540 bytes (180 x 3, already four-byte aligned)',
			);
			assert.equal(bmp.readUInt32LE(2), bmp.length);
			assert.equal(bmp.readUInt32LE(10), 54);
			assert.equal(bmp.readInt32LE(18), 180);
			assert.equal(bmp.readInt32LE(22), 163, 'positive height: rows are bottom-up');
			assert.equal(bmp.readUInt16LE(28), 24);
			assert.equal(bmp.readUInt32LE(30), 0, 'BI_RGB');
			assert.equal(sha256(bmp), sums('SHA256SUMS')['afterglow-preview.bmp'], 'the BMP drifted');
			for (let offset = 54; offset < bmp.length; offset += 3) {
				const key = bmp[offset] === 255 && bmp[offset + 1] === 0 && bmp[offset + 2] === 255;
				assert.ok(!key, `a #ff00ff pixel at byte ${offset}`);
			}
		} finally {
			rmSync(out, { recursive: true, force: true });
		}
	},
);

test('rendering twice gives the same bytes', needTools, () => {
	const first = render();
	const second = render();
	try {
		assert.ok(
			readFileSync(join(first, 'afterglow-preview.bmp')).equals(
				readFileSync(join(second, 'afterglow-preview.bmp')),
			),
		);
	} finally {
		rmSync(first, { recursive: true, force: true });
		rmSync(second, { recursive: true, force: true });
	}
});
