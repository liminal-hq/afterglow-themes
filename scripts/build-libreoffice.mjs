// Generate the LibreOffice extension that adds the Afterglow palettes to its themes
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildVscodeTheme } from './build-vscode.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';
import { contrast, mix } from './colour.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
export const EXTENSION_ID = 'ca.liminalhq.afterglow.libreoffice';

// A hue from the VS Code themes, moved towards the text colour until it reads on this palette's page
const readable = (colour, page, ink) => {
	for (let step = 0; step <= 20; step++) {
		const candidate = mix(colour, ink, step / 20);
		if (contrast(candidate, page) >= 4.5) return candidate;
	}
	throw new Error(`${colour} cannot be made readable on ${page}`);
};

// Calc draws the cell cursor in this colour and fills the selected headers with it, behind light text
// in a dark theme and dark text in a light one. So a light theme moves from the accent towards its deep
// accent, and a dark one starts from that deep accent, until the header reads at 4.5:1 and the cursor
// at 3:1 on the page.
const cellFocus = (t) => {
	const dark = t.mode === 'dark';
	const deep = dark
		? Object.values(cinnamonVariants).find(({ label }) => label === `${t.label} Light`).mark
		: t.mark;
	const [from, to, text] = dark ? [deep, '#000000', t.ink] : [t.gold, deep, '#000000'];
	for (let step = 0; step <= 50; step++) {
		const candidate = mix(from, to, step / 50);
		if (contrast(candidate, t.window) >= 3 && contrast(text, candidate) >= 4.5) return candidate;
	}
	throw new Error(`${t.label} has no colour for the cell cursor`);
};

// Every colour LibreOffice reads from a theme. The page is the palette's window colour, and the
// desk around it is a step away so its edge shows.
export const libreofficeColours = (t) => {
	const vscode = buildVscodeTheme(t.mode === 'dark' ? 'afterglow-dark' : 'afterglow-light').colors;
	const page = t.window;
	const hue = (name) => readable(vscode[`charts.${name}`], page, t.ink);
	const tint = (colour, strength) => mix(page, colour, strength);
	const [red, orange, yellow, green, blue, purple] = [
		'red',
		'orange',
		'yellow',
		'green',
		'blue',
		'purple',
	].map(hue);
	const cyan = readable(vscode['terminal.ansiCyan'], page, t.ink);
	const keyword = red;
	return {
		DocColor: page,
		DocBoundaries: t.edge,
		AppBackground: t.mode === 'dark' ? t.raised : t.line,
		TableBoundaries: t.edge,
		FontColor: t.ink,
		Links: readable(t.link, page, t.ink),
		LinksVisited: t.muted,
		Spell: red,
		Grammar: blue,
		SmartTags: purple,
		Shadow: t.mode === 'dark' ? '#000000' : t.edge,
		WriterTextGrid: t.edge,
		WriterFieldShadings: tint(t.gold, t.mode === 'dark' ? 0.22 : 0.3),
		WriterIdxShadings: t.control === page ? t.raised : tint(t.select, 0.25),
		WriterDirectCursor: t.mark,
		WriterSectionBoundaries: t.edge,
		WriterHeaderFooterMark: t.goldText,
		WriterPageBreaks: t.goldText,
		WriterNonPrintChars: readable(t.link, page, t.ink),
		HTMLSGML: blue,
		HTMLComment: t.muted,
		HTMLKeyword: keyword,
		HTMLUnknown: t.muted,
		CalcGrid: t.edge,
		CalcCellFocus: cellFocus(t),
		CalcPageBreak: purple,
		CalcPageBreakManual: blue,
		CalcPageBreakAutomatic: t.dim,
		CalcHiddenColRow: t.mark,
		CalcTextOverflow: red,
		CalcComments: orange,
		CalcDetective: blue,
		CalcDetectiveError: red,
		CalcReference: purple,
		CalcNotesBackground: tint(t.gold, 0.16),
		CalcValue: blue,
		CalcFormula: green,
		CalcText: t.ink,
		CalcProtectedBackground: t.raised,
		DrawGrid: t.edge,
		Author1: orange,
		Author2: purple,
		Author3: green,
		Author4: blue,
		Author5: red,
		Author6: cyan,
		Author7: yellow,
		Author8: readable(t.goldText, page, t.ink),
		Author9: t.muted,
		BASICEditor: page,
		BASICIdentifier: t.ink,
		BASICComment: t.muted,
		BASICNumber: orange,
		BASICString: green,
		BASICOperator: cyan,
		BASICKeyword: keyword,
		BASICError: red,
		SQLIdentifier: t.ink,
		SQLNumber: orange,
		SQLString: green,
		SQLOperator: cyan,
		SQLKeyword: keyword,
		SQLParameter: purple,
		SQLComment: t.muted,
		// The program itself. On a desktop with the matching Cinnamon theme these agree with it.
		WindowColor: t.raised,
		WindowTextColor: t.ink,
		BaseColor: t.raised,
		ButtonColor: t.control,
		ButtonTextColor: t.ink,
		AccentColor: t.select,
		DisabledColor: t.raised,
		DisabledTextColor: t.dim,
		ShadowColor: t.edge,
		SeparatorColor: t.line,
		FaceColor: t.raised,
		ActiveColor: t.raised,
		ActiveTextColor: t.ink,
		ActiveBorderColor: t.edge,
		FieldColor: t.entry,
		MenuBarColor: t.raised,
		MenuBarTextColor: t.ink,
		MenuBarHighlightColor: t.select,
		MenuBarHighlightTextColor: t.selectInk,
		MenuColor: t.raised,
		MenuTextColor: t.ink,
		MenuHighlightColor: t.select,
		MenuHighlightTextColor: t.selectInk,
		MenuBorderColor: t.edge,
		InactiveColor: t.raised,
		InactiveTextColor: t.muted,
		InactiveBorderColor: t.line,
	};
};

