// Tests for the ReactOS visual style's render entry point: hashes of the sources, the two built styles and repeatable bytes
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

const desktop = join(fileURLToPath(new URL('..', import.meta.url)), 'desktop');
const style = join(desktop, 'style');
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

// The build needs Python with numpy and Pillow, llvm-rc, lld-link and clang; the Desktop style job has them, a plain test run may not
const haveTools =
	spawnSync('sh', ['-c', 'command -v llvm-rc lld-link clang'], { stdio: 'ignore' }).status === 0 &&
	spawnSync('python3', ['-c', 'import PIL, numpy'], { stdio: 'ignore' }).status === 0;
const needTools = haveTools
	? {}
	: { skip: 'llvm-rc, lld-link, clang and python3 with numpy and Pillow are not installed' };

const sums = (file) =>
	Object.fromEntries(
		readFileSync(file, 'utf8')
			.trim()
			.split('\n')
			.map((line) => {
				const [hash, name] = line.split(/\s+/);
				return [name, hash];
			}),
	);

test('the style sources match their recorded hashes and keep a licence header where one is allowed', () => {
	const recorded = sums(join(style, 'SHA256SUMS.masters'));
	assert.deepEqual(Object.keys(recorded).sort(), [
		'agart.py',
		'agconsole.py',
		'agdraw.py',
		'build.sh',
		'gen.py',
		'ini/normal.ini',
		'ini/scroll-classic.ini',
		'render.py',
	]);
	for (const [name, hash] of Object.entries(recorded)) {
		const bytes = readFileSync(join(style, name));
		assert.equal(sha256(bytes), hash, `${name} changed`);
		if (/\.(py|sh)$/.test(name)) {
			assert.match(bytes.toString('utf8'), /SPDX-License-Identifier: Apache-2\.0 OR MIT/, name);
		}
	}
});

test('the folder records the same two sums as the desktop build record', () => {
	assert.deepEqual(sums(join(style, 'SHA256SUMS')), sums(join(desktop, 'SHA256SUMS')));
	assert.deepEqual(Object.keys(sums(join(style, 'SHA256SUMS'))).sort(), [
		'afterglow-scrollbars.msstyles',
		'afterglow.msstyles',
	]);
});

test(
	'render.py writes both built styles, the same bytes twice, matching the recorded sums',
	needTools,
	() => {
		const [first, second] = [0, 1].map(() => {
			const out = mkdtempSync(join(tmpdir(), 'afterglow-style-'));
			execFileSync('python3', ['-I', join(style, 'render.py'), out], { stdio: 'ignore' });
			return out;
		});
		try {
			const recorded = sums(join(style, 'SHA256SUMS'));
			for (const [name, hash] of Object.entries(recorded)) {
				const bytes = readFileSync(join(first, name));
				assert.equal(bytes.toString('latin1', 0, 2), 'MZ', `${name} is a DLL`);
				assert.deepEqual(
					bytes,
					readFileSync(join(second, name)),
					`${name} differs between renders`,
				);
				assert.equal(sha256(bytes), hash, `${name} drifted from SHA256SUMS`);
			}
		} finally {
			rmSync(first, { recursive: true, force: true });
			rmSync(second, { recursive: true, force: true });
		}
	},
);
