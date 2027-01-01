// Add the Afterglow themes to LibreOffice as an extension, without choosing one
//
// (c) Copyright 2026 Liminal HQ, Scott Morris
// SPDX-License-Identifier: Apache-2.0 OR MIT

import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const source = fileURLToPath(new URL('../libreoffice/extension', import.meta.url));

// `--profile <dir>` uses another LibreOffice profile, such as a scratch one for a test
const at = process.argv.indexOf('--profile');
if (at !== -1 && !process.argv[at + 1]) {
	console.error('Pass a folder after --profile.');
	process.exit(1);
}
const profile = at === -1 ? [] : [`-env:UserInstallation=file://${process.argv[at + 1]}`];

if (spawnSync('which', ['unopkg'], { stdio: 'ignore' }).status !== 0) {
	console.error('unopkg, which comes with LibreOffice, is not on the PATH.');
	process.exit(1);
}
const scratch = mkdtempSync(join(tmpdir(), 'afterglow-libreoffice-'));
try {
	const oxt = join(scratch, 'afterglow-libreoffice.oxt');
	execFileSync('zip', ['-q', '-r', oxt, '.'], { cwd: source });
	// `-f` replaces an older copy of this extension and touches no other
	const added = spawnSync('unopkg', ['add', '-f', ...profile, oxt], { stdio: 'inherit' });
	if (added.status !== 0) {
		console.error('LibreOffice did not take the extension. Close it if it is open, and try again.');
		process.exitCode = 1;
	} else {
		console.log(
			'Added the Afterglow themes. Choose one in Tools > Options > LibreOffice > Appearance.',
		);
	}
} finally {
	rmSync(scratch, { recursive: true, force: true });
}
