// Tests for the file copy and delete animations: the AVI structure the animation control needs, the stock layout, repeatable bytes and the hashes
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

const avi = join(fileURLToPath(new URL('..', import.meta.url)), 'desktop', 'avi');
const sha256 = (bytes) => createHash('sha256').update(bytes).digest('hex');
const haveTools =
	spawnSync('rsvg-convert', ['--version'], { stdio: 'ignore' }).status === 0 &&
	spawnSync('python3', ['-c', 'import PIL'], { stdio: 'ignore' }).status === 0;
const needTools = haveTools
	? {}
	: { skip: 'rsvg-convert and python3 with Pillow are not installed' };
// file -> frames, as the stock files have them (shell32.dll 160, 161, 167 and 168; 164 and 169)
const FILES = { '160+161+167+168.avi': 24, '164+169.avi': 38 };

const sums = (file) =>
	Object.fromEntries(
		readFileSync(join(avi, file), 'utf8')
			.trim()
			.split('\n')
			.map((line) => {
				const [hash, name] = line.split(/\s{2}/);
				return [name, hash];
			}),
	);

function render() {
	const out = mkdtempSync(join(tmpdir(), 'afterglow-avi-'));
	execFileSync('python3', [join(avi, 'gen_avi.py'), out], { stdio: 'ignore' });
	return out;
}

// The pixels' palette indices of one RLE8 frame, top row first
function decode(data, width, height) {
	const rows = Array.from({ length: height }, () => new Array(width).fill(0));
	let x = 0;
	let y = height - 1;
	for (let i = 0; i < data.length;) {
		const [count, value] = [data[i], data[i + 1]];
		i += 2;
		if (count) {
			for (let k = 0; k < count; k++) rows[y][x++] = value;
		} else if (value === 0) {
			[x, y] = [0, y - 1];
		} else if (value === 1) {
			break;
		} else if (value === 2) {
			x += data[i];
			y -= data[i + 1];
			i += 2;
		} else {
			for (let k = 0; k < value; k++) rows[y][x++] = data[i + k];
			i += (value + 1) & ~1;
		}
	}
	return rows;
}

test('the generator matches its recorded hash', () => {
	const recorded = sums('SHA256SUMS.masters');
	assert.deepEqual(Object.keys(recorded), ['gen_avi.py']);
	const bytes = readFileSync(join(avi, 'gen_avi.py'));
	assert.equal(sha256(bytes), recorded['gen_avi.py'], 'gen_avi.py changed');
	assert.match(bytes.toString('utf8'), /SPDX-License-Identifier: Apache-2\.0 OR MIT/);
});

test(
	'each AVI is a 272 x 60, 8-bit RLE8 video of the stock frame count at 10 frames a second, cream first, and every frame decodes',
	needTools,
	() => {
		const [first, second] = [render(), render()];
		try {
			const recorded = sums('SHA256SUMS');
			assert.deepEqual(Object.keys(recorded).sort(), Object.keys(FILES).sort());
			for (const [name, frames] of Object.entries(FILES)) {
				const bytes = readFileSync(join(first, name));
				assert.deepEqual(
					bytes,
					readFileSync(join(second, name)),
					`${name} differs between renders`,
				);
				assert.equal(sha256(bytes), recorded[name], `${name} hash`);
				assert.equal(bytes.toString('latin1', 0, 4), 'RIFF');
				assert.equal(bytes.toString('latin1', 8, 12), 'AVI ');
				assert.equal(bytes.readUInt32LE(4), bytes.length - 8, `${name} RIFF size`);
				const avih = bytes.indexOf('avih') + 8;
				assert.equal(bytes.readUInt32LE(avih), 100000, 'a tenth of a second a frame');
				assert.equal(bytes.readUInt32LE(avih + 16), frames, `${name} frames`);
				assert.deepEqual([bytes.readUInt32LE(avih + 32), bytes.readUInt32LE(avih + 36)], [272, 60]);
				const strh = bytes.indexOf('strh') + 8;
				assert.equal(bytes.toString('latin1', strh, strh + 8), 'vidsmrle');
				assert.deepEqual([bytes.readUInt32LE(strh + 20), bytes.readUInt32LE(strh + 24)], [10, 100]);
				assert.equal(bytes.readUInt32LE(strh + 32), frames, `${name} stream length`);
				const strf = bytes.indexOf('strf') + 8;
				assert.equal(bytes.readUInt32LE(strf), 40);
				assert.deepEqual([bytes.readInt32LE(strf + 4), bytes.readInt32LE(strf + 8)], [272, 60]);
				assert.equal(bytes.readUInt16LE(strf + 14), 8, `${name} depth`);
				assert.equal(bytes.readUInt32LE(strf + 16), 1, `${name} is BI_RLE8`);
				// the first palette entry (B, G, R) is the classic cream the dialog sits on
				assert.deepEqual([...bytes.subarray(strf + 40, strf + 43)], [200, 208, 212]);
				// the frames: 00dc chunks, each decoding to 272 x 60 with the background in the corners
				let at = bytes.indexOf('movi') + 4;
				let seen = 0;
				while (bytes.toString('latin1', at, at + 4) === '00dc') {
					const size = bytes.readUInt32LE(at + 4);
					const rows = decode(bytes.subarray(at + 8, at + 8 + size), 272, 60);
					assert.equal(rows[0][0], 0, `${name} frame ${seen} top left is the background`);
					assert.equal(rows[59][271], 0, `${name} frame ${seen} bottom right is the background`);
					at += 8 + size + (size % 2);
					seen++;
				}
				assert.equal(seen, frames, `${name} chunks`);
				assert.equal(bytes.toString('latin1', at, at + 4), 'idx1');
			}
		} finally {
			rmSync(first, { recursive: true, force: true });
			rmSync(second, { recursive: true, force: true });
		}
	},
);
