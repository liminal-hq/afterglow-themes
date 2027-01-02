// Generate the detailed Afterglow desktop wallpapers: six dense scenes in every palette, dusk and day
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
	DAY_SUN,
	HEIGHT,
	MODES,
	SKY_BANDS,
	WALLPAPER_PALETTES,
	WIDTH,
	sceneColours,
} from './build-wallpapers.mjs';
import { mix } from './colour.mjs';
import { brand, deep, neutrals } from './palette.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
export const detailedDir = join(root, 'assets', 'wallpapers-detailed');

// ---------------------------------------------------------------------------------------------
// Seeded randomness and noise, so every build draws the same scene

const randomFrom = (seed) => {
	let a = seed;
	return () => {
		a = (a + 0x6d2b79f5) | 0;
		let t = Math.imul(a ^ (a >>> 15), 1 | a);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
};

// Gradient noise in two dimensions, about -1 to 1
const noiseFrom = (seed) => {
	const random = randomFrom(seed);
	const order = Array.from({ length: 256 }, (_, i) => i);
	for (let i = 255; i > 0; i--) {
		const j = Math.floor(random() * (i + 1));
		[order[i], order[j]] = [order[j], order[i]];
	}
	const gradients = Array.from({ length: 256 }, () => {
		const a = random() * Math.PI * 2;
		return [Math.cos(a), Math.sin(a)];
	});
	const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
	return (x, y) => {
		const xi = Math.floor(x);
		const yi = Math.floor(y);
		const fx = x - xi;
		const fy = y - yi;
		const corner = (i, j) => {
			const [gx, gy] = gradients[order[(order[(xi + i) & 255] + yi + j) & 255]];
			return gx * (fx - i) + gy * (fy - j);
		};
		const u = fade(fx);
		const top = corner(0, 0) + (corner(1, 0) - corner(0, 0)) * u;
		const bottom = corner(0, 1) + (corner(1, 1) - corner(0, 1)) * u;
		return (top + (bottom - top) * fade(fy)) * 1.5;
	};
};

const octaves = (noise, x, y, count) => {
	let sum = 0;
	for (let i = 0, size = 1; i < count; i++, size *= 2)
		sum += noise(x * size + i * 17.3, y * size + i * 9.1) / size;
	return sum;
};

// Shapes do not depend on the palette, so the slow ones are worked out once and kept
const kept = new Map();
const once = (key, make) => {
	if (!kept.has(key)) kept.set(key, make());
	return kept.get(key);
};

const clamp = (v, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));
const lerp = (a, b, t) => a + (b - a) * t;
const round = (v) => Number(v.toFixed(3));

// ---------------------------------------------------------------------------------------------
// Compact paths: whole canvas units, relative to the point before

const pair = (x, y) => `${x}${y < 0 ? '' : ' '}${y}`;

const polyline = (points, close = '') => {
	let [px, py] = points[0].map(Math.round);
	let d = `M${pair(px, py)}l`;
	let first = true;
	for (const point of points.slice(1)) {
		const [x, y] = point.map(Math.round);
		if (x === px && y === py) continue;
		const step = pair(x - px, y - py);
		d += first || step.startsWith('-') ? step : ` ${step}`;
		first = false;
		[px, py] = [x, y];
	}
	return first ? '' : d + close;
};

// A curve through the midpoints of a line, with its points as the controls
const curve = (points, closed = false) => {
	if (points.length < 3) return polyline(points);
	const middle = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
	const n = points.length;
	const start = closed ? middle(points[n - 1], points[0]) : points[0];
	let [px, py] = start.map(Math.round);
	let d = `M${pair(px, py)}q`;
	const last = closed ? n : n - 1;
	for (let i = closed ? 0 : 1; i < last; i++) {
		const control = points[i].map(Math.round);
		const end = (
			!closed && i === last - 1 ? points[n - 1] : middle(points[i], points[(i + 1) % n])
		).map(Math.round);
		const step = `${pair(control[0] - px, control[1] - py)} ${pair(end[0] - px, end[1] - py)}`;
		d += d.endsWith('q') || step.startsWith('-') ? step : ` ${step}`;
		[px, py] = end;
	}
	return d.replaceAll(' -', '-') + (closed ? 'z' : '');
};

// A disc without the part below `cut`, which the next row of scales covers
const scale = (x, y, r, cut) => {
	const drop = Math.min(cut, r * 0.9);
	const half = Math.round(Math.sqrt(r * r - drop * drop));
	const size = Math.round(r);
	return `M${pair(Math.round(x) - half, Math.round(y + drop))}a${size} ${size} 0 1 1 ${2 * half} 0z`;
};

const disc = (x, y, r) => {
	const [cx, cy, cr] = [x, y, r].map(Math.round);
	return `M${pair(cx - cr, cy)}a${cr} ${cr} 0 1 0 ${2 * cr} 0a${cr} ${cr} 0 1 0 ${-2 * cr} 0z`;
};

// Collects path data by colour, so thousands of small shapes become a few elements
const bins = () => {
	const all = new Map();
	return {
		put: (key, d) => all.set(key, (all.get(key) ?? '') + d),
		each: (draw) => [...all.entries()].sort(([a], [b]) => (a < b ? -1 : 1)).forEach(draw),
	};
};

// ---------------------------------------------------------------------------------------------
// Colour

