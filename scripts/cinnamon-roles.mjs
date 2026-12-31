// Map the Afterglow palette onto the roles the Cinnamon and GTK stylesheets share
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { mix, toHex, toRgb } from './colour.mjs';
import { brand, deep, neutrals } from './palette.mjs';

// The seven-step ramps of the ReactOS visual style (`desktop/style/agdraw.py`), which a test
// compares with that file so the two desktops cannot drift apart
export const RAMPS = {
	dusk: ['#1f2554', '#2a3164', '#35366a', '#42396c', '#523d6c', '#643f68', '#7a4562'],
	'dusk-light': ['#f6dcc8', '#f3d7cc', '#eed2d1', '#e8cfd7', '#e1ccdc', '#d9c9e0', '#d0c6e2'],
	ember: ['#2b1330', '#4a1838', '#6b213a', '#8c3034', '#a3402c', '#a8472f', '#ab4b3a'],
	'ember-light': ['#f7e3d3', '#f5dacb', '#f2d0c2', '#efc6b8', '#ecbdae', '#e8b4a4', '#e4ab9c'],
	aurora: ['#0e2238', '#0f3a4c', '#0f5559', '#136466', '#26587a', '#3a4a84', '#4b3d86'],
	'aurora-light': ['#dff3ef', '#d6eef0', '#cfe8ef', '#cde0ee', '#d0d8ee', '#d4d1ec', '#d8cbea'],
	graphite: ['#1e2126', '#292c32', '#34373d', '#3f4247', '#48494c', '#504f4e', '#585451'],
	'graphite-light': ['#f2f2f3', '#ebebed', '#e4e4e6', '#dededf', '#d8d7d7', '#d2d0ce', '#ccc8c4'],
	indigo: ['#1a1838', '#242052', '#2e2866', '#3a2f78', '#47388a', '#44469a', '#3d58a6'],
	'indigo-light': ['#ece6fb', '#e8e4fb', '#e3e3fb', '#dde3fa', '#d7e3f8', '#d2e3f6', '#cde2f5'],
};

const alpha = (hex, percent) =>
	`rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(', ')}, ${percent / 100})`;

const indigo = neutrals.indigo;
const paper = neutrals.paper;

// Gold means "on" or "go", violet means "selected" and rose means "careful". `mark` is the gold that
// draws thin shapes (a slider, a progress bar, a focus ring): plain gold is too faint for that on
// paper, so the light theme uses the deep orange.
const duskVariants = {
	'Afterglow-Dusk': {
		label: 'Afterglow Dusk',
		mode: 'dark',
		ramp: RAMPS.dusk,
		titleInk: '#ffffff',
		titleEdge: alpha('#ffffff', 16),
		titleButton: alpha('#ffffff', 13),
		titleButtonHover: alpha('#ffffff', 26),
		titleField: 'rgba(9, 10, 30, 0.34)',
		idle: indigo[800],
		// The unfocused title bar keeps a faint ramp, so losing focus dims the bar and does not switch it off
		idleRamp: RAMPS.dusk.map((step) => mix(indigo[800], step, 0.4)),
		idleInk: '#a3a1b6',
		ink: '#e8e6ef',
		muted: '#b4b2c4',
		dim: '#9a98ae',
		gold: brand.orange,
		goldHover: '#ffbe6b',
		goldInk: '#1a1020',
		goldText: '#ffbe6b',
		mark: brand.orange,
		window: indigo[900],
		side: '#141322',
		raised: indigo[800],
		control: indigo[700],
		controlHover: '#35334e',
		entry: '#0a0a12',
		track: indigo[600],
		thumb: indigo[500],
		knob: indigo[100],
		line: '#282736',
		edge: '#3a384c',
		select: RAMPS.dusk[3],
		selectInk: '#ffffff',
		hover: alpha('#ffffff', 7),
		press: alpha('#ffffff', 13),
		error: '#fb7a90',
		danger: '#b3264a',
		dangerHover: '#c93559',
		success: '#5fd68f',
		warning: brand.yellow,
		link: '#b9a3fb',
		tooltip: indigo[700],
		tooltipInk: indigo[100],
		popup: 'rgba(17, 16, 29, 0.97)',
		popupBase: '#11101d',
		popupEdge: 'rgba(255, 255, 255, 0.13)',
		popupLine: 'rgba(255, 255, 255, 0.09)',
		glow: ['#9a5248', 0.42],
		horizon: [brand.orange, brand.red, brand.purple],
		halo: alpha(brand.orange, 60),
		panel: 'rgba(10, 10, 15, 0.84)',
		panelBase: '#0a0a0f',
		panelLine: 'rgba(255, 255, 255, 0.08)',
		active: alpha(brand.orange, 14),
		activeHover: alpha(brand.orange, 22),
		shadow: 'rgba(0, 0, 0, 0.55)',
	},
	'Afterglow-Dusk-Light': {
		label: 'Afterglow Dusk Light',
		mode: 'light',
		ramp: RAMPS['dusk-light'],
		titleInk: '#1f2554',
		titleEdge: alpha('#ffffff', 65),
		titleButton: 'rgba(31, 37, 84, 0.1)',
		titleButtonHover: 'rgba(31, 37, 84, 0.2)',
		titleField: alpha('#ffffff', 55),
		idle: '#ece7ef',
		// The flat colour already carries the ramp's lavender
		idleRamp: null,
		idleInk: '#625f6d',
		ink: paper[200],
		muted: '#55525f',
		dim: '#66636f',
		gold: brand.orange,
		goldHover: '#ffb95f',
		goldInk: '#241300',
		goldText: '#8f420a',
		mark: deep.orange,
		window: paper[900],
		side: '#f4f0f3',
		raised: paper[800],
		control: '#ffffff',
		controlHover: '#f3eef5',
		entry: '#ffffff',
		track: paper[600],
		thumb: paper[500],
		knob: '#ffffff',
		line: '#e2dde4',
		edge: '#cbc5d0',
		select: RAMPS.dusk[3],
		selectInk: '#ffffff',
		hover: 'rgba(43, 42, 51, 0.06)',
		press: 'rgba(43, 42, 51, 0.12)',
		error: deep.red,
		danger: deep.red,
		dangerHover: '#a80f34',
		success: '#12703a',
		warning: '#8a5200',
		link: deep.purple,
		tooltip: paper[200],
		tooltipInk: paper[900],
		popup: 'rgba(252, 250, 247, 0.98)',
		popupBase: '#fcfaf7',
		popupEdge: 'rgba(43, 42, 51, 0.17)',
		popupLine: 'rgba(43, 42, 51, 0.11)',
		glow: ['#ffbe6e', 0.42],
		horizon: [brand.orange, brand.red, brand.purple],
		halo: alpha(brand.orange, 60),
		panel: 'rgba(252, 247, 242, 0.88)',
		panelBase: '#fcf7f2',
		panelLine: 'rgba(43, 42, 51, 0.12)',
		active: alpha(brand.orange, 26),
		activeHover: alpha(brand.orange, 36),
		shadow: 'rgba(70, 45, 70, 0.3)',
	},
};

