// A panel applet that changes between the light and the dark Afterglow theme with the sun
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

const Applet = imports.ui.applet;
const Extension = imports.ui.extension;
const Main = imports.ui.main;
const Mainloop = imports.mainloop;
const Settings = imports.ui.settings;
const { Gio, GLib } = imports.gi;
const ByteArray = imports.byteArray;

const Sun = Extension.getCurrentExtension().imports.sun;

const UUID = 'day-night@liminalhq.ca';
const ICONS = { day: 'xsi-weather-clear-symbolic', night: 'xsi-weather-clear-night-symbolic' };
const MODE = { day: 'prefer-light', night: 'prefer-dark' };
// A look at the clock each minute also covers sleep, a new time zone and a changed clock
const EVERY = 60;

const isInstalled = (theme) =>
	[
		`${GLib.get_home_dir()}/.themes`,
		`${GLib.get_user_data_dir()}/themes`,
		...GLib.get_system_data_dirs().map((folder) => `${folder}/themes`),
	].some((folder) => GLib.file_test(`${folder}/${theme}/index.theme`, GLib.FileTest.EXISTS));

// Settings of a program that may not be installed
const optionalSettings = (schema) =>
	Gio.SettingsSchemaSource.get_default().lookup(schema, true)
		? new Gio.Settings({ schema_id: schema })
		: null;

class DayNight extends Applet.IconApplet {
	constructor(metadata, orientation, panelHeight, instanceId) {
		super(orientation, panelHeight, instanceId);
		this.desktop = new Gio.Settings({ schema_id: 'org.cinnamon.desktop.interface' });
		this.shell = new Gio.Settings({ schema_id: 'org.cinnamon.theme' });
		this.portal = optionalSettings('org.x.apps.portal');
		this.editor = optionalSettings('org.x.editor.preferences.editor');
		this.night = optionalSettings('org.cinnamon.settings-daemon.plugins.color');

		this.settings = new Settings.AppletSettings(this, UUID, instanceId);
		// A new schedule also ends what a click was holding for the old one
		const again = () => {
			this.held = '';
			this.update(false);
		};
		const restyle = () => this.update(true);
		this.settings.bind('day-palette', 'dayPalette', restyle);
		this.settings.bind('night-palette', 'nightPalette', restyle);
		for (const [key, property] of [
			['schedule', 'schedule'],
			['after-sunset', 'afterSunset'],
			['day-start', 'dayStart'],
			['night-start', 'nightStart'],
			['own-place', 'ownPlace'],
			['latitude', 'latitude'],
			['longitude', 'longitude'],
		]) {
			this.settings.bind(key, property, again);
		}
		// What the applet last did, kept so that a restart does not undo a choice made since
		this.settings.bind('applied', 'applied');
		this.settings.bind('held', 'held');
		this.settings.bind('held-until', 'heldUntil');

		this.update(false);
		this.timer = Mainloop.timeout_add_seconds(EVERY, () => {
			this.update(false);
			return true;
		});
	}

	// The place for the sunset: the one in the settings, the one Night Light last found, or the time zone's
	place() {
		if (this.ownPlace) return [this.latitude, this.longitude];
		if (this.night) {
			const found = this.night.get_value('night-light-last-coordinates').deep_unpack();
			if (Math.abs(found[0]) <= 90 && Math.abs(found[1]) <= 180) return found;
		}
		try {
			const [, table] = GLib.file_get_contents('/usr/share/zoneinfo/zone1970.tab');
			const zone = GLib.TimeZone.new_local().get_identifier();
			return Sun.zonePlace(ByteArray.toString(table), zone);
		} catch (error) {
			return null;
		}
	}

	scheduled(now) {
		if (this.schedule === 'manual') return null;
		const place = this.schedule === 'sun' ? this.place() : null;
		if (place) return Sun.bySun(now, place[0], place[1], this.afterSunset);
		const minutes = (time) => time.h * 60 + time.m;
		return Sun.byClock(now, minutes(this.dayStart), minutes(this.nightStart));
	}

	// Change the theme only when the period changes, so a theme chosen by hand in System Settings stays
	// until the next sunrise or sunset
	update(restyle) {
		const now = Date.now();
		const plan = this.scheduled(now);
		if (this.held && plan && now >= this.heldUntil) this.held = '';
		const period = this.held || (plan ? plan.period : this.applied || 'night');
		if (restyle || period !== this.applied) this.apply(period);
		const until = plan ? (this.held ? this.heldUntil : plan.until) : null;
		this.show(this.applied || period, until);
	}

	apply(period) {
		const theme = Sun.themeName(period === 'day' ? this.dayPalette : this.nightPalette, period);
		if (!isInstalled(theme)) {
			if (this.missing !== theme)
				Main.notify('Afterglow Day and Night', `The theme ${theme} is not installed.`);
			this.missing = theme;
			return;
		}
		this.missing = null;
		this.desktop.set_string('gtk-theme', theme);
		this.shell.set_string('name', theme);
		if (this.portal) this.portal.set_string('color-scheme', MODE[period]);
		// The text editor follows only if it already uses an Afterglow scheme
		if (this.editor && /^afterglow-(dark|light)$/.test(this.editor.get_string('scheme')))
			this.editor.set_string('scheme', period === 'day' ? 'afterglow-light' : 'afterglow-dark');
		this.applied = period;
	}

	show(period, until) {
		this.set_applet_icon_symbolic_name(ICONS[period]);
		const clock = this.desktop.get_boolean('clock-use-24h') ? '%H:%M' : '%-I:%M %p';
		const time = until
			? ` until ${GLib.DateTime.new_from_unix_local(Math.round(until / 1000)).format(clock)}`
			: '';
		const [name, other] = period === 'day' ? ['Light', 'dark'] : ['Dark', 'light'];
		this.set_applet_tooltip(`${name}${time}. Click for ${other}.`);
	}

	// A click holds the other theme until the next change that the schedule would make anyway
	on_applet_clicked() {
		const plan = this.scheduled(Date.now());
		const period = this.applied === 'day' ? 'night' : 'day';
		this.held = plan && plan.period === period ? '' : period;
		this.heldUntil = plan ? plan.until : 0;
		this.update(false);
	}

	on_applet_removed_from_panel() {
		Mainloop.source_remove(this.timer);
		this.settings.finalize();
	}
}

function main(metadata, orientation, panelHeight, instanceId) {
	return new DayNight(metadata, orientation, panelHeight, instanceId);
}