// The palette roles of a scene. `layer(t)` is the land from the hazy distance (0) to the
// foreground (1), `rim(t)` is its edge where the light catches it, and `hue(t)` runs through the
// glow hues from the sun outwards.
export const detailedColours = (palette, mode) => {
	const sky = sceneColours(palette, mode);
	const roles = WALLPAPER_PALETTES[palette][mode];
	const N = neutrals[roles.neutral];
	const dark = mode === 'dark';
	const hues = roles.glow.map((name) => (dark ? brand : deep)[name]);
	if (!dark) hues.push(deep[roles.hills]);
	const through = (stops) => (t) => {
		const at = clamp(t) * (stops.length - 1);
		const i = Math.min(Math.floor(at), stops.length - 2);
		return mix(stops[i], stops[i + 1], at - i);
	};
	const hue = hues.length === 1 ? () => hues[0] : through(hues);
	const land = dark
		? [mix(mix(N[700], hues.at(-1), 0.2), hues[0], 0.08), mix(N[800], hues.at(-1), 0.08), N[900]]
		: [0.1, 0.27, 0.5].map((t) => mix(N[900], deep[roles.hills], t));
	const layer = through(land);
	const sun = brand[roles.sun];
	return {
		...sky,
		dark,
		base: N[900],
		hue,
		layer,
		sun,
		rim: (t) => (dark ? mix(layer(t), hue(0), lerp(0.42, 0.14, t)) : mix(layer(t), N[900], 0.55)),
		// Lit windows and lamps at dusk; by day the same windows are glass that catches the sky
		lights: dark
			? [sun, hue(0), mix(sun, N[100], 0.55), hue(1)]
			: [N[900], mix(N[900], brand[roles.sky], 0.3), mix(N[900], sun, 0.35), N[900]],
	};
};

// ---------------------------------------------------------------------------------------------
// The sky shared by the landscape scenes

// The low sun at dusk stands right of the calm centre and inside the 4:3 crop
const DUSK_X = 3200;

const sky = (c, add, { horizon, r = 104 }) => {
	const sun = c.dark ? { cx: DUSK_X, cy: horizon, r } : DAY_SUN;
	const [rx, ry] = c.dark ? [3900, 1500] : [3400, 2100];
	add('<defs>');
	add('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">', 2);
	c.sky.forEach((colour, i) => {
		const middle = (SKY_BANDS[i] + SKY_BANDS[i + 1]) / 2 / HEIGHT;
		add(`<stop offset="${round(i === 0 ? 0 : middle)}" stop-color="${colour}"/>`, 3);
	});
	add('</linearGradient>', 2);
	add('<radialGradient id="glow">', 2);
	const stop = (offset, colour, alpha) =>
		add(`<stop offset="${offset}" stop-color="${colour}" stop-opacity="${alpha}"/>`, 3);
	if (c.dark) {
		add(`<stop offset="0" stop-color="${c.centre}"/>`, 3);
		c.bands.forEach((colour, k) => stop(round(c.mids[k]), colour, round(1 - c.mids[k] ** 3)));
		stop(1, c.bands.at(-1), 0);
	} else {
		stop(0, c.centre.fill, c.centre.alpha);
		c.wash.forEach(({ fill, alpha }, k) => stop(round(c.mids[k]), fill, alpha));
		stop(1, c.wash.at(-1).fill, 0);
	}
	add('</radialGradient>', 2);
	add('<radialGradient id="halo">', 2);
	stop(0, c.sunDisc, 0.7);
	stop(0.45, c.sunDisc, 0.28);
	stop(1, c.sunDisc, 0);
	add('</radialGradient>', 2);
	add('</defs>');
	add(`<rect width="${WIDTH}" height="${HEIGHT}" fill="url(#sky)"/>`);
	add(`<ellipse cx="${sun.cx}" cy="${sun.cy}" rx="${rx}" ry="${ry}" fill="url(#glow)"/>`);
	return sun;
};

const sunDisc = (c, add, sun) => {
	add('<!-- The sun -->');
	add(`<circle cx="${sun.cx}" cy="${sun.cy}" r="${round(sun.r * 2.8)}" fill="url(#halo)"/>`);
	add(`<circle cx="${sun.cx}" cy="${sun.cy}" r="${sun.r}" fill="${c.sunDisc}"/>`);
};

// A dense star field for dusk, thicker along a slanting river of faint ones
const stars = (c, add, seed, floor) => {
	if (!c.dark) return;
	const random = randomFrom(seed);
	const sizes = bins();
	for (let i = 0; i < 1500; i++) {
		const river = i % 5 < 3;
		const x = random() * WIDTH;
		const spread = (random() + random() + random() - 1.5) * 420;
		const y = river ? 900 - x * 0.27 + spread : random() ** 1.4 * floor;
		if (y < 0 || y > floor || random() < (y / floor) ** 2) continue;
		// The glow drowns the stars near the sun
		if (Math.hypot((x - DUSK_X) / 1500, (y - floor) / 900) < 0.8) continue;
		const size = river ? 0 : random() < 0.72 ? 1 : random() < 0.8 ? 2 : 3;
		sizes.put(size, `M${pair(Math.round(x), Math.round(y))}h0`);
	}
	add('<!-- Stars -->');
	add(`<g fill="none" stroke="${c.star}" stroke-linecap="round">`);
	sizes.each(([size, d]) =>
		add(
			`<path d="${d}" stroke-width="${[2.5, 3.5, 5.5, 8][size]}" stroke-opacity="${[0.3, 0.42, 0.6, 0.8][size]}"/>`,
			2,
		),
	);
	add('</g>');
};

