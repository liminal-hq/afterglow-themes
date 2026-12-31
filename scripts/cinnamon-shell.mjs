// Write the Cinnamon shell stylesheet (panel, menus, calendar, notifications, dialogs) and the SVG art it uses
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { mix } from './colour.mjs';

// Cinnamon's own stylesheet, loaded at run time. Afterglow only restyles it, so sizes and any class
// a later Cinnamon adds keep working, and none of that file is copied here.
export const BASE_SHEET = '/usr/share/cinnamon/theme/cinnamon.css';

const svg = (w, h, body) =>
	`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>\n`;

// The shell's gradients have two stops and no radial falloff to transparent, so the corner glows and
// the panel's horizon are pictures
const glow = (t, w, h, cx, cy, rx, ry) => {
	const [colour, strength] = t.glow;
	return svg(
		w,
		h,
		`<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(${cx} ${cy}) scale(${rx} ${ry})"><stop offset="0" stop-color="${colour}" stop-opacity="${strength}"/><stop offset="0.5" stop-color="${colour}" stop-opacity="${strength * 0.38}"/><stop offset="1" stop-color="${colour}" stop-opacity="0"/></radialGradient></defs><rect width="${w}" height="${h}" fill="url(#g)"/>`,
	);
};

// The panel while its settings are open: tinted enough to notice, and still a ground for its own text
export const panelHighlight = (t) => mix(t.panelBase, t.gold, t.mode === 'dark' ? 0.22 : 0.36);

const horizon = () =>
	svg(
		900,
		1,
		'<defs><linearGradient id="h"><stop offset="0" stop-color="#ffaa40"/><stop offset="0.2" stop-color="#f43f5e" stop-opacity="0.65"/><stop offset="0.52" stop-color="#a78bfa" stop-opacity="0.28"/><stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></linearGradient></defs><rect width="900" height="1" fill="url(#h)"/>',
	);

const chevron = (colour, d) =>
	svg(
		16,
		16,
		`<path d="${d}" fill="none" stroke="${colour}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>`,
	);
const LEFT = 'M10 3.5L5.5 8l4.5 4.5';
const RIGHT = 'M6 3.5L10.5 8 6 12.5';

const toggle = (t, on) =>
	svg(
		46,
		26,
		`<rect x="0.5" y="0.5" width="45" height="25" rx="12.5" fill="${on ? t.gold : t.track}" stroke="${on ? t.mark : t.edge}"/><circle cx="${on ? 33 : 13}" cy="13" r="10" fill="${on && t.mode === 'dark' ? t.goldInk : t.knob}"/>`,
	);
const check = (t, on, round) => {
	const box = `<rect x="1.75" y="1.75" width="16.5" height="16.5" rx="${round ? 8.25 : 4.5}" fill="${on ? t.gold : t.entry}" stroke="${on ? t.mark : t.thumb}" stroke-width="1.5"/>`;
	const mark = round
		? `<circle cx="10" cy="10" r="4" fill="${t.goldInk}"/>`
		: `<path d="M5.6 10.3l3 3 5.8-6.4" fill="none" stroke="${t.goldInk}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`;
	return svg(20, 20, on ? box + mark : box);
};

export const shellArt = (t) => ({
	// Art is scaled to cover its box and anchored at the top left. The menu's is far wider than any
	// menu, so it always scales by height and keeps its bottom-left corner. The calendar's has the
	// proportions of the calendar with its event list.
	'glow-menu.svg': glow(t, 1200, 430, 0, 430, 380, 270),
	'glow-calendar.svg': glow(t, 632, 408, 632, 408, 330, 230),
	'glow-notification.svg': glow(t, 460, 140, 460, 0, 240, 120),
	'horizon.svg': horizon(),
	'arrow-left.svg': chevron(t.muted, LEFT),
	'arrow-left-hover.svg': chevron(t.goldText, LEFT),
	'arrow-right.svg': chevron(t.muted, RIGHT),
	'arrow-right-hover.svg': chevron(t.goldText, RIGHT),
	'toggle-on.svg': toggle(t, true),
	'toggle-off.svg': toggle(t, false),
	'checkbox-on.svg': check(t, true, false),
	'checkbox-off.svg': check(t, false, false),
	'radio-on.svg': check(t, true, true),
	'radio-off.svg': check(t, false, true),
	'close.svg': svg(
		26,
		26,
		`<circle cx="13" cy="13" r="12" fill="${t.danger}"/><path d="M9 9l8 8M17 9l-8 8" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>`,
	),
});

