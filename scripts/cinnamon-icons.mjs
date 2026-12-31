// Map the Afterglow icon masters onto the icon names Linux desktops ask for, and draw the few they lack
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { mix } from './colour.mjs';
import { brand } from './palette.mjs';

// The theme covers what a desktop itself shows. An app's own logo is left to the app, and symbolic
// icons, which take the colour of the text around them, come from the theme it inherits.
export const ICON_THEME = 'Afterglow';
const INHERITS = 'Mint-Y,Adwaita,gnome,hicolor';

// Context, then master in `desktop/icons/svg/`, then every icon name it answers to
export const iconMap = {
	places: {
		folder:
			'folder inode-directory gtk-directory stock_folder folder-drag-accept org.xfce.panel.directorymenu',
		folderopen: 'folder-open folder-visiting',
		newfolder: 'folder-new',
		mydocs: 'folder-documents',
		mymusic: 'folder-music library-music',
		mypictures: 'folder-pictures',
		myvideos: 'folder-videos',
		'folder-download': 'folder-download folder-downloads',
		'folder-templates': 'folder-templates',
		sharedfolder: 'folder-publicshare',
		recent: 'folder-recent document-open-recent',
		network: 'folder-remote',
		explorer: 'folder-saved-search',
		favorites: 'user-bookmarks xapp-user-favorites',
		home: 'user-home folder-home folder_home gnome-fs-home',
		desktop: 'user-desktop desktop gnome-fs-desktop org.xfce.xfdesktop org.xfce.panel.showdesktop',
		recycle: 'user-trash',
		recyclefull: 'user-trash-full',
		server: 'network-server',
		lan: 'network-workgroup gtk-network',
		'afterglow-mark': 'start-here',
	},
	devices: {
		mycomputer: 'computer gnome-dev-computer',
		hdd: 'drive-harddisk harddrive gtk-harddisk gnome-dev-harddisk drive-harddisk-system',
		removable: 'drive-removable-media drive-harddisk-usb gnome-dev-harddisk-usb',
		'usb-key': 'drive-removable-media-usb media-removable',
		cd: 'drive-optical drive-cdrom',
		'cd-disc': 'media-optical media-cdrom media-optical-cd media-optical-dvd media-dvd',
		'cd-audio': 'media-cdrom-audio media-optical-cd-audio',
		'cd-r': 'media-cdr media-optical-recordable',
		'cd-rw': 'media-cdrw',
		'dvd-rw': 'media-dvdrw',
		'floppy-disk': 'media-floppy',
		'card-sd': 'media-flash media-flash-sd-mmc',
		camera: 'camera-photo camera',
		camcorder: 'camera-video camera-web',
		microphone: 'audio-input-microphone input-audio-microphone gnome-stock-mic stock_mic',
		mp3player: 'multimedia-player',
		phone: 'phone',
		devmouse: 'input-mouse mouse',
		kbdlayout: 'input-keyboard keyboard',
		joystick: 'input-gaming',
		monitor: 'video-display display',
		printer: 'printer printer1 stock_printers cups',
		'printer-net': 'printer-remote printer-network',
		scanner: 'scanner',
		modem: 'modem',
		netdrive: 'network-wired gnome-dev-ethernet nm-device-wired',
		battery5: 'battery',
		ramdisk: 'chardevice',
	},
	mimetypes: {
		text: 'text-plain text-x-generic text text-x-readme text-x-changelog text-x-copying text-markdown text-x-authors authors',
		doc: 'x-office-document document wordprocessing application-msword application-vnd.ms-word application-vnd.oasis.opendocument.text application-vnd.openxmlformats-officedocument.wordprocessingml.document',
		rtf: 'application-rtf text-richtext',
		chart:
			'x-office-spreadsheet office-spreadsheet text-csv text-spreadsheet application-vnd.ms-excel application-vnd.oasis.opendocument.spreadsheet application-vnd.openxmlformats-officedocument.spreadsheetml.sheet',
		slideshow:
			'x-office-presentation application-vnd.ms-powerpoint application-vnd.oasis.opendocument.presentation application-vnd.openxmlformats-officedocument.presentationml.presentation',
		image: 'image-x-generic image image-x-svg+xml image-svg+xml',
		audio: 'audio-x-generic audio-mpeg audio-x-mpegurl audio-x-playlist audio-x-mp3-playlist',
		video: 'video-x-generic media-video',
		archive:
			'package-x-generic application-zip application-gzip application-x-tar application-x-compressed-tar application-x-xz-compressed-tar application-x-7z-compressed application-vnd.rar application-x-rar',
		install: 'application-vnd.debian.binary-package application-x-deb application-x-rpm package',
		html: 'text-html html www text-htmlh',
		xmlfile:
			'application-xml text-xml application-json application-javascript application-x-javascript text-css text-x-source text-x-csrc text-x-c++src text-x-chdr text-x-python text-x-python3 text-x-java text-x-java-source text-x-go application-x-php application-x-ruby',
		batch: 'text-x-script application-x-shellscript shellscript',
		inifile: 'text-x-makefile text-x-cmake text-x-meson application-toml application-x-yaml',
		// Windows programs and libraries share one type, and a folder of them is mostly libraries
		library:
			'application-x-object application-x-sharedlib application-vnd.microsoft.portable-executable',
		program: 'application-x-executable exec binary application-x-desktop',
		font: 'font-x-generic font-ttf font-otf application-x-font-ttf application-x-font-otf',
		certificate: 'application-certificate application-pgp-signature application-x-pem-key',
		'cd-disc': 'application-x-cd-image',
		mail: 'message-rfc822',
		ownercard: 'vcard text-vcard x-office-address-book office-contact',
		datetime: 'x-office-calendar vcalendar text-calendar',
		devunknown: 'unknown application-octet-stream',
	},
	categories: {
		programs: 'applications-other gnome-applications gnome-other cs-applets',
		clipbrd: 'applications-accessories redhat-accessories',
		admintools: 'applications-utilities gnome-util',
		console: 'applications-development gnome-devel redhat-programming',
		games: 'applications-games redhat-games package_games',
		paint: 'applications-graphics gnome-graphics redhat-graphics',
		browser: 'applications-internet redhat-internet stock_internet gnome-globe',
		mplay32: 'applications-multimedia gnome-multimedia redhat-sound_video',
		wordpad: 'applications-office redhat-office package_office',
		readme: 'applications-education',
		dxdiag: 'applications-science cs-desktop-effects',
		sleep: 'cs-nightlight',
		ownercard: 'cs-user mintsysadm-settings-user',
		batch: 'cs-actions',
		clock: 'cs-desklets',
		openglcfg: 'cs-extensions',
		'mouse-locate': 'cs-gestures',
		fit: 'cs-overview',
		charmap: 'cs-input-method mintlocale-im',
		'fo-newwindow': 'cs-workspaces',
		shield: 'cs-privacy',
		progman: 'cs-windows',
		info: 'cs-notifications',
		'scr-logon': 'cs-screensaver preferences-desktop-screensaver',
		system: 'applications-system gnome-system redhat-system_tools',
		controlpanel:
			'preferences-system preferences-desktop gnome-control-center gnome-settings gtk-preferences cs-general cs-cat-prefs',
		mmc: 'cs-cat-admin',
		hwprofile: 'cs-cat-hardware',
		screencolors: 'cs-cat-appearance cs-themes preferences-desktop-theme cs-color',
		display:
			'cs-display cs-screen cs-backgrounds preferences-desktop-display preferences-desktop-wallpaper',
		taskbarstart: 'cs-panel cs-desktop',
		access: 'cs-universal-access preferences-desktop-accessibility',
		bluetooth: 'cs-bluetooth preferences-system-bluetooth',
		datetime: 'cs-date-time preferences-system-time',
		addhw: 'cs-drivers mintdrivers',
		fonts: 'cs-fonts applications-font preferences-desktop-font',
		keyboard: 'cs-keyboard preferences-desktop-keyboard',
		mouse: 'cs-mouse preferences-desktop-mouse',
		netconn: 'cs-network preferences-system-network',
		power: 'cs-power preferences-system-power',
		printers: 'cs-printer system-config-printer',
		sound: 'cs-sound multimedia-volume-control preferences-desktop-sound',
		regional: 'preferences-desktop-locale cs-language',
		msconfig: 'cs-startup-programs',
		appmanager: 'cs-default-applications preferences-desktop-default-applications',
		usrmgr: 'system-users mintsysadm-users',
	},
	apps: {
		'afterglow-mark': 'afterglow-mark',
		calc: 'accessories-calculator org.gnome.Calculator gnome-calculator',
		cmd: 'utilities-terminal org.gnome.Terminal gnome-terminal terminal',
		wordpad: 'accessories-text-editor xed',
		charmap: 'accessories-character-map',
		// Mint-Y draws every file manager as its own folder, which would clash with these
		folderopts:
			'system-file-manager nemo file-manager nautilus thunar org.xfce.thunar org.xfce.filemanager xfce-filemanager redhat-filemanager kfm',
		taskmgr: 'utilities-system-monitor org.gnome.SystemMonitor gnome-system-monitor',
		eventvwr: 'utilities-log-viewer org.gnome.Logs',
		snapshot: 'applets-screenshooter org.gnome.Screenshot gnome-screenshot',
		sndrec32: 'org.gnome.SoundRecorder gnome-sound-recorder',
		magnify: 'xfce4-appfinder system-search',
		osk: 'onboard cinnamon-virtual-keyboard',
		addremove: 'mintinstall system-software-install',
		wusa: 'mintupdate system-software-update',
		setup: 'mintwelcome',
		mstsc: 'preferences-desktop-remote-desktop',
		run: 'system-run',
		help: 'help-browser system-help',
	},
	status: {
		error: 'dialog-error error gtk-dialog-error stock_dialog-error messagebox_critical',
		warning: 'dialog-warning important gtk-dialog-warning stock_dialog-warning messagebox_warning',
		info: 'dialog-information dialog-info info gtk-dialog-info stock_dialog-info messagebox_info',
		question: 'dialog-question gtk-dialog-question stock_dialog-question',
		shield: 'dialog-password security-high security-medium',
		brokenimage: 'image-missing',
		lanerror: 'network-error',
		lanoff: 'network-offline',
	},
};