// Long flat clouds: stacks of round-ended bars, widest in the middle
const clouds = (c, add, seed, [top, bottom], count) => {
	const random = randomFrom(seed);
	const tones = bins();
	for (let i = 0; i < count; i++) {
		const y = lerp(top, bottom, (i + random()) / count);
		const x = random() * WIDTH;
		const width = lerp(260, 900, random());
		const rows = 3 + Math.floor(random() * 4);
		for (let k = 0; k < rows; k++) {
			const half =
				(width / 2) * Math.sin(((k + 0.8) / (rows + 0.6)) * Math.PI) * lerp(0.7, 1, random());
			const shift = (random() - 0.5) * width * 0.3;
			tones.put(
				k % 3,
				`M${pair(Math.round(x - half + shift), Math.round(y + k * 17))}h${Math.round(half * 2)}`,
			);
		}
	}
	add('<!-- Clouds -->');
	add('<g fill="none" stroke-width="9" stroke-linecap="round">');
	tones.each(([k, d]) =>
		add(
			`<path d="${d}" stroke="${c.dark ? c.hue(k / 2) : c.base}" stroke-opacity="${c.dark ? 0.13 : 0.5 - k * 0.1}"/>`,
			2,
		),
	);
	add('</g>');
};

// ---------------------------------------------------------------------------------------------
// The scenes. Each draws itself with the colours `c` through `add`.

const WATERLINE = 1690;

