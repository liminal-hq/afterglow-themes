// Tests for the Linux pointer themes: every size, name and hot spot is there, and the busy pointers move
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import {
	lstatSync,
	mkdtempSync,
	readdirSync,
	readFileSync,
	readlinkSync,
	realpathSync,
	rmSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, before, describe, test } from 'node:test';
import { fileURLToPath } from 'node:url';

const generator = fileURLToPath(new URL('../cinnamon/pointers/gen_xcursor.py', import.meta.url));
const haveTools =
	spawnSync('python3', ['-c', 'import PIL, numpy'], { stdio: 'ignore' }).status === 0;
const themes = ['Afterglow-Dark-Gold', 'Afterglow-Light-Gold', 'Afterglow-White'];
const sizes = [24, 32, 48, 64, 96];

// Every pointer name in CSS, which GTK, Qt and browsers all ask for
const CSS =
	`default context-menu help pointer progress wait cell crosshair text vertical-text alias copy
	move no-drop not-allowed grab grabbing e-resize n-resize ne-resize nw-resize s-resize se-resize
	sw-resize w-resize ew-resize ns-resize nesw-resize nwse-resize col-resize row-resize all-scroll
	zoom-in zoom-out`.split(/\s+/);

// The images of an Xcursor file, from its table of contents
const read = (path) => {
	const file = readFileSync(path);
	assert.equal(file.toString('latin1', 0, 4), 'Xcur', path);
	return Array.from({ length: file.readUInt32LE(12) }, (_, i) => {
		const at = file.readUInt32LE(16 + 12 * i + 8);
		const [, , size, , width, height, x, y, delay] = Array.from({ length: 9 }, (_, field) =>
			file.readUInt32LE(at + 4 * field),
		);
		const pixels = file.subarray(at + 36, at + 36 + width * height * 4);
		assert.equal(pixels.length, width * height * 4, `${path} is cut short`);
		return { size, width, height, x, y, delay, pixels };
	});
};

describe(
	'Linux pointer themes',
	haveTools ? {} : { skip: 'python3 with Pillow and numpy is not installed' },
	() => {
		let out;
		const cursors = (theme) => join(out, theme, 'cursors');
		before(() => {
			out = mkdtempSync(join(tmpdir(), 'afterglow-xcursor-'));
			execFileSync('python3', [generator, out]);
		});
		after(() => rmSync(out, { recursive: true, force: true }));

		test('each theme has every CSS name, and its links stay inside it', () => {
			assert.deepEqual(readdirSync(out).sort(), themes);
			for (const theme of themes) {
				const names = readdirSync(cursors(theme));
				assert.deepEqual(
					CSS.filter((name) => !names.includes(name)),
					[],
				);
				for (const name of names) {
					const path = join(cursors(theme), name);
					if (!lstatSync(path).isSymbolicLink()) continue;
					assert.ok(!readlinkSync(path).includes('/'), `${name} links outside its folder`);
					realpathSync(path); // throws if the link leads nowhere
				}
			}
		});

		test('each pointer has every size, and a hot spot on its canvas', () => {
			for (const theme of themes) {
				for (const name of CSS) {
					const images = read(join(cursors(theme), name));
					assert.deepEqual([...new Set(images.map(({ size }) => size))], sizes, name);
					for (const { size, width, height, x, y, pixels } of images) {
						assert.equal(width, Math.ceil((size * 4) / 3), name);
						assert.ok(x < width && y < height, `${name} at ${size}`);
						// Colours are premultiplied, so none is brighter than its own alpha
						for (let i = 0; i < pixels.length; i += 4) {
							const alpha = pixels[i + 3];
							if (Math.max(pixels[i], pixels[i + 1], pixels[i + 2]) > alpha)
								assert.fail(`${name} at ${size} is not premultiplied`);
						}
					}
				}
			}
		});

		test('the busy pointers have eight different frames, and the rest hold still', () => {
			for (const theme of themes) {
				for (const name of CSS) {
					const moves = ['progress', 'wait'].includes(name);
					for (const size of sizes) {
						const images = read(join(cursors(theme), name)).filter((i) => i.size === size);
						assert.equal(images.length, moves ? 8 : 1, `${name} at ${size}`);
						assert.ok(images.every(({ delay }) => delay === (moves ? 100 : 0)));
						assert.equal(
							new Set(images.map((i) => i.pixels.toString('latin1'))).size,
							images.length,
						);
					}
				}
			}
		});
	},
);