// Two folders the masters lack. Each is the plain folder with a glyph on its front, placed and
// coloured like the ones on Documents and Recent: a drawing at 48 px, and pixels at 16 px.
const GLYPH = 'fill="none" stroke="#a56f2b" stroke-linecap="round" stroke-linejoin="round"';
export const drawnFolders = {
	'folder-download': {
		large: `<path d="M31 21.8 V30.6 M26.8 26.8 L31 31 L35.2 26.8" ${GLYPH} stroke-width="2.6"/><path d="M26 35 H36" ${GLYPH} stroke-width="2.4"/>`,
		small: ['..#..', '..#..', '#.#.#', '.###.', '..#..'],
	},
	'folder-templates': {
		large: `<rect x="26" y="21.5" width="10" height="14" rx="1.2" ${GLYPH} stroke-width="1.8" stroke-dasharray="2.4 2.6"/><path d="M31 26 V31 M28.5 28.5 H33.5" ${GLYPH} stroke-width="1.8"/>`,
		small: ['#.#.#', '.....', '#.#.#', '.....', '#.#.#'],
	},
};

const drawSmall = (rows) =>
	rows
		.flatMap((row, y) =>
			[...row].map((dot, x) =>
				dot === '#' ? `<rect x="${x + 8}" y="${y + 8}" width="1" height="1" fill="#7d5422"/>` : '',
			),
		)
		.join('');