// Prefix every selector of a list with the same states
const each = (selectors, state = '') => selectors.map((s) => s + state).join(', ');

// How strongly a selector binds: ids, then classes and states, then element names
export const specificity = (selector) => {
	const count = (pattern) => (selector.match(pattern) ?? []).length;
	return count(/#[\w-]+/g) * 10000 + count(/[.:][\w-]+/g) * 100 + count(/(^|[\s>])[A-Za-z][\w-]*/g);
};

// When several selectors of one rule match, Cinnamon gives the rule the weight of the last match and
// not of the strongest, so a strong selector followed by a weak one loses to Cinnamon's own rule.
// Every list is therefore written weakest first.
export const orderSelectors = (css) =>
	css.replace(
		/^([^@/\n{}][^{}\n]*) \{/gm,
		(_, list) =>
			`${list
				.split(', ')
				.sort((a, b) => specificity(a) - specificity(b))
				.join(', ')} {`,
	);

export const shellCss = (t) => {
	const entries = [
		'#menu-search-entry',
		'#appmenu-search-entry',
		'.expo-workspaces-name-entry',
		'.prompt-dialog-password-entry',
		'.run-dialog-entry',
	];
	const buttons = [
		'.notification-icon-button',
		'.notification-button',
		'.icon-button',
		'.button',
		'.sound-player StButton',
	];
	const flat = [
		'.hover-click-lock-button',
		'.hover-click-button',
		'.polkit-dialog-user-combo',
		'.icon-button.flat',
		'.button.flat',
		'.sound-player StButton:small',
	];
	const panels = ['.panel-top', '.panel-bottom', '.panel-left', '.panel-right'];
	const popups = [
		'.popup-menu-content',
		'.popup-combo-menu',
		'.grouped-window-list-thumbnail-menu',
	];
	const listItems = ['.grouped-window-list-item-box', '.window-list-item-box'];
	const osds = [
		'.resize-popup',
		'.workspace-switch-osd',
		'.info-osd',
		'.media-keys-osd',
		'#LookingGlassDialog',
	];

	return orderSelectors(`/* ${t.label} for Cinnamon: generated by afterglow-themes (scripts/build-cinnamon.mjs), do not edit. */
@import url("${BASE_SHEET}");

stage { color: ${t.ink}; }

/* Panel: near the ground colour, with the horizon as its only light */
${each(panels)} { color: ${t.ink}; background-color: ${t.panel}; font-weight: normal; }
.panel-bottom { background-image: url("horizon.svg"); background-position: 0 0; background-size: 900px 1px; box-shadow: inset 0 1px ${t.panelLine}; }
.panel-top { box-shadow: inset 0 -1px ${t.panelLine}; }
.panel-left { box-shadow: inset -1px 0 ${t.panelLine}; }
.panel-right { box-shadow: inset 1px 0 ${t.panelLine}; }
#panel:highlight { background-color: ${panelHighlight(t)}; }
.panelLeft:dnd, .panelCenter:dnd, .panelRight:dnd { background-color: ${t.active}; }
.applet-box { border-radius: 8px; transition-duration: 150ms; }
.applet-box:hover { background-color: ${t.hover}; }
.applet-box:checked { background-color: ${t.active}; }
.applet-box:highlight { background-color: ${t.activeHover}; }
.applet-label { font-weight: normal; color: ${t.ink}; }
.applet-separator-line, .applet-separator-line-vertical { background: ${t.panelLine}; }
.applet-cornerbar { background-color: ${t.hover}; border-color: ${t.panelLine}; }
.applet-cornerbar-box:hover > .applet-cornerbar { background-color: ${t.active}; }
.panel-launchers .launcher { border-radius: 8px; transition-duration: 150ms; }
.panel-launchers .launcher:hover { background-color: ${t.hover}; }
.system-status-icon { color: ${t.ink}; }

/* Windows on the panel: gold marks the active one */
${each(listItems)} { color: ${t.muted}; border-color: transparent; border-radius: 8px; transition-duration: 150ms; }
${each(listItems, ':hover')} { color: ${t.ink}; background-color: ${t.hover}; }
.grouped-window-list-item-box:active { border-color: ${t.thumb}; }
${each(listItems, ':focus')} { color: ${t.ink}; background-color: ${t.active}; border-color: ${t.gold}; }
${each(listItems, ' .progress')} { background-color: ${t.activeHover}; }
.grouped-window-list-item-demands-attention, .window-list-item-demands-attention { color: ${t.ink}; background-color: ${t.activeHover}; }
.grouped-window-list-badge { background-color: ${t.control}; color: ${t.ink}; }
.grouped-window-list-notifications-badge { background-color: ${t.gold}; color: ${t.goldInk}; }
.grouped-window-list-thumbnail-alert { background: ${t.activeHover}; }
.grouped-window-list-thumbnail-menu .item-box { border-radius: 8px; }
.grouped-window-list-thumbnail-menu .item-box:outlined { border-color: ${t.gold}; }
.grouped-window-list-thumbnail-menu .item-box:selected { background-color: ${t.hover}; }
.grouped-window-list-thumbnail-menu .separator { background-color: ${t.popupLine}; }
.grouped-window-list-scrollbox-button:hover { background-color: ${t.hover}; color: ${t.ink}; }
.grouped-window-list-scrollbox-button:active { background-color: ${t.active}; color: ${t.ink}; }
.window-list-box:highlight { background-color: ${t.active}; }
.window-list-preview { color: ${t.ink}; background-color: ${t.popup}; border-color: ${t.popupEdge}; border-radius: 14px; box-shadow: 0 6px 20px ${t.shadow}; }

/* Workspace switcher */
.workspace-button { color: ${t.muted}; background-color: transparent; border-color: ${t.panelLine}; border-radius: 6px; }
.workspace-button:hover { background-color: ${t.hover}; }
.workspace-button:outlined, .workspace-button:outlined:hover { color: ${t.goldText}; background-color: ${t.active}; }
.workspace-button:shaded { background-color: transparent; }
.workspace-graph .workspace { background-color: ${t.hover}; border-color: ${t.popupLine}; }
.workspace-graph .workspace:active { border-color: ${t.gold}; }
.workspace-graph .workspace .windows, .workspace-graph .workspace:active .windows { -active-window-background: ${t.activeHover}; -active-window-border: ${t.gold}; -inactive-window-background: ${t.hover}; -inactive-window-border: ${t.popupEdge}; }

/* Menus and pop-ups */
.menu { color: ${t.ink}; }
${each(popups)} { color: ${t.ink}; background-color: ${t.popup}; border: 1px solid ${t.popupEdge}; border-radius: 14px; box-shadow: 0 6px 20px ${t.shadow}; }
.popup-menu-item, .popup-combobox-item { border-radius: 7px; color: ${t.ink}; }
.popup-menu-item:active { color: ${t.selectInk}; background-color: ${t.select}; }
.popup-menu-item:insensitive { color: ${t.dim}; }
.popup-sub-menu { border-color: transparent; background-color: ${t.hover}; }
.popup-sub-menu .popup-menu-item { background-color: transparent; }
.popup-sub-menu .popup-menu-item:active { color: ${t.selectInk}; background-color: ${t.select}; }
.popup-separator-menu-item, .separator { -gradient-start: ${t.popupLine}; -gradient-end: ${t.popupLine}; }
.popup-device-menu-item, .popup-device-menu-item:insensitive, .popup-device-menu-item .popup-inactive-menu-item { color: ${t.ink}; }
.wireless-active:insensitive { color: ${t.error}; }
.popup-slider-menu-item, .slider, .sound-player .slider { -slider-background-color: ${t.track}; -slider-active-background-color: ${t.mark}; }
.device-box .device-icon, .device-box .device-labels .primary-label { color: ${t.ink}; }
.device-box .device-labels .status-label { color: ${t.muted}; }
.sound-player-overlay { background-color: ${t.popup}; }

/* Main menu: the sun is in the panel's corner, so the light falls from there */
.appmenu-background .popup-menu-content { background-image: url("glow-menu.svg"); background-size: cover; background-position: 0 0; }
.appmenu-sidebar { background-color: transparent; border-color: ${t.popupLine}; border-radius: 14px 0 0 14px; }
.appmenu-sidebar-button, .appmenu-application-button, .appmenu-application-button-selected, .appmenu-category-button, .appmenu-category-button-selected { border-radius: 7px; }
.appmenu-sidebar-button:hover { background-color: ${t.hover}; border-color: transparent; }
.appmenu-category-button { color: ${t.muted}; }
.appmenu-category-button:hover { background-color: ${t.hover}; }
.appmenu-category-button-selected { color: ${t.goldText}; background-color: ${t.hover}; font-weight: bold; }
.appmenu-category-button-greyed { color: ${t.dim}; }
.appmenu-application-button { color: ${t.ink}; }
.appmenu-application-button-selected { color: ${t.selectInk}; background-color: ${t.select}; }
.appmenu-application-button-description { color: ${t.muted}; }
.appmenu-application-button-selected .appmenu-application-button-description { color: ${t.selectInk}; }
.appmenu-system-button, .appmenu-sidebar .appmenu-system-button, .appmenu-sidebar .appmenu-system-button-shutdown, .appmenu-system-button-shutdown { color: ${t.ink}; background-color: ${t.hover}; border-color: transparent; }
.appmenu-system-button-lock:hover, .appmenu-system-button-logout:hover, .appmenu-sidebar .appmenu-system-button-lock:hover, .appmenu-sidebar .appmenu-system-button-logout:hover { background-color: ${t.active}; }
.appmenu-system-button-shutdown:hover, .appmenu-sidebar .appmenu-system-button-shutdown:hover { color: #ffffff; background-color: ${t.danger}; }
.menu-favorites-box { background-color: transparent; border-color: ${t.popupLine}; }
.menu-favorites-button:hover, .menu-category-button:hover { background-color: ${t.hover}; }
.menu-category-button-selected { color: ${t.goldText}; background-color: ${t.hover}; }
.menu-application-button-selected { color: ${t.selectInk}; background-color: ${t.select}; }
.menu-category-button-greyed, .menu-selected-app-description { color: ${t.dim}; }

/* Entries */
${each(entries)} { color: ${t.ink}; background-color: ${t.hover}; border-color: ${t.popupEdge}; caret-color: ${t.mark}; selected-color: ${t.selectInk}; selection-background-color: ${t.select}; -st-progress-color: ${t.mark}; }
${each(entries, ':focus')} { color: ${t.ink}; background-color: ${t.hover}; border-color: ${t.mark}; }
${each(entries, ':insensitive')} { color: ${t.dim}; background-color: transparent; }
${each(entries, ' StLabel.hint-text')} { color: ${t.muted}; }
${each(entries, ' StIcon.peek-password')} { color: ${t.muted}; }

/* Buttons */
${each(buttons)} { color: ${t.ink}; background-color: ${t.control}; }
${each(buttons, ':focus')} { color: ${t.ink}; background-color: ${t.control}; box-shadow: inset 0 0 0 2px ${t.mark}; }
${each(buttons, ':hover')} { color: ${t.ink}; background-color: ${t.controlHover}; }
${each(buttons, ':active')} { color: ${t.selectInk}; background-color: ${t.select}; }
${each(buttons, ':insensitive')} { color: ${t.dim}; background-color: transparent; }
${each(flat)} { color: ${t.ink}; background-color: transparent; }
${each(flat, ':focus')} { color: ${t.ink}; background-color: transparent; box-shadow: inset 0 0 0 2px ${t.mark}; }
${each(flat, ':hover')} { color: ${t.ink}; background-color: ${t.hover}; }
${each(flat, ':active')} { color: ${t.ink}; background-color: ${t.press}; }
${each(flat, ':checked')} { color: ${t.goldInk}; background-color: ${t.gold}; }
${each(flat, ':insensitive')} { color: ${t.dim}; background-color: transparent; }
.toggle-switch { background-image: url("toggle-off.svg"); }
.toggle-switch:checked { background-image: url("toggle-on.svg"); }
.check-box StBin, .check-box:focus StBin { background-image: url("checkbox-off.svg"); }
.check-box:checked StBin, .check-box:focus:checked StBin { background-image: url("checkbox-on.svg"); }
.radiobutton StBin, .radiobutton:focus StBin { background-image: url("radio-off.svg"); }
.radiobutton:checked StBin, .radiobutton:focus:checked StBin { background-image: url("radio-on.svg"); }

/* Dialogs: gold is the default action, rose the destructive one */
.lightbox { background-color: rgba(5, 5, 7, 0.55); }
.dialog { color: ${t.ink}; background-color: ${t.popup}; border-color: ${t.popupEdge}; border-radius: 14px; }
.dialog .dialog-button { color: ${t.ink}; background-color: ${t.control}; border-radius: 8px; }
.dialog .dialog-button:hover { color: ${t.ink}; background-color: ${t.controlHover}; }
.dialog .dialog-button:focus { color: ${t.ink}; background-color: ${t.control}; box-shadow: inset 0 0 0 2px ${t.mark}; }
.dialog .dialog-button:active, .dialog .dialog-button:checked { color: ${t.selectInk}; background-color: ${t.select}; }
.dialog .dialog-button:insensitive { color: ${t.dim}; background-color: ${t.hover}; }
.dialog .dialog-button:default { color: ${t.goldInk}; background-color: ${t.gold}; border-radius: 8px; }
.dialog .dialog-button:hover:default, .dialog .dialog-button:active:default, .dialog .dialog-button:checked:default { color: ${t.goldInk}; background-color: ${t.goldHover}; }
.dialog .dialog-button:destructive-action { color: #ffffff; background-color: ${t.danger}; border-radius: 8px; }
.dialog .dialog-button:hover:destructive-action, .dialog .dialog-button:active:destructive-action, .dialog .dialog-button:checked:destructive-action { color: #ffffff; background-color: ${t.dangerHover}; }
.dialog .dialog-button:insensitive:default, .dialog .dialog-button:insensitive:destructive-action { color: ${t.dim}; background-color: ${t.hover}; border-color: transparent; }
.dialog-list .dialog-list-box .dialog-list-item:hover { background-color: ${t.hover}; }
.dialog-list .dialog-list-box .dialog-list-item:selected { color: ${t.selectInk}; background-color: ${t.select}; }
.dialog-list .dialog-list-box .dialog-list-item .dialog-list-item-description { color: ${t.muted}; }
.autorun-dialog .dialog-content-box .dialog-list .dialog-list-box, .processes-dialog .dialog-content-box .dialog-list .dialog-list-box { background-color: ${t.hover}; }
.end-session-dialog .dialog-list .dialog-list-title { color: ${t.goldText}; background-color: ${t.active}; }
.run-dialog-description { color: ${t.muted}; }
.run-dialog-description.error, .prompt-dialog-error-label { color: ${t.error}; }
.caps-lock-warning-label { color: ${t.warning}; }
.cinnamon-link, .cinnamon-link:hover { color: ${t.link}; }
.polkit-dialog-user-combo:insensitive, .user-widget.vertical .user-widget-label, .user-icon { color: ${t.ink}; }
.hover-click-button:checked, .hover-click-button:checked:hover { color: ${t.goldInk}; background-color: ${t.gold}; }
.hover-click-separator { background-color: ${t.popupLine}; }

/* Calendar: today is the sun */
.calendar-background .popup-menu-content { background-image: url("glow-calendar.svg"); background-size: cover; background-position: 0 0; }
.calendar-events-main-box { border-color: ${t.popupLine}; }
.calendar-today-home-button, .calendar-today-home-button-enabled { color: ${t.ink}; border-radius: 8px; }
.calendar-today-home-button:hover, .calendar-today-home-button-enabled:hover { background-color: ${t.hover}; }
.calendar-change-month-back, .calendar-change-month-forward:rtl { background-image: url("arrow-left.svg"); }
.calendar-change-month-back:hover, .calendar-change-month-forward:rtl:hover { background-image: url("arrow-left-hover.svg"); }
.calendar-change-month-forward, .calendar-change-month-back:rtl { background-image: url("arrow-right.svg"); }
.calendar-change-month-forward:hover, .calendar-change-month-back:rtl:hover { background-image: url("arrow-right-hover.svg"); }
.calendar-day-base { color: ${t.ink}; }
.calendar-day-base:hover { background-color: ${t.hover}; }
.calendar-day-heading { color: ${t.dim}; }
.calendar-work-day, .calendar-nonwork-day { color: ${t.ink}; }
.calendar-other-month-day { color: ${t.dim}; }
.calendar-not-today:selected { color: ${t.selectInk}; background-color: ${t.select}; }
.calendar-today, .calendar-today:hover, .calendar-today:selected { color: ${t.goldInk}; background-color: ${t.gold}; font-weight: bold; box-shadow: 0 0 8px rgba(255, 170, 64, 0.6); }
.calendar-events-no-events-button, .calendar-event-summary, .calendar-event-countdown { color: ${t.muted}; }
.calendar-events-no-events-button:hover { color: ${t.ink}; }
.calendar-events-no-events-icon, .calendar-event-time-past { color: ${t.dim}; }
.calendar-event-button:hover { background-color: ${t.hover}; border-color: transparent; }
.calendar-event-time-present, .calendar-event-time-future { color: ${t.ink}; }
.calendar-event-time-present:all-day { color: ${t.link}; }
.calendar-event-countdown:soon { color: ${t.warning}; }
.calendar-event-countdown:imminent { color: ${t.error}; }
.calendar-event-countdown:current { color: ${t.success}; }

/* Notifications and on-screen displays */
#notification { color: ${t.ink}; background-color: ${t.popup}; background-image: url("glow-notification.svg"); background-size: cover; background-position: 0 0; border-color: ${t.popupEdge}; border-radius: 14px; padding: 16px; box-shadow: 0 6px 20px ${t.shadow}; }
#notification.multi-line-notification { color: ${t.ink}; }
${each(osds)} { color: ${t.ink}; background-color: ${t.popup}; border-color: ${t.popupEdge}; }
.media-keys-osd .level { -barlevel-background-color: ${t.track}; -barlevel-active-background-color: ${t.mark}; -barlevel-amplify-color: ${t.error}; }
.media-keys-osd .level-bar { background-color: ${t.mark}; }
.workspace-switch-osd-indicator { background-color: ${t.track}; }
.workspace-switch-osd-indicator:active { background-color: ${t.mark}; }
#Tooltip { color: ${t.tooltipInk}; background-color: ${t.tooltip}; border-color: ${t.edge}; border-radius: 7px; padding: 8px 12px; }

/* Alt-Tab, Expo and Scale */
.switcher-list { color: ${t.ink}; background-color: ${t.popup}; border-color: ${t.popupEdge}; border-radius: 14px; box-shadow: 0 6px 20px ${t.shadow}; }
.switcher-list .item-box:outlined { border-color: ${t.gold}; }
.switcher-list .item-box:selected { color: ${t.selectInk}; background-color: ${t.select}; border-color: transparent; }
.switcher-arrow { color: ${t.ink}; }
.thumbnail-scroll-gradient-left { background-gradient-start: ${t.popupBase}; background-gradient-end: rgba(0, 0, 0, 0); }
.thumbnail-scroll-gradient-right { background-gradient-start: rgba(0, 0, 0, 0); background-gradient-end: ${t.popupBase}; }
.tile-preview { background-color: ${t.active}; border-color: ${t.gold}; }
.expo-background { background-color: ${t.window}; }
.expo-workspace-thumbnail-frame { border-color: ${t.edge}; }
.expo-workspace-thumbnail-frame#active { border-color: ${t.gold}; }
.workspace-close-button, .window-close { background-image: url("close.svg"); }
.window-border { border-color: ${t.gold}; }
.window-caption { color: ${t.ink}; background-color: ${t.popup}; border-color: ${t.popupEdge}; }
.window-caption:focus { color: ${t.selectInk}; background-color: ${t.select}; }

/* Everything else that carries Cinnamon's blue or grey */
StScrollBar StBin#trough { background-color: transparent; }
StScrollBar StButton#vhandle, StScrollBar StButton#hhandle { background-color: ${t.thumb}; }
StScrollBar StButton#vhandle:hover, StScrollBar StButton#hhandle:hover { background-color: ${t.mark}; }
.placeholder .placeholder-icon, .placeholder .placeholder-label, .placeholder .placeholder-description { color: ${t.dim}; }
.desklet-with-borders, .desklet-with-borders-and-header, .desklet-header, .photoframe-box { color: ${t.ink}; background-color: ${t.popup}; border-color: ${t.popupEdge}; }
.desklet:highlight { border-color: ${t.gold}; }
.desklet-drag-placeholder, .magnifier-zoom-region { border-color: ${t.gold}; }
.ripple-pointer-location { background-color: ${t.gold}; box-shadow: 0 0 6px 2px rgba(255, 170, 64, 0.6); }
.candidate-popup-boxpointer { -arrow-background-color: ${t.popupBase}; -arrow-border-color: ${t.edge}; }
.candidate-index { color: ${t.muted}; }
.candidate-box { color: ${t.ink}; }
.candidate-box:selected, .candidate-box:hover { color: ${t.selectInk}; background-color: ${t.select}; }
#virtual-keyboard { background-color: ${t.window}; }
.vkeyboard-key, .vkeyboard-key:focus { color: ${t.ink}; background-color: ${t.control}; border-color: ${t.edge}; }
.vkeyboard-key:hover, .vkeyboard-key:checked { color: ${t.ink}; background-color: ${t.controlHover}; }
.vkeyboard-key:active { color: ${t.selectInk}; background-color: ${t.select}; }
.vkeyboard-key.enter-key { color: ${t.goldInk}; background-color: ${t.gold}; }
.vkeyboard-subkeys { color: ${t.ink}; -arrow-background-color: ${t.popupBase}; -arrow-border-color: ${t.edge}; }
`);
};
