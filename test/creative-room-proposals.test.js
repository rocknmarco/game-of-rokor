import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

import {
  buildDrawList,
  validateStrictRoom,
} from '../scripts/render-strict-room-proposals.mjs';

const outputRoot = new URL('../artwork/creative-room-proposals/', import.meta.url);
const fixtureUrl = new URL('mockup-room.json', outputRoot);
const themes = ['robot3-hd', 'sunny-ruins', 'aegean-marble', 'colonial-tropics', 'jade-jungle'];

async function loadFixture() {
  return JSON.parse(await readFile(fixtureUrl, 'utf8'));
}

test('creative mockup room is a valid organic 40x28 Tobor fixture', async () => {
  const fixture = await loadFixture();
  const validation = validateStrictRoom(fixture.room);

  assert.equal(validation.errors.length, 0, validation.errors.join('\n'));
  assert.equal(validation.width, 40);
  assert.equal(validation.height, 28);
  assert.ok(validation.objectCount >= 400);
  for (const required of ['water', 'wood', 'wall', 'mountain', 'path', 'roof', 'building', 'props']) {
    assert.ok(validation.categories[required] > 0, `missing category: ${required}`);
  }
});

test('five creative themes share one audited room-derived draw list', async () => {
  const fixture = await loadFixture();
  const expected = buildDrawList(fixture.room, themes[0]).map(({ theme, ...draw }) => draw);
  const audit = JSON.parse(await readFile(new URL('audit.json', outputRoot), 'utf8'));

  assert.deepEqual(audit.themes, themes);
  assert.equal(audit.roomId, fixture.room.id);
  assert.equal(audit.roomObjectCount, fixture.room.data.length);
  assert.deepEqual(audit.draws, expected);
  assert.equal(audit.draws.some((draw) => draw.sourceKind === 'invented-decoration'), false);
});

test('five creative mockups are full-size and byte-distinct', async () => {
  const hashes = [];
  for (const theme of themes) {
    const png = await readFile(new URL(`${theme}.png`, outputRoot));
    assert.equal(png.toString('ascii', 1, 4), 'PNG');
    assert.equal(png.readUInt32BE(16), 1280);
    assert.equal(png.readUInt32BE(20), 696);
    hashes.push(createHash('sha256').update(png).digest('hex'));
  }
  assert.equal(new Set(hashes).size, themes.length);

  const board = await readFile(new URL('00-vergleich-kreativ.png', outputRoot));
  assert.equal(board.toString('ascii', 1, 4), 'PNG');
});

test('Robot-3 HD forest keeps visible canopy texture across the right half', () => {
  const script = [
    'from PIL import Image',
    "im=Image.open(r'artwork/creative-room-proposals/robot3-hd.png').convert('RGB')",
    'crop=im.crop((800,30,1200,100))',
    'print(len(set(crop.getdata())))',
  ].join(';');
  const result = spawnSync('python', ['-c', script], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
  assert.ok(Number(result.stdout.trim()) >= 6, `forest has only ${result.stdout.trim()} colors`);
});
