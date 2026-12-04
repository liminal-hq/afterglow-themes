// Tests for the three pointer sets: Outline is Afterglow recoloured, Large is Afterglow at 1.5 times the size, and every slot is drawn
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

const pointers = join(fileURLToPath(new URL('..', import.meta.url)), 'desktop', 'pointers');
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

const haveTools =
	spawnSync('python3', ['-c', 'import PIL, numpy'], { stdio: 'ignore' }).status === 0;
const needTools = haveTools ? {} : { skip: 'python3 with Pillow and numpy is not installed' };

test('the generator and renderer match their recorded hashes', () => {
	const recorded = Object.fromEntries(
		readFileSync(join(pointers, 'SHA256SUMS.masters'), 'utf8')
			.trim()
			.split('\n')
			.map((line) => line.split(/\s+/).reverse()),
	);
	assert.deepEqual(Object.keys(recorded).sort(), ['gen-cursors.py', 'render.py']);
	for (const [name, hash] of Object.entries(recorded)) {
		assert.equal(sha256(readFileSync(join(pointers, name))), hash, `${name} changed`);
	}
});

test(
	'Outline has the alpha masks and hot spots of Afterglow, Large is 1.5 times the size (test_pointers.py)',
	needTools,
	() => {
		const result = spawnSync(
			'python3',
			['-m', 'unittest', 'discover', '-s', pointers, '-p', 'test_pointers.py'],
			{ encoding: 'utf8' },
		);
		assert.equal(result.status, 0, result.stderr);
	},
);

test('render.py writes the three sets with the recorded hashes', needTools, () => {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-pointers-'));
	try {
		execFileSync('python3', ['-I', join(pointers, 'render.py'), out], { stdio: 'ignore' });
		const recorded = Object.fromEntries(
			readFileSync(join(pointers, 'SHA256SUMS'), 'utf8')
				.trim()
				.split('\n')
				.map((line) => line.split(/\s+/).reverse()),
		);
		const written = [
			...readdirSync(out).filter((f) => /\.(cur|ani)$/.test(f)),
			...readdirSync(join(out, 'outline')).map((f) => `outline/${f}`),
			...readdirSync(join(out, 'large')).map((f) => `large/${f}`),
		].sort();
		assert.deepEqual(written, Object.keys(recorded).sort());
		assert.equal(written.length, 96);
		for (const file of written) {
			assert.equal(sha256(readFileSync(join(out, file))), recorded[file], `${file} drifted`);
		}
	} finally {
		rmSync(out, { recursive: true, force: true });
	}
});
