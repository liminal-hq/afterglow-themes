#!/usr/bin/env bash
# Make Cinnamon play the Afterglow sounds, or go back to the system's own with --undo
#
# (c) Copyright 2026 Liminal HQ, Scott Morris
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# It chooses the files only. Which events make a sound stays as it is in System Settings > Sound > Sounds.
set -euo pipefail

sounds="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/stereo"
events=(
	'org.cinnamon.sounds login-file desktop-login'
	'org.cinnamon.sounds logout-file desktop-logout'
	'org.cinnamon.sounds switch-file desktop-switch'
	'org.cinnamon.sounds map-file window-new'
	'org.cinnamon.sounds close-file window-close'
	'org.cinnamon.sounds minimize-file window-minimized'
	'org.cinnamon.sounds maximize-file window-maximized'
	'org.cinnamon.sounds unmaximize-file window-unmaximized'
	'org.cinnamon.sounds tile-file window-tiled'
	'org.cinnamon.sounds plug-file device-added'
	'org.cinnamon.sounds unplug-file device-removed'
	'org.cinnamon.sounds notification-file message-new-instant'
	'org.cinnamon.desktop.sound volume-sound-file audio-volume-change'
)

case "${1:-}" in
	'')
		for event in "${events[@]}"; do
			read -r schema key name <<<"$event"
			gsettings set "$schema" "$key" "$sounds/$name.oga"
		done
		gsettings set org.cinnamon.desktop.sound theme-name Afterglow
		echo 'Cinnamon now plays the Afterglow sounds. Run this again with --undo to go back.'
		;;
	--undo)
		for event in "${events[@]}"; do
			read -r schema key _ <<<"$event"
			gsettings reset "$schema" "$key"
		done
		gsettings reset org.cinnamon.desktop.sound theme-name
		echo "Cinnamon now plays the system's own sounds."
		;;
	*)
		echo 'usage: use-sounds.sh [--undo]' >&2
		exit 1
		;;
esac
