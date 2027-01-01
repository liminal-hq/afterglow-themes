// Write the GtkSourceView colour schemes, for the Linux Mint text editor and other GTK editors
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { buildVscodeTheme } from './build-vscode.mjs';
import { mix, over } from './colour.mjs';

export const editorSchemes = {
	'afterglow-dark': 'Afterglow Dark',
	'afterglow-light': 'Afterglow Light',
};

// GtkSourceView's style, then the VS Code scope it takes its colour from, so both editors agree. Its
// language files map their own styles onto these, so the list covers every language.
const SYNTAX = {
	'def:comment': 'comment',
	'def:doc-comment-element': 'punctuation.definition.tag',
	'def:shebang': 'comment',
	'def:string': 'string',
	'def:special-char': 'constant.character.escape',
	'def:constant': 'variable.other.constant',
	'def:special-constant': 'constant.language',
	'def:boolean': 'constant.language',
	'def:number': 'constant.numeric',
	'def:decimal': 'constant.numeric',
	'def:base-n-integer': 'constant.numeric',
	'def:floating-point': 'constant.numeric',
	'def:keyword': 'keyword.control',
	'def:statement': 'keyword.control',
	'def:operator': 'keyword.operator',
	'def:builtin': 'support.function',
	'def:function': 'entity.name.function',
	'def:type': 'support.type',
	'def:identifier': 'variable',
	'def:preprocessor': 'meta.preprocessor',
	'def:heading': 'markup.heading',
	'def:inline-code': 'markup.inline.raw',
	'def:preformatted-section': 'markup.inline.raw',
	'def:list-marker': 'punctuation.definition.list.begin.markdown',
	'def:link-text': 'markup.changed',
	'def:net-address': 'markup.changed',
	'xml:element-name': 'entity.name.tag',
	'xml:tags': 'punctuation.definition.tag',
	'xml:attribute-name': 'entity.other.attribute-name',
	'xml:namespace': 'support.type',
	'js:object-attribute': 'meta.object-literal.key',
	'json:keyname': 'support.type.property-name',
	'css:property-name': 'support.type.property-name',
	'python:module-handler': 'keyword.control',
	'sh:variable': 'variable',
	'diff:location': 'meta.diff.header',
	'diff:diff-file': 'meta.diff.header',
};

// The last rule that names a scope wins, as it does in VS Code
const scopeColour = (theme, scope) => {
	const rule = theme.tokenColors.findLast(
		(r) => [].concat(r.scope).includes(scope) && r.settings.foreground,
	);
	if (!rule) throw new Error(`No VS Code rule colours ${scope}`);
	return rule.settings.foreground;
};

// Every style of a scheme: [name, { foreground, background, bold, italic, underline }]
export const editorStyles = (id) => {
	const theme = buildVscodeTheme(id);
	const c = theme.colors;
	const ground = c['editor.background'];
	const flat = (key) => over(c[key], ground);
	const text = c['editor.foreground'];
	// Half as strong as in VS Code, so every syntax colour keeps 4.5:1 on the line being edited
	const line = mix(ground, flat('editor.lineHighlightBackground'), 0.5);
	const error = c['editorError.foreground'];
	const syntax = Object.entries(SYNTAX).map(([style, scope]) => [
		style,
		{ foreground: scopeColour(theme, scope), ...(style === 'def:heading' && { bold: true }) },
	]);
	return [
		['text', { foreground: text, background: ground }],
		['selection', { foreground: text, background: flat('editor.selectionBackground') }],
		['cursor', { foreground: c['editorCursor.foreground'] }],
		['secondary-cursor', { foreground: c['editorLineNumber.activeForeground'] }],
		['current-line', { background: line }],
		['line-numbers', { foreground: c['editorLineNumber.foreground'], background: ground }],
		['current-line-number', { foreground: c['editorLineNumber.activeForeground'] }],
		['draw-spaces', { foreground: c['editorWhitespace.foreground'] }],
		['background-pattern', { background: line }],
		['right-margin', { foreground: text, background: c['editorRuler.foreground'] }],
		['bracket-match', { background: flat('editorBracketMatch.background'), bold: true }],
		['bracket-mismatch', { foreground: error, underline: true }],
		['search-match', { foreground: text, background: flat('editor.findMatchBackground') }],
		...syntax,
		['def:emphasis', { italic: true }],
		['def:strong-emphasis', { bold: true }],
		['def:underlined', { underline: true }],
		['def:error', { foreground: error, underline: true }],
		['def:warning', { underline: true }],
		['def:note', { foreground: scopeColour(theme, 'constant.numeric'), bold: true }],
		// Added is green and removed is red here, as everywhere outside VS Code's Markdown rules
		['diff:added-line', { foreground: scopeColour(theme, 'string') }],
		['diff:removed-line', { foreground: error }],
		['diff:changed-line', { foreground: scopeColour(theme, 'markup.changed') }],
	];
};

export const editorScheme = (id) => {
	const styles = editorStyles(id).map(([name, values]) => {
		const attributes = Object.entries(values).map(([key, value]) => `${key}="${value}"`);
		return `  <style name="${name}" ${attributes.join(' ')}/>`;
	});
	return `<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by afterglow-themes (scripts/build-cinnamon.mjs), do not edit. -->
<style-scheme id="${id}" name="${editorSchemes[id]}" version="1.0">
  <author>Liminal HQ</author>
  <description>The colours of the ${editorSchemes[id]} theme for VS Code</description>
${styles.join('\n')}
</style-scheme>
`;
};
