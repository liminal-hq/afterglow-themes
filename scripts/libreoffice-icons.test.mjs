// Tests for the LibreOffice icon themes: nothing is lost or left in Colibre's colours, and they read on a toolbar
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { cinnamonVariants } from './cinnamon-roles.mjs';
import { contrast } from './colour.mjs';
import { ICON_COLOURS, ICON_THEMES, packExtension, recolour } from './libreoffice-icons.mjs';

const haveTools = ['zip', 'unzip'].every(
	(tool) => spawnSync('which', [tool], { stdio: 'ignore' }).status === 0,
);

test('only the known colours change, in any letter case', () => {
	assert.equal(
		recolour('<path fill="#1E8BCD"/><path fill="#ff0000"/>'),
		`<path fill="${ICON_COLOURS['#1e8bcd']}"/><path fill="#ff0000"/>`,
	);
});

test('the outline and the middle of each hue read on every toolbar', () => {
	for (const t of Object.values(cinnamonVariants)) {
		const outline = ICON_COLOURS[t.mode === 'dark' ? '#fafafa' : '#3a3a38'];
		assert.ok(contrast(outline, t.raised) >= 7, `${t.label}: outline`);
		for (const middle of ['#1e8bcd', '#ed3d3b', '#a846b2']) {
			const ratio = contrast(ICON_COLOURS[middle], t.raised);
			assert.ok(ratio >= 3, `${t.label}: ${middle} is ${ratio.toFixed(2)}:1`);
		}
	}
});

test(
	'the extension holds both icon themes, complete and in Afterglow colours',
	haveTools ? {} : { skip: 'zip and unzip are not installed' },
	() => {
		const scratch = mkdtempSync(join(tmpdir(), 'afterglow-oxt-'));
		try {
			packExtension(join(scratch, 'a.oxt'));
			execFileSync('unzip', ['-q', join(scratch, 'a.oxt'), '-d', join(scratch, 'x')]);
			assert.ok(readdirSync(join(scratch, 'x')).includes('Paths.xcu'));
			for (const [name, archive] of Object.entries(ICON_THEMES)) {
				const [ours, theirs] = [join(scratch, name), join(scratch, `${name}-upstream`)];
				const packed = join(scratch, 'x', 'iconsets', `images_${name}.zip`);
				const original = fileURLToPath(
					new URL(`../libreoffice/upstream/${archive}`, import.meta.url),
				);
				execFileSync('unzip', ['-q', packed, '-d', ours]);
				execFileSync('unzip', ['-q', original, '-d', theirs]);
				const files = readdirSync(ours, { recursive: true }).sort();
				assert.deepEqual(files, readdirSync(theirs, { recursive: true }).sort());
				const links = (folder) => readFileSync(join(folder, 'links.txt'), 'utf8');
				assert.equal(links(ours), links(theirs));
				for (const file of files.filter((path) => path.endsWith('.svg'))) {
					const svg = readFileSync(join(ours, file), 'utf8').toLowerCase();
					const left = Object.keys(ICON_COLOURS).find((colour) => svg.includes(colour));
					assert.equal(left, undefined, `${name}: ${file} still has ${left}`);
				}
			}
		} finally {
			rmSync(scratch, { recursive: true, force: true });
		}
	},
);
