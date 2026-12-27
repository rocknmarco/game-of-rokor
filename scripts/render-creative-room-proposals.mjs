import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { buildDrawList } from './render-strict-room-proposals.mjs';

const projectRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const outputRoot = resolve(projectRoot, 'artwork/creative-room-proposals');
const fixturePath = resolve(outputRoot, 'mockup-room.json');
const themes = ['robot3-hd', 'sunny-ruins', 'aegean-marble', 'colonial-tropics', 'jade-jungle'];
const fixture = JSON.parse(readFileSync(fixturePath, 'utf8'));
const draws = buildDrawList(fixture.room, themes[0]).map(({ theme, ...draw }) => draw);

mkdirSync(outputRoot, { recursive: true });
const render = spawnSync('python', [
  resolve(projectRoot, 'scripts/render-creative-room-proposals.py'),
  fixturePath,
  outputRoot,
], { cwd: projectRoot, encoding: 'utf8' });
if (render.stdout) process.stdout.write(render.stdout);
if (render.stderr) process.stderr.write(render.stderr);
if (render.status !== 0) process.exit(render.status ?? 1);

writeFileSync(resolve(outputRoot, 'audit.json'), `${JSON.stringify({
  roomId: fixture.room.id,
  roomObjectCount: fixture.room.data.length,
  themes,
  draws,
}, null, 2)}\n`);
console.log(`Creative room proposals written to ${outputRoot}`);