const skyline = (c, add) => {
	const random = randomFrom(41);
	const sun = sky(c, add, { horizon: 1470, r: 130 });
	stars(c, add, 7, 1150);
	clouds(c, add, 12, [420, 1180], 11);
	sunDisc(c, add, sun);

	// Two downtowns rise out of a lower city
	const rise = (x) =>
		Math.exp(-(((x - 1180) / 560) ** 2)) + 0.72 * Math.exp(-(((x - 2560) / 330) ** 2));
	const rows = [
		{ t: 0.1, wide: [34, 78], low: 150, high: 560, cell: [11, 15], glass: [5, 5], lit: 0.24 },
		{ t: 0.34, wide: [52, 120], low: 120, high: 640, cell: [14, 19], glass: [7, 7], lit: 0.34 },
		{ t: 0.6, wide: [74, 160], low: 90, high: 520, cell: [15, 20], glass: [7, 8], lit: 0.4 },
		{ t: 0.85, wide: [90, 210], low: 60, high: 250, cell: [18, 24], glass: [9, 10], lit: 0.42 },
	];
	const reflections = bins();
	rows.forEach(({ t, wide, low, high, cell, glass, lit }, row) => {
		let walls = '';
		let edges = '';
		let masts = '';
		const windows = bins();
		const beacons = [];
		for (let x = -40 - row * 13; x < WIDTH + 40;) {
			const w = Math.round(lerp(...wide, random()));
			const tall = rise(x + w / 2) * lerp(0.45, 1, random());
			const h = Math.round(low * lerp(0.6, 1.3, random()) + high * tall);
			const top = WATERLINE - h;
			const box = (bx, by, bw) => {
				walls += `M${bx} ${WATERLINE}V${by}h${bw}V${WATERLINE}z`;
				// The side that faces the sun catches its light
				edges += `M${bx + bw - 1} ${by}V${WATERLINE}M${bx} ${by}h${bw}`;
			};
			box(x, top, w);
			const kind = random();
			let crown = top;
			let inset = 0;
			if (h > 260 && kind < 0.45) {
				// Setbacks
				for (let k = 0; k < 3; k++) {
					inset += Math.round(w * 0.13);
					crown -= Math.round(h * lerp(0.05, 0.1, random()));
					box(x + inset, crown, w - 2 * inset);
				}
				if (random() < 0.7) {
					const tip = crown - Math.round(h * 0.22);
					masts += `M${x + Math.round(w / 2)} ${crown}V${tip}`;
					beacons.push([x + Math.round(w / 2), tip]);
				}
			} else if (h > 220 && kind < 0.65) {
				// A slanted crown
				walls += `M${x} ${top + 1}l${w} ${-Math.round(w * 0.7)}v${Math.round(w * 0.7)}z`;
			} else if (kind < 0.82) {
				// Plant rooms and aerials
				const bw = Math.round(w * 0.35);
				walls += `M${x + Math.round(w * 0.2)} ${top + 1}v-${10 + row * 4}h${bw}v${10 + row * 4}z`;
				for (let k = 0; k < 3; k++)
					masts += `M${x + Math.round(w * lerp(0.1, 0.9, random()))} ${top}v-${Math.round(lerp(14, 52, random()))}`;
			} else if (row > 1) {
				// A water tank on legs
				const tx = x + Math.round(w * 0.5);
				walls += `M${tx - 17} ${top - 20}v-34l17-14l17 14v34z`;
				masts += `M${tx - 12} ${top}v-22M${tx + 12} ${top}v-22`;
			}
			const busy = lit * lerp(0.35, 1.7, random());
			const tint = Math.floor(random() ** 1.6 * 4);
			const [cw, ch] = cell;
			const columns = Math.floor((w - 8) / cw);
			const left = x + Math.round((w - columns * cw + cw - glass[0]) / 2);
			for (let y = top + ch; y < WATERLINE - 12; y += ch) {
				// Offices light whole stretches of a floor at a time
				let on = random() < busy;
				for (let k = 0; k < columns; k++) {
					if (random() < 0.45) on = random() < busy;
					if (!on) continue;
					const colour = random() < 0.8 ? tint : Math.floor(random() * 4);
					windows.put(colour, `M${left + k * cw} ${y}h${glass[0]}`);
				}
			}
			if (row > 0)
				for (let k = 0; k < 3 + h / 90; k++) {
					const length = Math.round(lerp(0.25, 0.9, random()) * w);
					const y = WATERLINE + 12 + Math.round(random() ** 1.3 * Math.min(h * 0.7, 300));
					reflections.put(tint, `M${x + Math.round(random() * (w - length))} ${y}h${length}`);
				}
			x += w + (random() < 0.25 ? Math.round(random() * 26) : 0);
		}
		add(`<!-- Buildings, row ${row + 1} of ${rows.length} -->`);
		add(`<path d="${masts}" fill="none" stroke="${c.layer(t)}" stroke-width="${3 + row}"/>`);
		add(`<path d="${walls}" fill="${c.layer(t)}"/>`);
		add(
			`<path d="${edges}" fill="none" stroke="${c.rim(t)}" stroke-width="2" stroke-opacity=".7"/>`,
		);
		windows.each(([k, d]) =>
			add(
				`<path d="${d}" fill="none" stroke="${c.lights[k]}" stroke-width="${glass[1]}" stroke-opacity="${round((c.dark ? 0.4 : 0.5) + row * 0.13)}"/>`,
			),
		);
		if (c.dark && beacons.length)
			add(
				`<path d="${beacons.map(([x, y]) => `M${x} ${y}h0`).join('')}" fill="none" stroke="${brand.red}" stroke-width="${7 + row * 2}" stroke-linecap="round"/>`,
			);
		// Haze between the rows
		if (row < 3) {
			if (row === 0) {
				add('<defs>');
				add('<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1">', 2);
				add(`<stop offset="0" stop-color="${c.rim(0)}" stop-opacity="0"/>`, 3);
				add(`<stop offset="1" stop-color="${c.rim(0)}" stop-opacity=".2"/>`, 3);
				add('</linearGradient>', 2);
				add('</defs>');
			}
			add(`<rect y="1150" width="${WIDTH}" height="${WATERLINE - 1150}" fill="url(#haze)"/>`);
		}
	});

	add('<!-- The river, with the lights broken up across it -->');
	add(
		`<rect y="${WATERLINE}" width="${WIDTH}" height="${HEIGHT - WATERLINE}" fill="${c.layer(0.62)}"/>`,
	);
	let ripples = '';
	for (let i = 0; i < 900; i++) {
		const depth = random() ** 1.2;
		ripples += `M${Math.round(random() * WIDTH)} ${Math.round(WATERLINE + 6 + depth * 380)}h${Math.round(lerp(20, 130, random()) * (0.5 + depth))}`;
	}
	add(
		`<path d="${ripples}" fill="none" stroke="${c.rim(0.5)}" stroke-width="3" stroke-opacity=".45"/>`,
	);
	reflections.each(([k, d]) =>
		add(
			`<path d="${d}" fill="none" stroke="${c.lights[k]}" stroke-width="5" stroke-opacity=".38"/>`,
		),
	);

	// The near bank: a promenade with trees, a railing and lamps
	let leaves = '';
	let posts = '';
	let lamps = '';
	for (let x = -30; x < WIDTH + 60; x += lerp(46, 120, random())) {
		const size = lerp(26, 62, random());
		for (let k = 0; k < 6; k++)
			leaves += disc(
				x + (random() - 0.5) * size * 1.7,
				2030 - size * lerp(0.1, 1.3, random()),
				size * lerp(0.35, 0.6, random()),
			);
	}
	for (let x = 0; x <= WIDTH; x += 24) posts += `M${x} 2052v-26`;
	for (let x = 90; x < WIDTH; x += 240) {
		posts += `M${x} 2050v-150`;
		lamps += `M${x} 1896h0`;
	}
	add('<!-- The near bank -->');
	add(`<path d="${leaves}" fill="${c.layer(0.92)}"/>`);
	add(`<path d="${posts}M0 2026H${WIDTH}" fill="none" stroke="${c.layer(1)}" stroke-width="6"/>`);
	add(
		`<path d="${lamps}" fill="none" stroke="${c.lights[2]}" stroke-width="44" stroke-linecap="round" stroke-opacity=".2"/>`,
	);
	add(
		`<path d="${lamps}" fill="none" stroke="${c.lights[2]}" stroke-width="16" stroke-linecap="round"/>`,
	);
	add(`<rect y="2048" width="${WIDTH}" height="112" fill="${c.layer(1)}"/>`);
};

