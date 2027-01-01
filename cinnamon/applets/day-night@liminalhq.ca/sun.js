// Work out when the day theme and the night theme apply, from the sun or from fixed times
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

// Cinnamon reads this file as a module and only sees names declared with `var` or `function`. It
// uses nothing of Cinnamon's, so the tests can run it in Node.

var MINUTE = 60 * 1000;
var DAY = 24 * 60 * MINUTE;

var RADIAN = Math.PI / 180;
var sin = (degrees) => Math.sin(degrees * RADIAN);
var cos = (degrees) => Math.cos(degrees * RADIAN);

// 1 January 2000, 12:00 UTC, which the sunrise equation counts days from
var EPOCH = Date.UTC(2000, 0, 1, 12);

// Sunrise and sunset around the solar noon of one day, in milliseconds, by the standard sunrise
// equation, which is right to a few minutes. Near the poles there may be neither: then `always` says
// whether it is day or night.
function sunTimes(day, latitude, longitude) {
	const mean = day - longitude / 360;
	const anomaly = 357.5291 + 0.98560028 * mean;
	const centre = 1.9148 * sin(anomaly) + 0.02 * sin(2 * anomaly) + 0.0003 * sin(3 * anomaly);
	const ecliptic = anomaly + centre + 180 + 102.9372;
	const noon = EPOCH + (mean + 0.0053 * sin(anomaly) - 0.0069 * sin(2 * ecliptic)) * DAY;
	const sinTilt = sin(ecliptic) * sin(23.4397);
	const cosTilt = Math.sqrt(1 - sinTilt * sinTilt);
	// The sun's upper edge touches the horizon when its centre is 0.833 degrees below
	const cosHalf = (sin(-0.833) - sin(latitude) * sinTilt) / (cos(latitude) * cosTilt);
	if (cosHalf <= -1) return { always: 'day' };
	if (cosHalf >= 1) return { always: 'night' };
	const half = (Math.acos(cosHalf) / RADIAN / 360) * DAY;
	return { sunrise: noon - half, sunset: noon + half };
}

// The period at a moment, and when it ends, from a list of [time, period that starts then]
function fromChanges(now, changes) {
	const sorted = changes.sort((a, b) => a[0] - b[0]);
	const past = sorted.filter(([time]) => time <= now);
	const next = sorted.find(([time]) => time > now);
	return { period: past[past.length - 1][1], until: next[0] };
}

// By the sun: day from sunrise, and night from `after` minutes past sunset
function bySun(now, latitude, longitude, after) {
	const today = Math.round((now - EPOCH) / DAY + longitude / 360);
	const around = [-2, -1, 0, 1, 2].map((offset) => sunTimes(today + offset, latitude, longitude));
	const changes = [];
	for (const { always, sunrise, sunset } of around) {
		if (always) continue;
		const night = sunset + after * MINUTE;
		changes.push([sunrise, 'day'], [night, 'night']);
	}
	const known = changes.some(([time]) => time <= now) && changes.some(([time]) => time > now);
	// Midnight sun or polar night: look again in an hour
	if (!known) return { period: around[2].always || 'day', until: now + 60 * MINUTE };
	return fromChanges(now, changes);
}

// By the clock: both times are in minutes after local midnight
function byClock(now, dayStart, nightStart) {
	if (dayStart === nightStart) return { period: 'day', until: now + DAY };
	const at = (offset, minutes) => {
		const date = new Date(now);
		// Set the parts and not the milliseconds, so a change to or from summer time moves nothing
		return new Date(
			date.getFullYear(),
			date.getMonth(),
			date.getDate() + offset,
			0,
			minutes,
		).getTime();
	};
	const changes = [-1, 0, 1].flatMap((offset) => [
		[at(offset, dayStart), 'day'],
		[at(offset, nightStart), 'night'],
	]);
	return fromChanges(now, changes);
}

// A place from a time zone table such as zone1970.tab, where Toronto is `+4339-07923`. It is close
// enough for a sunset, and it needs no location service.
function zonePlace(table, zone) {
	const row = table.split('\n').find((line) => line[0] !== '#' && line.split('\t')[2] === zone);
	const parts =
		row && row.split('\t')[1].match(/^([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?$/);
	if (!parts) return null;
	const degrees = (sign, whole, minutes, seconds) =>
		(sign === '-' ? -1 : 1) * (Number(whole) + Number(minutes) / 60 + Number(seconds || 0) / 3600);
	return [degrees(...parts.slice(1, 5)), degrees(...parts.slice(5, 9))];
}

// The Afterglow wallpaper that goes with a palette and a period
function sceneName(palette, period) {
	return `afterglow-${palette.toLowerCase()}-${period === 'day' ? 'light' : 'dark'}-smooth`;
}

// The theme a palette uses for a period
function themeName(palette, period) {
	return `Afterglow-${palette}${period === 'day' ? '-Light' : ''}`;
}
