// Tests for the Linux sound theme: the format and hash of every file, repeatable samples, the theme file and the script that selects it
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { chmodSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const folder = join(fileURLToPath(new URL('..', import.meta.url)), 'cinnamon', 'sounds');
const theme = join(folder, 'Afterglow');
const files = readdirSync(join(theme, 'stereo'));
const sums = Object.fromEntries(
	readFileSync(join(folder, 'SHA256SUMS'), 'utf8')
		.trim()
		.split('\n')
		.map((line) => line.split(/\s+/).reverse()),
);

test('every file is stereo Ogg Vorbis at 48 kHz, with its licence, and matches its recorded hash', () => {
	assert.equal(files.length, 26);
	assert.equal(Object.keys(sums).length, 2 * files.length);
	for (const file of files) {
		const bytes = readFileSync(join(theme, 'stereo', file));
		const hash = createHash('sha256').update(bytes).digest('hex');
		assert.equal(hash, sums[`Afterglow/stereo/${file}`], file);
		assert.ok(file.replace(/oga$/, 'pcm') in sums, file);
		assert.equal(bytes.toString('latin1', 0, 4), 'OggS', file);
		// The first packet: its type, "vorbis", a version, the channels and the sample rate
		const at = bytes.indexOf('\x01vorbis', 0, 'latin1');
		assert.equal(at, 28, `${file} is Vorbis`);
		assert.equal(bytes[at + 11], 2, `${file} is stereo`);
		assert.equal(bytes.readUInt32LE(at + 12), 48000, `${file} rate`);
		assert.ok(bytes.includes('LICENSE=Apache-2.0 OR MIT'), `${file} licence`);
	}
});

test('the synthesizer makes the recorded samples again', () => {
	execFileSync('python3', [join(folder, 'gen_sounds.py'), '--check'], { stdio: 'pipe' });
});

test('the theme file names the folder and falls back to the freedesktop.org sounds', () => {
	const text = readFileSync(join(theme, 'index.theme'), 'utf8');
	assert.match(text, /^\[Sound Theme\]\nName=Afterglow$/m);
	assert.match(text, /^Inherits=freedesktop\nDirectories=stereo$/m);
});

test('the script sets each Cinnamon sound to a file that exists, turns none on, and undoes the same settings', () => {
	const scratch = mkdtempSync(join(tmpdir(), 'afterglow-sounds-'));
	try {
		// A stand-in for gsettings that only writes down what it is asked
		const log = join(scratch, 'log');
		writeFileSync(join(scratch, 'gsettings'), '#!/bin/sh\necho "$@" >> "$LOG"\n');
		chmodSync(join(scratch, 'gsettings'), 0o755);
		const run = (...args) => {
			writeFileSync(log, '');
			const env = { ...process.env, PATH: `${scratch}:${process.env.PATH}`, LOG: log };
			const { status } = spawnSync(join(theme, 'use-sounds.sh'), args, { env });
			const lines = readFileSync(log, 'utf8').trim().split('\n').filter(Boolean);
			return { status, calls: lines.map((line) => line.split(' ')) };
		};
		const on = run();
		assert.equal(on.status, 0);
		assert.equal(on.calls.length, 14);
		for (const [verb, , key, ...value] of on.calls) {
			assert.equal(verb, 'set');
			assert.match(key, /-file$|^theme-name$/);
			if (key === 'theme-name') assert.deepEqual(value, ['Afterglow']);
			else assert.ok(files.includes(value.join(' ').split('/').pop()), key);
		}
		const off = run('--undo');
		assert.equal(off.status, 0);
		assert.deepEqual(
			off.calls,
			on.calls.map(([, schema, key]) => ['reset', schema, key]),
		);
		assert.deepEqual(run('--other'), { status: 1, calls: [] });
	} finally {
		rmSync(scratch, { recursive: true, force: true });
	}
});
