// Draw the pictures that System Settings shows for each Cinnamon theme, as PNG files with no dependencies
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { crc32 } from 'node:zlib';
import { mix, toRgb } from './colour.mjs';
import { brand } from './palette.mjs';

// The panel's top edge
const HORIZON = [brand.orange, brand.red, brand.purple];

// A compressor is free to change its output between versions and processors, and the drift check
// compares bytes. So this writes DEFLATE itself: fixed codes, and repeats of the previous byte only,
// which is nearly all there is in a filtered picture of flat colours.
const deflate = (data) => {
	const bytes = [];
	let [held, count] = [0, 0];
	const bits = (value, width) => {
		held |= value << count;
		count += width;
		while (count >= 8) {
			bytes.push(held & 255);
			held >>>= 8;
			count -= 8;
		}
	};
	// Huffman codes go in from their highest bit
	const code = (value, width) => {
		for (let i = width - 1; i >= 0; i--) bits((value >> i) & 1, 1);
	};
	const symbol = (s) => {
		if (s < 144) code(0x30 + s, 8);
		else if (s < 256) code(0x190 + s - 144, 9);
		else if (s < 280) code(s - 256, 7);
		else code(0xc0 + s - 280, 8);
	};
	bits(0b011, 3); // the last block, with fixed codes
	for (let i = 0; i < data.length;) {
		let run = 0;
		while (i > 0 && run < 258 && i + run < data.length && data[i + run] === data[i - 1]) run++;
		if (run < 3) {
			symbol(data[i++]);
			continue;
		}
		i += run;
		if (run === 258) symbol(285);
		else if (run < 11) symbol(254 + run);
		else {
			const extra = 29 - Math.clz32(run - 3);
			symbol(257 + 4 * extra + ((run - 3) >> extra));
			bits((run - 3) & ((1 << extra) - 1), extra);
		}
		code(0, 5); // a distance of one
	}
	symbol(256);
	if (count) bits(0, 8 - count);
	return Buffer.from(bytes);
};

const adler32 = (data) => {
	let [a, b] = [1, 0];
	for (const byte of data) {
		a = (a + byte) % 65521;
		b = (b + a) % 65521;
	}
	return ((b << 16) | a) >>> 0;
};

const uint32 = (value) => {
	const buffer = Buffer.alloc(4);
	buffer.writeUInt32BE(value);
	return buffer;
};

const chunk = (type, data) => {
	const body = Buffer.concat([Buffer.from(type, 'latin1'), data]);
	return Buffer.concat([uint32(data.length), body, uint32(crc32(body))]);
};

// `pixels` is rows of RGB bytes
export const png = (width, height, pixels) => {
	const stride = width * 3;
	const rows = Buffer.alloc((stride + 1) * height);
	for (let y = 0; y < height; y++) {
		// Each row is stored as its difference from the one above
		rows[y * (stride + 1)] = 2;
		for (let x = 0; x < stride; x++) {
			const above = y ? pixels[(y - 1) * stride + x] : 0;
			rows[y * (stride + 1) + 1 + x] = pixels[y * stride + x] - above;
		}
	}
	const packed = Buffer.concat([Buffer.from([0x78, 0x01]), deflate(rows), uint32(adler32(rows))]);
	return Buffer.concat([
		Buffer.from('\x89PNG\r\n\x1a\n', 'latin1'),
		chunk('IHDR', Buffer.concat([uint32(width), uint32(height), Buffer.from([8, 2, 0, 0, 0])])),
		chunk('IDAT', packed),
		chunk('IEND', Buffer.alloc(0)),
	]);
};

// `#rrggbb` or `rgba(r, g, b, a)` as [[r, g, b], a]
const parse = (colour) => {
	if (colour.startsWith('#')) return [toRgb(colour), 1];
	const [r, g, b, a] = colour.match(/[\d.]+/g).map(Number);
	return [[r, g, b], a];
};

// Shapes are tests of whether a point is inside
const box = (x, y, w, h, r) => (px, py) => {
	const dx = Math.max(Math.abs(px - x - w / 2) - w / 2 + r, 0);
	const dy = Math.max(Math.abs(py - y - h / 2) - h / 2 + r, 0);
	return px >= x && px <= x + w && py >= y && py <= y + h && dx * dx + dy * dy <= r * r;
};
const disc = (x, y, r) => (px, py) => (px - x) ** 2 + (py - y) ** 2 <= r * r;
const ring = (x, y, r, width) => (px, py) =>
	disc(x, y, r)(px, py) && !disc(x, y, r - width)(px, py);
// A line through points, with round ends
const line = (points, width) => (px, py) =>
	points.slice(1).some(([bx, by], i) => {
		const [ax, ay] = points[i];
		const [dx, dy] = [bx - ax, by - ay];
		const along = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy);
		const t = Math.min(Math.max(along, 0), 1);
		return disc(ax + t * dx, ay + t * dy, width / 2)(px, py);
	});