// Colours with a switch of their own. Without it a link keeps the navy of the document's link style,
// which is lost on a dark page. The mark for hidden rows is off in LibreOffice's own themes too.
const SHOWN = { Links: true, LinksVisited: true, CalcHiddenColRow: false };

const colourNumber = (hex) => parseInt(hex.slice(1), 16);

const schemes = () =>
	Object.values(cinnamonVariants)
		.map((t) => {
			const colours = Object.entries(libreofficeColours(t)).map(([key, hex]) => {
				const shown =
					key in SHOWN ? `<prop oor:name="IsVisible"><value>${SHOWN[key]}</value></prop>` : '';
				return `\t\t\t\t<node oor:name="${key}">${shown}<prop oor:name="Color"><value>${colourNumber(hex)}</value></prop></node>`;
			});
			return `\t\t\t<node oor:name="${t.label}" oor:op="replace">\n${colours.join('\n')}\n\t\t\t</node>`;
		})
		.join('\n');

const NOTICE =
	'<!-- Generated by afterglow-themes (scripts/build-libreoffice.mjs), do not edit. -->';

// Every file of the extension, keyed by its path in the .oxt
export const libreofficeFiles = () => {
	const { version } = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
	return {
		'Afterglow.xcu': `<?xml version="1.0" encoding="UTF-8"?>
${NOTICE}
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="UI" oor:package="org.openoffice.Office">
	<node oor:name="ColorScheme">
		<node oor:name="ColorSchemes">
${schemes()}
		</node>
	</node>
</oor:component-data>
`,
		// Where LibreOffice finds the icon themes, which are added when the extension is packed
		'Paths.xcu': `<?xml version="1.0" encoding="UTF-8"?>
${NOTICE}
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="Paths" oor:package="org.openoffice.Office">
	<node oor:name="Paths">
		<node oor:name="Iconset" oor:op="fuse">
			<node oor:name="InternalPaths">
				<node oor:name="%origin%/iconsets" oor:op="fuse"/>
			</node>
		</node>
	</node>
</oor:component-data>
`,
		'META-INF/manifest.xml': `<?xml version="1.0" encoding="UTF-8"?>
${NOTICE}
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
	<manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="Afterglow.xcu"/>
	<manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="Paths.xcu"/>
</manifest:manifest>
`,
		'description.xml': `<?xml version="1.0" encoding="UTF-8"?>
${NOTICE}
<description xmlns="http://openoffice.org/extensions/description/2006" xmlns:dep="http://openoffice.org/extensions/description/2006" xmlns:lo="http://libreoffice.org/extensions/description/2011" xmlns:xlink="http://www.w3.org/1999/xlink">
	<identifier value="${EXTENSION_ID}"/>
	<version value="${version}"/>
	<display-name>
		<name lang="en">Afterglow themes</name>
	</display-name>
	<publisher>
		<name xlink:href="https://github.com/liminal-hq/afterglow-themes" lang="en">Liminal HQ</name>
	</publisher>
	<dependencies>
		<lo:LibreOffice-minimal-version value="26.2" dep:name="LibreOffice 26.2"/>
	</dependencies>
</description>
`,
	};
};

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	const out = join(root, 'libreoffice', 'extension');
	rmSync(out, { recursive: true, force: true });
	for (const [file, text] of Object.entries(libreofficeFiles())) {
		mkdirSync(dirname(join(out, file)), { recursive: true });
		writeFileSync(join(out, file), text);
	}
	console.log(`wrote libreoffice/extension (${Object.keys(cinnamonVariants).length} themes)`);
}