const FIXED = (context) => `Context=${context}\nSize=16\nType=Fixed`;
const SCALABLE = (context) => `Context=${context}\nSize=48\nMinSize=16\nMaxSize=512\nType=Scalable`;
const contextLabel = (context) =>
	({ mimetypes: 'MimeTypes', apps: 'Applications' })[context] ??
	context[0].toUpperCase() + context.slice(1);
const indexFile = (name, comment, inherits, directories) => `[Icon Theme]
Name=${name}
Comment=${comment}
Inherits=${inherits}
Example=folder
Directories=${directories.map(([path]) => path).join(',')}

${directories.map(([path, body]) => `[${path}]\n${body}\n`).join('\n')}`;

// `read(name)` gives a master's text, or null when there is none
export const iconFiles = (read) => {
	const files = {};
	const directories = [];
	for (const [context, masters] of Object.entries(iconMap)) {
		for (const [master, names] of Object.entries(masters)) {
			const drawn = drawnFolders[master];
			const add = (text, glyph) => text.replace('</svg>', `${glyph}\n</svg>`);
			const large = drawn ? add(read('folder'), drawn.large) : read(master);
			const small = drawn ? add(read('folder-16'), drawSmall(drawn.small)) : read(`${master}-16`);
			if (!large) throw new Error(`desktop/icons/svg/${master}.svg does not exist`);
			for (const name of names.split(' ')) {
				const path = `${context}/scalable/${name}.svg`;
				if (files[path]) throw new Error(`${context} names ${name} twice`);
				files[path] = large;
				if (small) files[`${context}/16/${name}.svg`] = small;
			}
		}
		const label = contextLabel(context);
		if (Object.keys(files).some((f) => f.startsWith(`${context}/16/`))) {
			directories.push([`${context}/16`, FIXED(label)]);
		}
		directories.push([`${context}/scalable`, SCALABLE(label)]);
	}
	files['index.theme'] = indexFile(
		ICON_THEME,
		'Afterglow icons by Liminal HQ, over the icons of the theme it inherits',
		INHERITS,
		directories,
	);
	return files;
};

