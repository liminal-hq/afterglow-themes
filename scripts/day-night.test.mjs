// Tests for the day and night applet: sunrise and sunset, fixed times, places and theme names
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';
import { wallpaperIds } from './build-wallpapers.mjs';
import { cinnamonVariants } from './cinnamon-roles.mjs';

const folder = new URL('../cinnamon/applets/day-night@liminalhq.ca/', import.meta.url);
const read = (file) => readFileSync(new URL(file, folder), 'utf8');
const sun = vm.createContext({});
vm.runInContext(read('sun.js'), sun);

const MINUTE = 60_000;
const at = (iso) => Date.parse(iso);
const near = (actual, iso, minutes = 5) =>
	assert.ok(
		Math.abs(actual - at(iso)) <= minutes * MINUTE,
		`${new Date(actual).toISOString()} is not near ${iso}`,
	);
const TORONTO = [43.65, -79.38];
const SYDNEY = [-33.87, 151.21];

test('the sun rises and sets when the almanac says', () => {
	// Toronto at both solstices, and Sydney at the December one, in UTC
	near(sun.bySun(at('2026-06-21T16:00Z'), ...TORONTO, 0).until, '2026-06-22T01:03Z');
	near(sun.bySun(at('2026-06-21T05:00Z'), ...TORONTO, 0).until, '2026-06-21T09:36Z');
	near(sun.bySun(at('2026-12-21T17:00Z'), ...TORONTO, 0).until, '2026-12-21T21:44Z');
	near(sun.bySun(at('2026-12-21T05:00Z'), ...TORONTO, 0).until, '2026-12-21T12:48Z');
	near(sun.bySun(at('2026-12-21T02:00Z'), ...SYDNEY, 0).until, '2026-12-21T09:05Z');
});

test('dark comes the chosen time after sunset', () => {
	const sunset = sun.bySun(at('2026-12-21T17:00Z'), ...TORONTO, 0).until;
	assert.equal(sun.bySun(sunset + 29 * MINUTE, ...TORONTO, 30).period, 'day');
	assert.equal(sun.bySun(sunset + 31 * MINUTE, ...TORONTO, 30).period, 'night');
	assert.equal(sun.bySun(sunset - 5 * MINUTE, ...TORONTO, -10).period, 'night');
});

test('day and night take turns all year, in every longitude', () => {
	for (const longitude of [-179, -79, 0, 100, 179]) {
		let now = at('2026-01-01T00:00Z');
		let last = null;
		let changes = 0;
		while (now < at('2027-01-01T00:00Z')) {
			const { period, until } = sun.bySun(now, 45, longitude, 30);
			assert.ok(until > now, 'a change is always ahead');
			assert.notEqual(period, last);
			last = period;
			now = until;
			changes++;
		}
		assert.ok(Math.abs(changes - 730) <= 2, `${changes} changes at ${longitude}`);
	}
});

test('the midnight sun is day and the polar night is night', () => {
	const svalbard = [78.2, 15.6];
	assert.equal(sun.bySun(at('2026-06-21T23:00Z'), ...svalbard, 30).period, 'day');
	assert.equal(sun.bySun(at('2026-12-21T12:00Z'), ...svalbard, 30).period, 'night');
});

test('fixed times work on both sides of midnight', () => {
	const local = (hours, minutes = 0) => new Date(2026, 0, 15, hours, minutes).getTime();
	const check = (now, day, night) => {
		const { period, until } = sun.byClock(now, day * 60, night * 60);
		return [period, until];
	};
	assert.deepEqual(check(local(12), 7, 19), ['day', local(19)]);
	assert.deepEqual(check(local(3), 7, 19), ['night', local(7)]);
	assert.deepEqual(check(local(23), 7, 19), ['night', local(31)]);
	assert.deepEqual(check(local(0, 30), 7, 1), ['day', local(1)]);
});

test('a time zone gives a place', () => {
	const table =
		'# comment\nCA,BS\t+4339-07923\tAmerica/Toronto\tmost areas\nAU\t-335200+1511300\tAustralia/Sydney\n';
	const [north, east] = sun.zonePlace(table, 'America/Toronto');
	assert.ok(Math.abs(north - 43.65) < 0.01 && Math.abs(east + 79.383) < 0.01);
	assert.ok(sun.zonePlace(table, 'Australia/Sydney')[0] < -33.8);
	assert.equal(sun.zonePlace(table, 'Etc/UTC'), null);
});

test('every palette in the settings has a light and a dark theme and wallpaper', () => {
	const scenes = wallpaperIds();
	const schema = JSON.parse(read('settings-schema.json'));
	for (const key of ['day-palette', 'night-palette']) {
		for (const palette of Object.values(schema[key].options)) {
			for (const period of ['day', 'night']) {
				assert.ok(sun.themeName(palette, period) in cinnamonVariants, `${palette} ${period}`);
				assert.ok(scenes.includes(sun.sceneName(palette, period)), `${palette} ${period}`);
			}
		}
	}
	// Cinnamon's settings window does not open if a number has an option its widget does not take
	const known = 'type default min max step units description tooltip dependency indent page'.split(
		' ',
	);
	for (const [key, item] of Object.entries(schema).filter(([, { type }]) => type === 'spinbutton'))
		for (const option of Object.keys(item)) assert.ok(known.includes(option), `${key}: ${option}`);
	// Every setting the applet binds is in the schema
	const applet = read('applet.js');
	const bound = [...applet.matchAll(/(?:settings\.bind\(|^\t\t\t\[)'([\w-]+)'/gm)].map(
		([, key]) => key,
	);
	assert.ok(bound.length >= 12);
	for (const key of bound) assert.ok(key in schema, key);
});

test('the icon is there in both forms, with the PNG at 96 px', () => {
	assert.match(read('icon.svg'), /<svg [^>]*viewBox="0 0 48 48"/);
	const png = readFileSync(new URL('icon.png', folder));
	assert.equal(png.toString('latin1', 1, 4), 'PNG');
	assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [96, 96]);
});
