// Tests for the Afterglow sound scheme's synthesizer: the script's hash, the format and level of every file, repeatable bytes and the registry file
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const folder = join(fileURLToPath(new URL('..', import.meta.url)), 'desktop', 'sounds');
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');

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

const render = () => {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-sounds-'));
	execFileSync('python3', ['-I', join(folder, 'render.py'), out], { stdio: 'ignore' });
	return out;
};

test('the script matches its recorded hash, has a licence header and uses only the standard library', () => {
	assert.deepEqual(sums('SHA256SUMS.masters'), {
		'render.py': sha256(readFileSync(join(folder, 'render.py'))),
	});
	const text = readFileSync(join(folder, 'render.py'), 'utf8');
	assert.match(text, /\(c\) Copyright 2026 Liminal HQ, Scott Morris/);
	assert.match(text, /SPDX-License-Identifier: Apache-2\.0 OR MIT/);
	const imports = [...text.matchAll(/^(?:import|from) (\w+)/gm)].map((m) => m[1]);
	assert.deepEqual(
		imports.sort(),
		['collections', 'dataclasses', 'io', 'math', 'os', 'sys', 'wave'],
		'no third-party module',
	);
});

test('the render writes 16 stereo 16-bit 11025 Hz WAV files peaking at -6 dBFS, the same bytes twice, matching the sums', () => {
	const recorded = sums('SHA256SUMS');
	const names = Object.keys(recorded).filter((name) => name.endsWith('.wav'));
	assert.equal(names.length, 16);
	assert.ok('afterglow-sounds.reg' in recorded);
	const [first, second] = [render(), render()];
	try {
		const peak = Math.round(10 ** (-6 / 20) * 32767);
		for (const name of names) {
			const bytes = readFileSync(join(first, name));
			assert.equal(bytes.toString('latin1', 0, 4), 'RIFF', name);
			assert.equal(bytes.toString('latin1', 8, 12), 'WAVE', name);
			assert.equal(bytes.readUInt16LE(20), 1, `${name} is PCM`);
			assert.equal(bytes.readUInt16LE(22), 2, `${name} is stereo`);
			assert.equal(bytes.readUInt32LE(24), 11025, `${name} rate`);
			assert.equal(bytes.readUInt16LE(34), 16, `${name} depth`);
			let highest = 0;
			for (let at = 44; at + 1 < bytes.length; at += 2) {
				highest = Math.max(highest, Math.abs(bytes.readInt16LE(at)));
			}
			assert.equal(highest, peak, `${name} peaks at -6 dBFS`);
			for (let at = 44; at + 3 < bytes.length; at += 4) {
				assert.equal(bytes.readInt16LE(at), bytes.readInt16LE(at + 2), `${name} channels differ`);
			}
		}
		for (const name of Object.keys(recorded)) {
			const bytes = readFileSync(join(first, name));
			assert.deepEqual(bytes, readFileSync(join(second, name)), `${name} differs between renders`);
			assert.equal(sha256(bytes), recorded[name], `${name} drifted from SHA256SUMS`);
		}
	} finally {
		rmSync(first, { recursive: true, force: true });
		rmSync(second, { recursive: true, force: true });
	}
});

test('the registry file names the scheme and points every sound at a file the render writes', () => {
	const out = render();
	try {
		const reg = readFileSync(join(out, 'afterglow-sounds.reg'), 'latin1');
		assert.match(reg, /^Windows Registry Editor Version 5\.00\r?\n/);
		assert.match(reg, /SPDX-License-Identifier: Apache-2\.0 OR MIT/);
		assert.match(reg, /\[HKEY_CURRENT_USER\\AppEvents\\Schemes\\Names\\Afterglow\]/);
		const written = new Set(Object.keys(sums('SHA256SUMS')));
		const used = new Set();
		for (const [, hex] of reg.matchAll(/@=hex\(2\):([0-9a-f,]+)/g)) {
			const text = Buffer.from(hex.replace(/,/g, ''), 'hex')
				.toString('utf16le')
				.replace(/\0+$/, '');
			if (text === '') continue;
			assert.match(text, /^%SystemRoot%\\Media\\Afterglow_\w+\.wav$/);
			used.add(text.split('\\').pop());
		}
		for (const name of used) assert.ok(written.has(name), `${name} is not rendered`);
		assert.equal(used.size, 16, 'every sound is used by some event');
	} finally {
		rmSync(out, { recursive: true, force: true });
	}
});