// The folder colours, each a small theme that holds recoloured folders and inherits the rest
export const folderColours = {
	'Afterglow-Red': brand.red,
	'Afterglow-Purple': brand.purple,
	'Afterglow-Blue': brand.blue,
	'Afterglow-Cyan': brand.cyan,
	'Afterglow-Green': brand.green,
	'Afterglow-Grey': brand.gray,
};
// Every master that shows a folder, by context: the folders themselves, the file manager and Workspaces
export const FOLDERS = {
	places:
		'folder folderopen newfolder mydocs mymusic mypictures myvideos folder-download folder-templates sharedfolder recent network explorer favorites desktop',
	apps: 'folderopts',
	categories: 'fo-newwindow',
};

// Every gold a folder is drawn with, as how far the new colour goes towards white (above zero) or
// black (below). The order from light to dark is the gold folder's own, so its shading carries over.
export const FOLDER_TONES = {
	'#ffe7c4': 0.58,
	'#ffd096': 0.42,
	'#ffd8a1': 0.32,
	'#ffd79e': 0.31,
	'#ffd08e': 0.26,
	'#ffc980': 0.2,
	'#ffb55a': -0.08,
	'#ffaa40': -0.12,
	'#f7a53e': -0.16,
	'#d2a05c': -0.3,
	'#d28c36': -0.36,
	'#b1864d': -0.45,
	'#b1762e': -0.48,
	'#a56f2b': -0.58,
	'#8c5e26': -0.64,
	'#7d5422': -0.68,
};

export const recolourFolder = (svg, colour) =>
	svg.replace(/#[\da-f]{6}\b/gi, (tone) => {
		const shift = FOLDER_TONES[tone.toLowerCase()];
		if (shift === undefined) return tone;
		return mix(colour, shift > 0 ? '#ffffff' : '#000000', Math.abs(shift));
	});

export const folderFiles = (name, read) => {
	const all = iconFiles(read);
	const files = {};
	const directories = [];
	for (const [context, masters] of Object.entries(FOLDERS)) {
		const icons = masters.split(' ').flatMap((master) => iconMap[context][master].split(' '));
		for (const [folder, section] of [
			[`${context}/16`, FIXED],
			[`${context}/scalable`, SCALABLE],
		]) {
			const drawn = icons.filter((icon) => all[`${folder}/${icon}.svg`]);
			if (drawn.length) directories.push([folder, section(contextLabel(context))]);
			for (const icon of drawn) {
				const path = `${folder}/${icon}.svg`;
				files[path] = recolourFolder(all[path], folderColours[name]);
			}
		}
	}
	files['index.theme'] = indexFile(
		name,
		`Afterglow icons by Liminal HQ, with ${name.split('-')[1].toLowerCase()} folders`,
		`${ICON_THEME},${INHERITS}`,
		directories,
	);
	return files;
};