const pines = (c, add) => {
	const random = randomFrom(97);
	const noise = noiseFrom(12);
	const sun = sky(c, add, { horizon: 1120, r: 120 });
	stars(c, add, 23, 1000);
	clouds(c, add, 31, [300, 900], 9);
	sunDisc(c, add, sun);

	// One fir as an outline: boughs that droop and widen towards the ground
	const fir = (x, ground, h) => {
		const tiers = clamp(Math.round(h / 17), 5, 21);
		const girth = h * lerp(0.15, 0.21, random());
		const left = [];
		const right = [];
		for (let i = 1; i <= tiers; i++) {
			const s = i / tiers;
			const y = ground - h + h * 0.95 * s;
			for (const [side, list] of [
				[-1, left],
				[1, right],
			]) {
				const reach = girth * s ** 0.85 * lerp(0.72, 1.15, random());
				list.push([x + side * reach, y + h * 0.018 * random()]);
				list.push([x + side * reach * 0.42, y - h * 0.012]);
			}
		}
		return polyline([[x, ground - h], ...right, [x, ground + 6], ...left.reverse()], 'z');
	};

	const ridges = [
		{ y: 1130, swell: 190, h: [34, 62], gap: 17 },
		{ y: 1230, swell: 170, h: [50, 92], gap: 23 },
		{ y: 1350, swell: 150, h: [74, 140], gap: 33 },
		{ y: 1490, swell: 130, h: [110, 200], gap: 46 },
		{ y: 1660, swell: 110, h: [150, 290], gap: 50 },
		{ y: 1860, swell: 80, h: [190, 400], gap: 58 },
		{ y: 2090, swell: 40, h: [240, 640], gap: 74 },
	];
	add('<defs>');
	add('<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">', 2);
	add(`<stop offset="0" stop-color="${c.rim(0)}" stop-opacity="0"/>`, 3);
	add(`<stop offset=".6" stop-color="${c.rim(0)}" stop-opacity=".3"/>`, 3);
	add(`<stop offset="1" stop-color="${c.rim(0)}" stop-opacity="0"/>`, 3);
	add('</linearGradient>', 2);
	add('</defs>');
	ridges.forEach(({ y, swell, h, gap }, i) => {
		const t = i / (ridges.length - 1);
		const ground = (x) => y + swell * octaves(noise, x / 1300 + i * 5.7, i * 3.1, 3);
		const slope = [];
		for (let x = 0; x <= WIDTH; x += 60) slope.push([x, ground(x)]);
		let trees = '';
		let light = '';
		for (let x = -20; x < WIDTH + 40; x += gap * lerp(0.45, 1.3, random())) {
			// The nearest trees stand tall at the sides and leave the middle open
			const side = clamp(Math.abs(x - WIDTH / 2) / (WIDTH / 2));
			const open = i < 5 ? 1 : lerp(0.42, 1, side ** 2.2);
			const height = lerp(...h, random() ** 1.5) * open;
			trees += fir(x, ground(x) + 8, height);
			// A few strokes of light down the side that faces the sun
			for (let k = 2; k < height / 26; k++) {
				const s = k / (height / 26);
				const reach = height * 0.15 * s;
				light += `M${Math.round(x + reach * 0.35)} ${Math.round(ground(x) + 8 - height * (1 - s * 0.93))}l${Math.round(reach * 0.5)} ${Math.round(reach * 0.22)}`;
			}
		}
		add(`<!-- Ridge ${i + 1} of ${ridges.length} -->`);
		add(
			`<path d="${trees}${polyline(slope)}V${HEIGHT}H0z" fill="${c.layer(t)}" fill-rule="nonzero"/>`,
		);
		add(
			`<path d="${light}" fill="none" stroke="${c.rim(t)}" stroke-width="${round(1.5 + t * 2)}" stroke-linecap="round" stroke-opacity=".6"/>`,
		);
		if (i === 3) {
			// A fire lookout above the trees
			const [x, g] = [860, ground(860) - 60];
			const at = (dx, dy) => pair(Math.round(x + dx), Math.round(g + dy));
			add('<!-- The fire lookout -->');
			add(
				`<path d="M${at(-44, 90)}L${at(-26, -190)}M${at(44, 90)}L${at(26, -190)}M${at(-40, 20)}L${at(32, -80)}M${at(40, 20)}L${at(-32, -80)}M${at(-34, -80)}L${at(27, -180)}M${at(34, -80)}L${at(-27, -180)}M${at(-60, -190)}h120M${at(-60, -212)}h120M${at(0, -290)}v-46" fill="none" stroke="${c.layer(0.75)}" stroke-width="6"/>`,
			);
			add(
				`<path d="M${at(-40, -190)}v-62h80v62zM${at(-58, -250)}l58-42l58 42z" fill="${c.layer(0.75)}"/>`,
			);
			add(
				`<path d="M${at(-31, -226)}h16m7 0h16m7 0h16" fill="none" stroke="${c.lights[0]}" stroke-width="26"/>`,
			);
		}
		if (i < 5) add(`<path d="${polyline(slope)}V${y + swell + 60}H0z" fill="url(#mist)"/>`);
	});
	let birds = '';
	for (let i = 0; i < 26; i++) {
		const x = Math.round(2250 + i * 19 + random() * 90);
		const y = Math.round(760 - Math.abs(i - 11) * -9 + random() * 50);
		const s = Math.round(lerp(8, 15, random()));
		birds += `M${x - s} ${y - 4}q${Math.round(s / 2)}-${Math.round(s / 2)} ${s} 4q${Math.round(s / 2)}-${Math.round(s * 0.8)} ${s}-4`;
	}
	add('<!-- Birds -->');
	add(
		`<path d="${birds}" fill="none" stroke="${c.layer(c.dark ? 1 : 0.9)}" stroke-width="3.5" stroke-linecap="round"/>`,
	);
};