// Turn a colour of the Dusk themes towards another hue, keeping its lightness. `strength` scales how
// much colour it has, so a surface stays a surface and only its cast changes.
export const retint = (hex, hue, strength) => {
	const [r, g, b] = toRgb(hex).map((v) => v / 255);
	const [low, high] = [Math.min(r, g, b), Math.max(r, g, b)];
	const light = (low + high) / 2;
	const was = high === low ? 0 : (high - low) / (1 - Math.abs(2 * light - 1));
	const chroma = Math.min(was * strength, 1) * Math.min(light, 1 - light);
	return toHex(
		[0, 8, 4].map((n) => {
			const k = (n + hue / 30) % 12;
			return 255 * (light - chroma * Math.max(-1, Math.min(k - 3, 9 - k, 1)));
		}),
	);
};

// The roles that are a ground or the text on it, and so take a palette's cast
const GROUNDS =
	'idle idleInk ink muted dim window side raised control controlHover entry track thumb knob line edge tooltip tooltipInk popupBase'.split(
		' ',
	);

// A palette is the ReactOS colour scheme of the same name (its ramp, accent and close button) plus
// what that scheme leaves to classic cream: the cast of the surfaces, the selection, links and glow
const paletteVariant = (label, mode, p) => {
	const dark = mode === 'dark';
	const from = duskVariants[dark ? 'Afterglow-Dusk' : 'Afterglow-Dusk-Light'];
	const [hue, strength] = p.cast;
	const grounds = Object.fromEntries(
		GROUNDS.map((role) => [role, retint(from[role], hue, strength)]),
	);
	const ramp = RAMPS[p.ramp];
	return {
		...from,
		...grounds,
		label: `Afterglow ${label}`,
		ramp,
		titleInk: p.titleInk ?? from.titleInk,
		titleButton: dark ? alpha('#ffffff', p.titleButton ?? 13) : alpha(p.titleInk, 10),
		titleButtonHover: dark ? from.titleButtonHover : alpha(p.titleInk, 20),
		titleField: dark ? alpha(mix(ramp[0], '#000000', 0.6), 38) : from.titleField,
		idleRamp: dark ? ramp.map((step) => mix(grounds.raised, step, 0.4)) : null,
		gold: p.accent,
		goldHover: mix(p.accent, '#ffffff', 0.22),
		goldInk: p.accentInk,
		goldText: p.accentText ?? mix(p.accent, '#ffffff', 0.2),
		mark: p.mark ?? p.accent,
		select: p.select,
		error: p.error,
		danger: p.danger,
		dangerHover: mix(p.danger, dark ? '#ffffff' : '#000000', dark ? 0.08 : 0.14),
		link: p.link,
		popup: alpha(grounds.popupBase, dark ? 97 : 98),
		glow: p.glow,
		horizon: p.horizon,
		halo: alpha(p.accent, 60),
		panel: alpha(p.panel, dark ? 86 : 88),
		panelBase: p.panel,
		active: alpha(p.accent, dark ? 14 : 28),
		activeHover: alpha(p.accent, dark ? 22 : 40),
	};
};

