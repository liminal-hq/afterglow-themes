// Validate the generated Cinnamon and GTK 3 themes: structure, class names, art, colour syntax and contrast
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { cinnamonFiles, cinnamonIconFiles, editorFiles, iconThemes } from './build-cinnamon.mjs';
import { adwaitaColours } from './cinnamon-adwaita.mjs';
import { editorSchemes, editorStyles } from './cinnamon-editor.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';
import { BASE_SHEET, orderSelectors, panelHighlight } from './cinnamon-shell.mjs';
import { contrast, over } from './colour.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

// Every class and id Cinnamon's own stylesheet and applets use
export const cinnamonNames = JSON.parse(
	readFileSync(join(root, 'scripts', 'cinnamon-theme-names.json'), 'utf8'),
);

// `rgba(r, g, b, a)` as the `#rrggbbaa` that the colour helpers read
const hex = (colour) => {
	const parts = /^rgba\((\d+), (\d+), (\d+), ([\d.]+)\)$/.exec(colour);
	if (!parts) return colour;
	const bytes = [+parts[1], +parts[2], +parts[3], Math.round(+parts[4] * 255)];
	return `#${bytes.map((n) => n.toString(16).padStart(2, '0')).join('')}`;
};
const flat = (colour, ground) => over(hex(colour), ground);

// [what, foreground, background, minimum], with see-through colours laid over what is behind them
export const contrastPairs = (t) => {
	// A pop-up is nearly opaque, so its solid colour stands in for it, and the glow is measured at its
	// brightest, in the corner
	const lit = flat(
		`rgba(${[1, 3, 5].map((i) => parseInt(t.glow[0].slice(i, i + 2), 16)).join(', ')}, ${t.glow[1]})`,
		t.popupBase,
	);
	const pairs = [];
	const text = (what, ink, grounds, minimum = 4.5) => {
		for (const [name, ground] of Object.entries(grounds)) {
			pairs.push([`${what} on ${name}`, flat(ink, ground), ground, minimum]);
		}
	};
	const surfaces = { window: t.window, side: t.side, raised: t.raised, popup: t.popupBase };
	text('ink', t.ink, { ...surfaces, control: t.control, entry: t.entry, glow: lit });
	text('ink', t.ink, { panel: t.panelBase, 'control hover': t.controlHover });
	text('ink', t.ink, { 'active task': flat(t.activeHover, t.panelBase) });
	text('ink', t.ink, { 'highlighted panel': panelHighlight(t) });
	text('muted', t.muted, { ...surfaces, entry: t.entry });
	text('dim', t.dim, surfaces);
	text('gold text', t.goldText, { ...surfaces, 'popup hover': flat(t.hover, t.popupBase) });
	text('link', t.link, surfaces);
	text('error', t.error, surfaces);
	text('selection text', t.selectInk, { selection: t.select });
	text('gold ink', t.goldInk, { gold: t.gold, 'gold hover': t.goldHover });
	text('white', '#ffffff', { danger: t.danger, 'danger hover': t.dangerHover });
	text('tooltip text', t.tooltipInk, { tooltip: t.tooltip });
	for (const step of [t.idle, ...(t.idleRamp ?? [])]) {
		text('idle title', t.idleInk, { [`idle title bar ${step}`]: step });
	}
	for (const step of t.ramp) {
		text('title', t.titleInk, {
			[`ramp ${step}`]: step,
			[`button on ramp ${step}`]: flat(t.titleButton, step),
			[`field on ramp ${step}`]: flat(t.titleField, step),
		});
	}
	// libadwaita pairs a `fg` with each `bg`, and writes some words in the plain colour
	const adwaita = adwaitaColours(t);
	for (const [name, ground] of Object.entries(adwaita)) {
		const ink = adwaita[name.replace(/-bg$/, '-fg')];
		if (name.endsWith('-bg')) text(`libadwaita ${name.slice(0, -3)}`, ink, { itself: ground });
	}
	for (const name of ['accent', 'destructive', 'success', 'warning', 'error']) {
		text(`libadwaita ${name} text`, adwaita[name], { window: t.raised, view: t.window });
	}
	// Thin shapes and control outlines need 3:1
	text('mark', t.mark, surfaces, 3);
	return pairs;
};

