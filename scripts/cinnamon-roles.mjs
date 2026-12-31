// Map the Afterglow palette onto the roles the Cinnamon and GTK stylesheets share
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { mix } from './colour.mjs';
import { brand, deep, neutrals } from './palette.mjs';

// The seven-step Dusk ramps of the ReactOS visual style (`desktop/style/agdraw.py`), which a test
// compares with that file so the two desktops cannot drift apart
export const RAMPS = {
	dusk: ['#1f2554', '#2a3164', '#35366a', '#42396c', '#523d6c', '#643f68', '#7a4562'],
	'dusk-light': ['#f6dcc8', '#f3d7cc', '#eed2d1', '#e8cfd7', '#e1ccdc', '#d9c9e0', '#d0c6e2'],
};

const alpha = (hex, percent) =>
	`rgba(${[1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(', ')}, ${percent / 100})`;

const indigo = neutrals.indigo;
const paper = neutrals.paper;

// Gold means "on" or "go", violet means "selected" and rose means "careful". `mark` is the gold that
// draws thin shapes (a slider, a progress bar, a focus ring): plain gold is too faint for that on
// paper, so the light theme uses the deep orange.
export const cinnamonVariants = {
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
		panel: 'rgba(252, 247, 242, 0.88)',
		panelBase: '#fcf7f2',
		panelLine: 'rgba(43, 42, 51, 0.12)',
		active: alpha(brand.orange, 26),
		activeHover: alpha(brand.orange, 36),
		shadow: 'rgba(70, 45, 70, 0.3)',
	},
};