const EMBER = {
	select: '#6b213a',
	horizon: ['#f3d58a', '#e0603a', '#c41e3a'],
	accentInk: '#1a0c08',
};
const AURORA = {
	select: '#136466',
	horizon: ['#7be3c8', '#3fa6c8', '#a78bfa'],
	accentInk: '#04201a',
};
const GRAPHITE = {
	select: '#48494c',
	horizon: ['#ffaa40', '#b08a60', '#8a8d93'],
	accentInk: '#141008',
};
const INDIGO = {
	select: '#3a2f78',
	horizon: ['#ffa05c', '#a06ae0', '#60a5fa'],
	accentInk: '#1a0f14',
};

export const cinnamonVariants = {
	...duskVariants,
	'Afterglow-Ember': paletteVariant('Ember', 'dark', {
		...EMBER,
		ramp: 'ember',
		// Coral is the lightest end of any dark ramp, so its buttons are fainter to keep 4.5:1
		titleButton: 9,
		cast: [14, 0.95],
		accent: '#f3d58a',
		error: '#f58a92',
		danger: '#c41e3a',
		link: '#f2a48a',
		glow: ['#b5502f', 0.46],
		panel: '#110c0b',
	}),
	'Afterglow-Ember-Light': paletteVariant('Ember Light', 'light', {
		...EMBER,
		ramp: 'ember-light',
		titleInk: '#2b1330',
		cast: [20, 1.25],
		accent: '#e8b85a',
		accentText: '#7d4308',
		mark: '#a5560f',
		error: '#b01530',
		danger: '#b01530',
		link: '#9c3418',
		glow: ['#f5a878', 0.42],
		panel: '#fbf2ec',
	}),
	'Afterglow-Aurora': paletteVariant('Aurora', 'dark', {
		...AURORA,
		ramp: 'aurora',
		cast: [213, 1.35],
		accent: '#7be3c8',
		error: '#f0a0c6',
		danger: '#ad3f76',
		link: '#9db4ff',
		glow: ['#2f8580', 0.44],
		panel: '#070b14',
	}),
	'Afterglow-Aurora-Light': paletteVariant('Aurora Light', 'light', {
		...AURORA,
		ramp: 'aurora-light',
		titleInk: '#0e2238',
		cast: [205, 1.35],
		accent: '#3cc6a4',
		accentText: '#0b6150',
		mark: '#0f806a',
		error: '#a83470',
		danger: '#a83470',
		link: '#2a5fa8',
		glow: ['#8fe0cc', 0.45],
		panel: '#f1f6f9',
	}),
	'Afterglow-Graphite': paletteVariant('Graphite', 'dark', {
		...GRAPHITE,
		ramp: 'graphite',
		cast: [220, 0.14],
		accent: '#ffaa40',
		error: '#ee9a92',
		danger: '#b5473f',
		link: '#a9b8d0',
		glow: ['#74624a', 0.36],
		panel: '#0d0d0e',
	}),
	'Afterglow-Graphite-Light': paletteVariant('Graphite Light', 'light', {
		...GRAPHITE,
		ramp: 'graphite-light',
		titleInk: '#1e2126',
		cast: [220, 0.12],
		accent: '#ffaa40',
		accentText: '#8f420a',
		mark: '#b45309',
		error: '#a83a32',
		danger: '#a83a32',
		link: '#3f5a80',
		glow: ['#f2c88a', 0.32],
		panel: '#f4f4f5',
	}),
	'Afterglow-Indigo': paletteVariant('Indigo', 'dark', {
		...INDIGO,
		ramp: 'indigo',
		cast: [246, 1.7],
		accent: '#ffa05c',
		error: '#f59aab',
		danger: '#bd4258',
		link: '#9fb8ff',
		glow: ['#7d5aa8', 0.42],
		panel: '#0f0e1a',
	}),
	'Afterglow-Indigo-Light': paletteVariant('Indigo Light', 'light', {
		...INDIGO,
		ramp: 'indigo-light',
		titleInk: '#1a1838',
		cast: [248, 1.6],
		accent: '#ffa05c',
		accentText: '#8f3d08',
		mark: '#bf540f',
		error: '#b8304f',
		danger: '#b8304f',
		link: '#4540b8',
		glow: ['#ffbf9a', 0.42],
		panel: '#f5f4fb',
	}),
};