export const validateCinnamon = (name, files = cinnamonFiles(name)) => {
	const errors = [];
	const fail = (message) => errors.push(`${name}: ${message}`);
	const shell = files['cinnamon/cinnamon.css'];
	const sheets = Object.keys(files).filter((f) => f.endsWith('.css'));

	for (const file of sheets) {
		const css = files[file].replace(/\/\*[\s\S]*?\*\//g, '');
		if (/undefined|NaN|\[object/.test(css)) fail(`${file} holds a value that was never set`);
		if (css.split('{').length !== css.split('}').length) fail(`${file} has unbalanced braces`);
		for (const [colour] of css.matchAll(/#[\da-f]+\b(?=[;,\s)])/gi)) {
			if (!/^#[\da-f]{6}$/i.test(colour)) fail(`${file} has a malformed colour ${colour}`);
		}
	}
	if (!shell.includes(`@import url("${BASE_SHEET}");`))
		fail('cinnamon.css does not import Cinnamon’s own stylesheet');
	for (const file of sheets.filter((f) => f.startsWith('gtk-3.0/'))) {
		if (!files[file].includes('@import url("resource:///org/gtk/libgtk/theme/Adwaita/'))
			fail(`${file} does not import GTK’s own stylesheet`);
		// GTK puts these classes on whole buttons too, such as the tabs of a stack switcher
		if (/^[^@/\n{}]*\.(check|radio)\b[^{}\n]* \{/m.test(files[file]))
			fail(`${file} styles the check or radio class, which would hide the text of some buttons`);
	}
	for (const file of sheets.filter((f) => f.startsWith('libadwaita-'))) {
		if (!files[file].includes('@import url("resource:///org/gnome/Adwaita/styles/gtk.css");'))
			fail(`${file} does not import libadwaita’s own stylesheet`);
	}
	if (orderSelectors(shell) !== shell) fail('cinnamon.css has a selector list out of order');

	// Cinnamon silently ignores a misspelt class, so check each against the known names
	const known = new Set(cinnamonNames.names);
	for (const [, selectors] of shell.matchAll(/^([^@/\n{}][^{}\n]*) \{/gm)) {
		for (const [used] of selectors.matchAll(/[.#][A-Za-z][\w-]*/g)) {
			if (!known.has(used)) fail(`cinnamon.css uses ${used}, which Cinnamon does not have`);
		}
	}

	// Every picture the stylesheet asks for exists, and none is left over
	const wanted = new Set([...shell.matchAll(/url\("([\w-]+\.svg)"\)/g)].map(([, file]) => file));
	const drawn = Object.keys(files)
		.filter((f) => f.endsWith('.svg'))
		.map((f) => f.replace('cinnamon/', ''));
	for (const file of wanted) if (!drawn.includes(file)) fail(`${file} is missing`);
	for (const file of drawn) if (!wanted.has(file)) fail(`${file} is not used`);

	// Without its picture, System Settings shows a theme as a blank
	for (const part of ['cinnamon', 'gtk-3.0']) {
		const picture = files[`${part}/thumbnail.png`];
		if (!picture?.subarray(1, 4).equals(Buffer.from('PNG')))
			fail(`${part}/thumbnail.png is missing or not a PNG`);
	}

	const pairs = contrastPairs(cinnamonVariants[name]);
	for (const [what, ink, ground, minimum] of pairs) {
		const ratio = contrast(ink, ground);
		if (!(ratio >= minimum)) fail(`${what} is ${ratio.toFixed(2)}:1, below ${minimum}:1`);
	}
	return { errors, pairs: pairs.length };
};

// An icon theme is an index naming every folder, and well-formed pictures with nothing outside them
export const validateIcons = (name, files = cinnamonIconFiles(name)) => {
	const errors = [];
	const index = files['index.theme'];
	const listed = /^Directories=(.*)$/m.exec(index)?.[1].split(',') ?? [];
	const icons = Object.keys(files).filter((f) => f !== 'index.theme');
	const used = new Set(icons.map((f) => dirname(f)));
	for (const folder of listed) {
		if (!used.has(folder)) errors.push(`${name}: ${folder} is listed but empty`);
		if (!index.includes(`[${folder}]\n`)) errors.push(`${name}: ${folder} has no section`);
	}
	for (const folder of used) {
		if (!listed.includes(folder)) errors.push(`${name}: ${folder} is not listed`);
	}
	for (const file of icons) {
		const text = files[file];
		const size = file.includes('/16/') ? 16 : 48;
		if (!text.includes(`viewBox="0 0 ${size} ${size}"`) || !text.trim().endsWith('</svg>'))
			errors.push(`${name}: ${file} is not a ${size} px drawing`);
		if (/<script|<image|href="(?!#)/.test(text))
			errors.push(`${name}: ${file} loads something from outside`);
	}
	return { errors, icons: icons.length };
};

// The editor schemes: every colour is opaque hex, and code reads clearly on the page and the current line
export const validateEditor = (id, styles = editorStyles(id)) => {
	const errors = [];
	const named = Object.fromEntries(styles);
	if (Object.keys(named).length !== styles.length) errors.push(`${id}: a style is set twice`);
	const quiet = ['line-numbers', 'draw-spaces', 'right-margin', 'cursor'];
	for (const [name, style] of styles) {
		for (const key of ['foreground', 'background']) {
			if (style[key] !== undefined && !/^#[\da-f]{6}$/i.test(style[key]))
				errors.push(`${id}: ${name} has a malformed ${key} ${style[key]}`);
		}
		if (!style.foreground || quiet.includes(name)) continue;
		const grounds = style.background
			? [style.background]
			: [named.text.background, named['current-line'].background];
		for (const ground of grounds) {
			const ratio = contrast(style.foreground, ground);
			if (!(ratio >= 4.5)) errors.push(`${id}: ${name} is ${ratio.toFixed(2)}:1 on ${ground}`);
		}
	}
	return { errors, styles: styles.length };
};

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	let failed = false;
	const report = (folder, files, errors, summary) => {
		for (const [file, text] of Object.entries(files)) {
			const path = join(root, folder, file);
			if (!existsSync(path) || !readFileSync(path).equals(Buffer.from(text)))
				errors.push(`${folder}/${file} is out of date, run \`bun run build\``);
		}
		const count = readdirSync(join(root, folder), { recursive: true, withFileTypes: true }).filter(
			(entry) => entry.isFile(),
		).length;
		if (count !== Object.keys(files).length) errors.push(`${folder} has unexpected files`);
		for (const error of errors) console.error(error);
		if (errors.length) failed = true;
		else console.log(`ok ${folder} (${summary})`);
	};
	for (const name of Object.keys(cinnamonVariants)) {
		const { errors, pairs } = validateCinnamon(name);
		report(`cinnamon/themes/${name}`, cinnamonFiles(name), errors, `${pairs} contrast pairs`);
	}
	for (const name of iconThemes) {
		const { errors, icons } = validateIcons(name);
		report(`cinnamon/icons/${name}`, cinnamonIconFiles(name), errors, `${icons} icon files`);
	}
	const editors = Object.keys(editorSchemes).map((id) => validateEditor(id));
	report(
		'cinnamon/editor',
		editorFiles(),
		editors.flatMap(({ errors }) => errors),
		`${editors.map(({ styles }) => styles).join(' and ')} styles`,
	);
	if (failed) process.exit(1);
}
