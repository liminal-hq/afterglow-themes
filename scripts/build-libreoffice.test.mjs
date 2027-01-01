// Tests for the LibreOffice extension: every theme and colour is there, and the checks catch bad ones
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { libreofficeColours, libreofficeFiles } from './build-libreoffice.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';
import { validateColours } from './validate-libreoffice.mjs';

const keys = JSON.parse(
	readFileSync(new URL('./libreoffice-theme-keys.json', import.meta.url), 'utf8'),
);
const files = libreofficeFiles();
const dusk = cinnamonVariants['Afterglow-Dusk'];

test('the extension holds every palette, each with every colour once', () => {
	const themes = files['Afterglow.xcu'].split(/<node oor:name="(?=Afterglow )/).slice(1);
	assert.deepEqual(
		themes.map((theme) => theme.slice(0, theme.indexOf('"'))),
		Object.values(cinnamonVariants).map(({ label }) => label),
	);
	for (const theme of themes) {
		const named = [...theme.matchAll(/<node oor:name="(\w+)">/g)].map(([, key]) => key);
		assert.deepEqual(named.sort(), [...keys.colours].sort());
	}
});

test('colours are written as the numbers LibreOffice reads', () => {
	const page = parseInt(dusk.window.slice(1), 16);
	assert.ok(
		files['Afterglow.xcu'].includes(
			`<node oor:name="DocColor"><prop oor:name="Color"><value>${page}</value></prop></node>`,
		),
	);
});

test('a switch is set only on a colour that has one, and links use the theme', () => {
	const switched = [
		...files['Afterglow.xcu'].matchAll(
			/<node oor:name="(\w+)"><prop oor:name="IsVisible"><value>(\w+)/g,
		),
	].map(([, key, value]) => `${key} ${value}`);
	assert.ok(switched.includes('Links true'));
	for (const entry of switched) assert.ok(keys.canHide.includes(entry.split(' ')[0]), entry);
});

test('the version follows package.json, and the manifest lists the colours', () => {
	const { version } = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8'));
	assert.ok(files['description.xml'].includes(`<version value="${version}"/>`));
	assert.ok(files['META-INF/manifest.xml'].includes('manifest:full-path="Afterglow.xcu"'));
});

test('the checks reject a faint, unknown, malformed or missing colour', () => {
	const colours = libreofficeColours(dusk);
	const errors = (changes) => validateColours('Dusk', { ...colours, ...changes }).errors.join('\n');
	assert.equal(errors({}), '');
	assert.match(errors({ CalcText: '#3a384c' }), /CalcText on DocColor is/);
	assert.match(errors({ CalcCellFocus: '#ffaa40' }), /selected Calc header/);
	assert.match(errors({ PageColor: '#ffffff' }), /PageColor is not a LibreOffice colour/);
	assert.match(errors({ Links: 'red' }), /Links is malformed/);
	assert.match(errors({ Links: undefined }), /Links is missing/);
});
