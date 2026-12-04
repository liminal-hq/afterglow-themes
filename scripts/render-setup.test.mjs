// Tests for the Afterglow Setup art: the bitmap map rows for syssetup.dll and userinit.exe and the hash lists
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));

// module:resource -> [width, height, bits] of the stock bitmap it replaces (the plan's inventory: the status banner and bar are the
// About banner and logon bar, and the live logo's mask is 8-bit)
const STOCK = {
	'syssetup.dll:100': [164, 400, 24],
	'syssetup.dll:101': [49, 49, 24],
	'syssetup.dll:106': [413, 72, 24],
	'syssetup.dll:107': [413, 5, 24],
	'userinit.exe:100': [320, 159, 24],
	'userinit.exe:101': [320, 159, 8],
};

test('map.json names each Setup and live-disc bitmap with its stock resource, size and depth', () => {
	const map = JSON.parse(readFileSync(join(root, 'desktop', 'icons', 'map.json'), 'utf8'));
	const entries = map.bitmaps.filter((bitmap) =>
		['syssetup.dll', 'userinit.exe'].includes(bitmap.module),
	);
	const claimed = new Set();
	for (const entry of entries) {
		assert.ok(existsSync(join(root, entry.file)), entry.file);
		assert.ok(Number.isInteger(entry.resource) && entry.resource > 0, entry.id);
		assert.match(entry.name, /^IDB_[A-Z]+$/, entry.id);
		for (const kind of entry.evidence) assert.ok(['source', 'binary'].includes(kind), entry.id);
		const key = `${entry.module}:${entry.resource}`;
		assert.ok(!claimed.has(key), `${key} is claimed twice`);
		claimed.add(key);
		assert.deepEqual([...entry.size, entry.bits], STOCK[key], entry.id);
	}
	assert.deepEqual([...claimed].sort(), Object.keys(STOCK).sort());
});

test('the Setup art hash lists name the five bitmaps and the masters', () => {
	const names = (file) =>
		readFileSync(join(root, 'desktop', 'setup', file), 'utf8')
			.trim()
			.split('\n')
			.map((line) => line.split(/\s+/)[1])
			.sort();
	assert.deepEqual(names('SHA256SUMS'), [
		'live-logo-mask.bmp',
		'live-logo.bmp',
		'setup-header.bmp',
		'setup-watermark-8bit.bmp',
		'setup-watermark.bmp',
	]);
	assert.deepEqual(names('SHA256SUMS.masters'), [
		'gen_setup.py',
		'live-logo.svg',
		'render.py',
		'setup-header.svg',
		'setup-watermark.svg',
		'test_setup.py',
	]);
});