const SAMPLES = 4;
const canvas = (width, height, ground) => {
	const pixels = new Float64Array(width * height * 3);
	// `paint` is a colour, or a function from x to one
	const fill = (inside, paint) => {
		for (let y = 0; y < height; y++) {
			for (let x = 0; x < width; x++) {
				let hits = 0;
				for (let s = 0; s < SAMPLES * SAMPLES; s++) {
					const sx = x + ((s % SAMPLES) + 0.5) / SAMPLES;
					const sy = y + (Math.floor(s / SAMPLES) + 0.5) / SAMPLES;
					if (inside(sx, sy)) hits++;
				}
				if (!hits) continue;
				const [rgb, alpha] = parse(typeof paint === 'function' ? paint(x + 0.5) : paint);
				const cover = (alpha * hits) / (SAMPLES * SAMPLES);
				for (let c = 0; c < 3; c++) {
					const at = (y * width + x) * 3 + c;
					pixels[at] += (rgb[c] - pixels[at]) * cover;
				}
			}
		}
	};
	fill(() => true, ground);
	return { fill, png: () => png(width, height, Buffer.from(pixels.map(Math.round))) };
};

// The colour at `x` of evenly spaced steps across `width`
const across = (steps, width) => (x) => {
	const at = Math.min(Math.max(x / width, 0), 1) * (steps.length - 1);
	const i = Math.min(Math.floor(at), steps.length - 2);
	return mix(steps[i], steps[i + 1], at - i);
};

// A small window: its title bar, a button, the default button, a check box, a radio button and a switch
const applications = (t) => {
	const [width, height] = [250, 72];
	const { fill, png: write } = canvas(width, height, t.raised);
	const outlined = (x, y, w, h, r, paint, edge) => {
		fill(box(x, y, w, h, r), edge);
		fill(box(x + 1.5, y + 1.5, w - 3, h - 3, r - 1.5), paint);
	};
	fill(box(0, 0, width, 22, 0), across(t.ramp, width));
	fill(box(96, 9, 58, 4, 2), t.titleInk);
	for (const x of [198, 216, 234]) fill(disc(x, 11, 6), t.titleButtonHover);

	outlined(12, 33, 62, 28, 7, t.control, t.edge);
	fill(box(27, 45, 32, 4, 2), t.ink);
	outlined(82, 33, 62, 28, 7, t.gold, t.mark);
	fill(box(97, 45, 32, 4, 2), t.goldInk);
	outlined(156, 37, 20, 20, 5, t.gold, t.mark);
	fill(line([[161, 47.5], [165, 51.5], [171.5, 43]], 2.6), t.goldInk); // prettier-ignore
	fill(disc(193, 47, 10), t.mark);
	fill(disc(193, 47, 8.5), t.gold);
	fill(disc(193, 47, 3.8), t.goldInk);
	outlined(210, 37, 32, 20, 10, t.gold, t.mark);
	fill(disc(232, 47, 7), t.mode === 'dark' ? t.goldInk : t.knob);
	return write();
};

// The left end of the panel: the horizon, the menu button, the open window's item and two launchers
const desktop = (t) => {
	const [width, height] = [250, 60];
	const { fill, png: write } = canvas(width, height, t.panelBase);
	fill(box(0, 0, width, 2, 0), across(HORIZON, width));
	fill(ring(32, 31, 16, 3), t.ink);
	fill(disc(32, 31, 7.5), t.gold);
	fill(box(62, 12, 1.5, 38, 0), t.panelLine);

	fill(box(76, 7, 50, 48, 8), t.activeHover);
	fill(box(84, 52, 34, 3, 1.5), t.gold);
	// A folder, in the colours of the Afterglow icons
	fill(box(85, 15, 16, 12, 3), '#e5a24e');
	fill(box(85, 19, 32, 25, 3), '#e5a24e');
	fill(box(85, 23, 32, 21, 3), '#ffc980');

	// A window with a title bar
	fill(box(141, 14, 34, 31, 5), t.edge);
	fill(box(142.5, 15.5, 31, 28, 3.5), t.window);
	fill(box(142.5, 15.5, 31, 8, 3.5), (x) => across(t.ramp, 31)(x - 142.5));
	fill(box(147, 29, 21, 3, 1.5), t.muted);
	fill(box(147, 35, 13, 3, 1.5), t.muted);

	// A terminal
	fill(box(191, 14, 34, 31, 5), t.select);
	fill(line([[198, 23], [204, 29], [198, 35]], 3), t.selectInk); // prettier-ignore
	fill(box(207, 34, 11, 3, 1.5), t.selectInk);
	return write();
};

// Cinnamon looks for each picture beside the part of the theme that it shows
export const thumbnails = (t) => ({
	'cinnamon/thumbnail.png': desktop(t),
	'gtk-3.0/thumbnail.png': applications(t),
});
