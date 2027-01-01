// Check the LibreOffice extension: known colour keys, contrast, and no drift from the generator
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { libreofficeColours, libreofficeFiles } from './build-libreoffice.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';
import { contrast } from './colour.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const known = JSON.parse(readFileSync(join(here, 'libreoffice-theme-keys.json'), 'utf8')).colours;

// Words on the page
const ON_PAGE =
	'FontColor Links LinksVisited WriterHeaderFooterMark WriterPageBreaks WriterNonPrintChars CalcValue CalcFormula CalcText CalcTextOverflow CalcReference Author1 Author2 Author3 Author4 Author5 Author6 Author7 Author8 Author9'.split(
		' ',
	);
// [text, ground] for the rest
const PAIRS = [
	['FontColor', 'WriterFieldShadings'],
	['FontColor', 'WriterIdxShadings'],
	['FontColor', 'CalcNotesBackground'],
	['FontColor', 'CalcProtectedBackground'],
	['WindowTextColor', 'WindowColor'],
	['WindowTextColor', 'BaseColor'],
	['WindowTextColor', 'FieldColor'],
	['ButtonTextColor', 'ButtonColor'],
	['ActiveTextColor', 'ActiveColor'],
	['InactiveTextColor', 'InactiveColor'],
	['MenuBarTextColor', 'MenuBarColor'],
	['MenuBarHighlightTextColor', 'MenuBarHighlightColor'],
	['MenuTextColor', 'MenuColor'],
	['MenuHighlightTextColor', 'MenuHighlightColor'],
];

export const validateColours = (label, colours) => {
	const errors = [];
	for (const key of known) if (!colours[key]) errors.push(`${label}: ${key} is missing`);
	for (const [key, hex] of Object.entries(colours)) {
		if (!known.includes(key)) errors.push(`${label}: ${key} is not a LibreOffice colour`);
		if (!/^#[\da-f]{6}$/.test(hex)) errors.push(`${label}: ${key} is malformed (${hex})`);
	}
	if (errors.length) return { errors, pairs: 0 };
	const code = known.filter((key) => /^(BASIC(?!Editor)|SQL|HTML)/.test(key));
	const pairs = [
		...ON_PAGE.map((key) => [key, 'DocColor', 4.5]),
		...code.map((key) => [key, 'BASICEditor', 4.5]),
		...PAIRS.map((pair) => [...pair, 4.5]),
		// Shapes: the squiggles, the cell cursor and the text cursor
		...['Spell', 'Grammar', 'SmartTags', 'CalcCellFocus', 'WriterDirectCursor'].map((key) => [
			key,
			'DocColor',
			3,
		]),
	];
	// Calc writes a selected header in light text on a dark theme and in black on a light one
	const light = contrast(colours.FontColor, '#000000') > contrast(colours.DocColor, '#000000');
	const header = contrast(light ? colours.FontColor : '#000000', colours.CalcCellFocus);
	if (!(header >= 4.5))
		errors.push(`${label}: a selected Calc header is ${header.toFixed(2)}:1, under 4.5:1`);
	for (const [text, ground, least] of pairs) {
		const ratio = contrast(colours[text], colours[ground]);
		if (!(ratio >= least))
			errors.push(`${label}: ${text} on ${ground} is ${ratio.toFixed(2)}:1, under ${least}:1`);
	}
	return { errors, pairs: pairs.length };
};

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	let failed = false;
	for (const t of Object.values(cinnamonVariants)) {
		const { errors, pairs } = validateColours(t.label, libreofficeColours(t));
		if (errors.length) failed = true;
		console.log(
			errors.length
				? errors.map((e) => `✗ ${e}`).join('\n')
				: `✓ ${t.label} (${pairs} contrast pairs)`,
		);
	}
	for (const [file, text] of Object.entries(libreofficeFiles())) {
		const path = join(here, '..', 'libreoffice', 'extension', file);
		if (existsSync(path) && readFileSync(path, 'utf8') === text) continue;
		failed = true;
		console.log(`✗ libreoffice/extension/${file} is out of date. Run \`bun run build\`.`);
	}
	if (failed) process.exit(1);
}