const peaks = (c, add) => {
	const noise = noiseFrom(58);
	const sun = sky(c, add, { horizon: 980, r: 120 });
	stars(c, add, 51, 950);
	sunDisc(c, add, sun);

	// A landscape cut into slices from far to near, each a sheet that hides the ones behind it
	const slices = 100;
	const step = 16;
	const height = (x, z) => {
		const ridge = (f, o) =>
			(1 - Math.min(1, Math.abs(noise(x * f + o, z * f + o * 0.7)) * 1.7)) ** 2;
		const mountain = ridge(0.42, 3) * 0.95 + ridge(0.95, 11) * 0.42 + ridge(2.1, 29) * 0.17;
		const far = clamp((z - 2.1) / 3.2);
		return mountain * (0.1 + far ** 1.3 * 1.05) + octaves(noise, x * 4.6, z * 4.6, 2) * 0.05;
	};
	for (let i = 0; i < slices; i++) {
		const s = i / (slices - 1);
		const z = 1 / lerp(1 / 6.4, 1 / 1.05, s ** 1.55);
		const scale = 1580 / z;
		const line = [];
		const snow = [];
		let run = [];
		for (let x = 0; x <= WIDTH; x += step) {
			const h = height((x - WIDTH / 2) / scale + 4.2, z);
			const point = [x, 1010 + (0.72 - h * 1.28) * scale];
			line.push(point);
			if (h > 0.66 && z > 3) run.push(point);
			else {
				if (run.length > 1) snow.push(run);
				run = [];
			}
		}
		if (run.length > 1) snow.push(run);
		add(
			`<path d="${polyline(line)}V${HEIGHT}H0z" fill="${c.layer(s ** 0.8)}" stroke="${c.rim(s * 0.9)}" stroke-width="${round(lerp(2, 3.5, s))}"/>`,
		);
		if (snow.length)
			add(
				`<path d="${snow.map((points) => polyline(points)).join('')}" fill="none" stroke="${c.dark ? mix(c.sunDisc, c.star, 0.4) : c.base}" stroke-width="4" stroke-opacity="${round(lerp(0.75, 0.4, s))}"/>`,
			);
	}
};

const tide = (c, add) => {
	const sun = sky(c, add, { horizon: 800, r: 190 });
	stars(c, add, 77, 760);
	clouds(c, add, 64, [120, 740], 17);
	sunDisc(c, add, sun);

	// Rows of wave scales that grow towards the shore, each row over the one behind it
	add('<!-- The sea -->');
	add(`<rect y="800" width="${WIDTH}" height="1360" fill="${c.layer(0.1)}"/>`);
	const random = randomFrom(5);
	const last = HEIGHT + 260;
	for (let y = 812, row = 0; y < last; row++) {
		const s = clamp((y - 812) / (HEIGHT - 812));
		const r = lerp(17, 150, s ** 0.9);
		const rings = r < 24 ? 3 : r < 60 ? 4 : 6;
		const tones = bins();
		const offset = row % 2 ? r : 0;
		for (
			let x = WIDTH / 2 - Math.ceil(WIDTH / 2 / (2 * r) + 1) * 2 * r + offset;
			x < WIDTH + r;
			x += 2 * r
		) {
			// The sun lays a broken path of light down the water
			const path = Math.exp(-(((x - sun.cx) / (190 + s * 520)) ** 2)) * (1 - s * 0.55);
			const glint = clamp(Math.round((path + (random() - 0.5) * 0.3) * 5), 0, 5);
			for (let k = 0; k < rings; k++)
				tones.put(
					k * 10 + glint,
					scale(x, y + r * 0.62, r * (1 - k / rings) + (k ? 0 : 1), r * 0.24),
				);
		}
		tones.each(([key, d]) => {
			const k = Math.floor(key / 10);
			const light = (key % 10) / 5;
			const body = c.layer(0.12 + s * 0.84);
			const lifted = mix(
				body,
				c.dark ? c.hue(0.1 + s * 0.3) : c.base,
				light * (c.dark ? 0.42 : 0.5),
			);
			const line = mix(lifted, c.dark ? c.hue(s) : c.base, c.dark ? 0.24 - s * 0.08 : 0.45);
			add(`<path d="${d}" fill="${k % 2 ? lifted : line}"/>`);
		});
		y += r * 0.56;
	}
};

const contours = (c, add) => {
	const noise = noiseFrom(204);
	const cell = 30;
	const columns = WIDTH / cell + 5;
	const rows = HEIGHT / cell + 5;
	const summit = { x: 3050, y: 640 };
	const at = (i, j) => [(i - 2) * cell, (j - 2) * cell];
	const field = once('field', () =>
		Array.from({ length: rows }, (_, j) =>
			Array.from({ length: columns }, (_, i) => {
				// A low border outside the canvas closes every contour
				if (i === 0 || j === 0 || i === columns - 1 || j === rows - 1) return -9;
				const [x, y] = at(i, j);
				const warp = noise(x / 900 + 40, y / 900) * 260;
				const hill = Math.exp(-((Math.hypot(x - summit.x, y - summit.y) / 760) ** 2));
				return octaves(noise, (x + warp) / 980, (y - warp) / 980, 4) * 0.62 + hill * 0.75;
			}),
		),
	);
	const all = field.flatMap((row, j) => row.map((v, i) => [v, ...at(i, j)]));
	const [, px, py] = all.reduce((a, b) => (b[0] > a[0] ? b : a));
	const peak = { x: px, y: py };
	// Marching squares: the crossings on cell edges, joined into closed loops
	const loops = (level) => {
		const next = new Map();
		const where = new Map();
		const crossing = (i, j, across) => {
			const key = `${i},${j},${across}`;
			if (!where.has(key)) {
				const a = Math.max(field[j][i], -2);
				const b = Math.max(across ? field[j][i + 1] : field[j + 1][i], -2);
				const t = (level - a) / (b - a);
				const [x, y] = at(i, j);
				where.set(key, across ? [x + cell * t, y] : [x, y + cell * t]);
			}
			return key;
		};
		for (let j = 0; j < rows - 1; j++)
			for (let i = 0; i < columns - 1; i++) {
				const high = [field[j][i], field[j][i + 1], field[j + 1][i + 1], field[j + 1][i]].map(
					(v) => v > level,
				);
				const edge = [
					() => crossing(i, j, true),
					() => crossing(i + 1, j, false),
					() => crossing(i, j + 1, true),
					() => crossing(i, j, false),
				];
				// Walk each cell with the high ground on the right, so segments chain end to end
				for (let k = 0; k < 4; k++) {
					if (high[k] || !high[(k + 1) % 4]) continue;
					let m = (k + 1) % 4;
					while (high[(m + 1) % 4]) m = (m + 1) % 4;
					next.set(edge[k](), edge[m]());
				}
			}
		const found = [];
		while (next.size) {
			const [start] = next.keys();
			const loop = [];
			for (let key = start; next.has(key);) {
				loop.push(where.get(key));
				const following = next.get(key);
				next.delete(key);
				key = following;
			}
			if (loop.length > 5) found.push(loop);
		}
		return found;
	};

	add(`<rect width="${WIDTH}" height="${HEIGHT}" fill="${c.layer(1)}"/>`);
	const levels = 34;
	for (let i = 0; i < levels; i++) {
		const t = i / (levels - 1);
		const d = once(`contour ${i}`, () =>
			loops(lerp(-0.72, 1.16, t))
				.map((loop) => curve(loop, true))
				.join(''),
		);
		if (!d) continue;
		const index = i % 5 === 0;
		const ground = c.dark
			? mix(c.base, c.hue(1 - t), 0.02 + t ** 1.5 * 0.26)
			: mix(c.layer(0.85 - t * 0.85), c.hue(1 - t), 0.05);
		const line = c.dark
			? mix(ground, c.hue(1 - t), index ? 0.5 : 0.25)
			: mix(ground, c.hue(1 - t), index ? 0.5 : 0.24);
		add(
			`<path d="${d}" fill="${ground}" fill-rule="evenodd" stroke="${line}" stroke-width="${index ? 5 : 2.5}"/>`,
		);
	}

	add('<!-- The survey grid, the trail and the summits -->');
	let grid = '';
	for (let x = 240; x < WIDTH; x += 240)
		for (let y = 120; y < HEIGHT; y += 240) grid += `M${x - 9} ${y}h18m-9-9v18`;
	const ink = c.dark ? c.star : c.hue(1);
	add(`<path d="${grid}" fill="none" stroke="${ink}" stroke-width="2" stroke-opacity=".3"/>`);
	const height = (x, y) => field[Math.round(y / cell) + 2][Math.round(x / cell) + 2];
	// The trail climbs to the summit from the lower left, bending around the steepest ground
	const trail = [];
	let heading = -0.5;
	for (let x = 180, y = 1960; Math.hypot(x - peak.x, y - peak.y) > 90 && trail.length < 200;) {
		trail.push([x, y]);
		const left = Math.hypot(x - peak.x, y - peak.y);
		const aim = Math.atan2(peak.y - y, peak.x - x);
		// Close to the summit it heads straight up
		const swing = clamp(left / 700, 0.05);
		const cost = (a) => {
			const way = aim + a * swing;
			const [nx, ny] = [x + Math.cos(way) * 70, y + Math.sin(way) * 70];
			if (nx < 30 || nx > WIDTH - 30 || ny < 30 || ny > HEIGHT - 30) return 9;
			return (
				Math.abs(height(nx, ny) - height(x, y)) +
				Math.abs(a) * 0.03 +
				Math.abs(way - heading) * 0.09
			);
		};
		const turns = [-1.2, -0.8, -0.4, 0, 0.4, 0.8, 1.2];
		heading = aim + swing * turns.reduce((a, b) => (cost(b) < cost(a) ? b : a));
		x += Math.cos(heading) * 48;
		y += Math.sin(heading) * 48;
	}
	trail.push([peak.x, peak.y]);
	add(
		`<path d="${curve(trail)}" fill="none" stroke="${c.dark ? c.sun : c.hue(0)}" stroke-width="7" stroke-dasharray="20 16" stroke-linecap="round" stroke-opacity=".8"/>`,
	);
	let marks = '';
	for (let j = 4; j < rows - 4; j++)
		for (let i = 4; i < columns - 4; i++) {
			let top = field[j][i] > 0.25;
			for (let b = -6; top && b <= 6; b++)
				for (let a = -6; a <= 6; a++) if (field[j + b]?.[i + a] > field[j][i]) top = false;
			if (!top) continue;
			const [x, y] = at(i, j);
			marks += `M${x} ${y - 20}l18 31h-36z`;
		}
	add(`<path d="${marks}" fill="${c.dark ? c.sunDisc : c.hue(0)}"/>`);
};

const currents = (c, add) => {
	const noise = noiseFrom(33);
	const random = randomFrom(8);
	const sun = sky(c, add, { horizon: 560, r: 150 });
	// The eddies, the first one around the sun
	const eddies = [
		[sun.cx, sun.cy, 620, 1.9],
		[760, 560, 430, -1.5],
		[1850, 1290, 520, 1.3],
		[560, 1650, 360, 1.2],
		[3080, 1700, 430, -1.5],
		[1740, 330, 260, -1],
	];
	const flow = (x, y) => {
		const a = octaves(noise, x / 1500, y / 1500, 2) * 1.5;
		let [u, v] = [Math.cos(a), Math.sin(a) * 0.8];
		for (const [ex, ey, r, spin] of eddies) {
			const [dx, dy] = [x - ex, y - ey];
			const d = Math.hypot(dx, dy) + 1;
			const pull = spin * 2 * Math.exp(-((d / r) ** 2));
			u += (-dy / d) * pull;
			v += (dx / d) * pull;
		}
		const length = Math.hypot(u, v) || 1;
		return [u / length, v / length];
	};
	// Evenly spaced streamlines: a line stops when it comes too close to another
	const gap = 21;
	const near = new Map();
	const key = (x, y) => Math.floor(x / gap) * 1000 + Math.floor(y / gap);
	const crowded = (x, y, own, room) => {
		for (let i = -1; i <= 1; i++)
			for (let j = -1; j <= 1; j++)
				for (const [px, py, line] of near.get(key(x + i * gap, y + j * gap)) ?? [])
					if (line !== own && Math.hypot(px - x, py - y) < room) return true;
		return false;
	};
	const tones = once(`currents ${c.dark}`, () => {
		const tones = bins();
		const trace = (x0, y0, id) => {
			const half = (way) => {
				const points = [];
				let [x, y] = [x0, y0];
				for (let n = 0; n < 90; n++) {
					const [u, v] = flow(x, y);
					x += u * 11 * way;
					y += v * 11 * way;
					if (x < -40 || x > WIDTH + 40 || y < -40 || y > HEIGHT + 40) break;
					if (Math.hypot(x - sun.cx, y - sun.cy) < sun.r + 16 || crowded(x, y, id, gap * 0.62))
						break;
					points.push([x, y]);
				}
				return points;
			};
			const line = [...half(-1).reverse(), [x0, y0], ...half(1)];
			if (line.length < 8) return;
			for (const [x, y] of line) {
				const k = key(x, y);
				if (!near.has(k)) near.set(k, []);
				near.get(k).push([x, y, id]);
			}
			const thin = line.filter((_, i) => i % 4 === 0 || i === line.length - 1);
			const away = clamp(Math.hypot(x0 - sun.cx, y0 - sun.cy) / 3000 + (random() - 0.5) * 0.12);
			tones.put(Math.round(away * 11) * 10 + Math.floor(random() * 3), curve(thin));
		};
		for (let n = 0; n < 26000; n++) {
			const [x, y] = [random() * WIDTH, random() * HEIGHT];
			if (Math.hypot(x - sun.cx, y - sun.cy) < sun.r + 20 || crowded(x, y, -1, gap * 0.95))
				continue;
			trace(x, y, n);
		}
		return tones;
	});
	add('<!-- The currents -->');
	add('<g fill="none" stroke-linecap="round">');
	tones.each(([code, d]) => {
		const away = Math.floor(code / 10) / 11;
		const weight = code % 10;
		const strength = c.dark ? lerp(0.62, 0.2, away ** 0.7) : lerp(0.5, 0.24, away);
		add(
			`<path d="${d}" stroke="${c.hue(away * 1.15)}" stroke-width="${[4, 7, 11][weight]}" stroke-opacity="${round(strength * [1, 0.85, 0.65][weight])}"/>`,
			2,
		);
	});
	add('</g>');
	sunDisc(c, add, sun);
};

export const DETAILED_SCENES = {
	skyline: { summary: 'a city of lit windows across a river', draw: skyline },
	pines: { summary: 'seven misty ridges of firs under a fire lookout', draw: pines },
	peaks: { summary: 'a mountain range cut into fine paper slices', draw: peaks },
	tide: { summary: 'a sea of layered wave scales under a low sun', draw: tide },
	contours: { summary: 'a survey map with a trail to the summit', draw: contours },
	currents: { summary: 'wind drawn as fine lines that eddy around the sun', draw: currents },
};

export const detailedId = (scene, palette, mode) => `afterglow-${scene}-${palette}-${mode}`;

export const detailedIds = () =>
	Object.keys(DETAILED_SCENES).flatMap((scene) =>
		Object.keys(WALLPAPER_PALETTES).flatMap((palette) =>
			MODES.map((mode) => detailedId(scene, palette, mode)),
		),
	);

export const parseDetailedId = (id) => {
	const match = /^afterglow-([a-z]+)-([a-z]+)-(dark|light)$/.exec(id);
	return match && DETAILED_SCENES[match[1]] && WALLPAPER_PALETTES[match[2]]
		? { scene: match[1], palette: match[2], mode: match[3] }
		: null;
};

export const detailedSvg = (id) => {
	const { scene, palette, mode } = parseDetailedId(id);
	const { summary, draw } = DETAILED_SCENES[scene];
	const out = [
		`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDTH} ${HEIGHT}" width="${WIDTH}" height="${HEIGHT}" role="img">`,
		// Inside the element: GNOME and Cinnamon do not open an SVG that starts with a long comment
		`<!--
	Afterglow detailed wallpaper ${id}: ${summary}.
	Generated by scripts/build-detailed-wallpapers.mjs from the shared palette; edit the generator, not this file.

	(c) Copyright 2026 Liminal HQ, Scott Morris
	SPDX-License-Identifier: Apache-2.0 OR MIT
-->`,
		`\t<title>Afterglow ${scene}, ${palette}, ${mode}</title>`,
	];
	draw(detailedColours(palette, mode), (line, depth = 1) =>
		out.push(`${'\t'.repeat(depth)}${line}`),
	);
	out.push('</svg>');
	return `${out.join('\n')}\n`;
};

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	// Start clean so a renamed or removed wallpaper never lingers in the output
	rmSync(detailedDir, { recursive: true, force: true });
	mkdirSync(detailedDir, { recursive: true });
	for (const id of detailedIds()) {
		writeFileSync(join(detailedDir, `${id}.svg`), detailedSvg(id));
		console.log(`wrote assets/wallpapers-detailed/${id}.svg`);
	}
}
