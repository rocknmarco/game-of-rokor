import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

import {
  buildDrawList,
  validateStrictRoom,
} from '../scripts/render-strict-room-proposals.mjs';

const fixtureUrl = new URL('../artwork/strict-room-proposals/mockup-room.json', import.meta.url);

async function loadFixture() {
  return JSON.parse(await readFile(fixtureUrl, 'utf8'));
}

test('strict mockup room contains only valid in-bounds Tobor objects', async () => {
  const fixture = await loadFixture();
  const result = validateStrictRoom(fixture.room);

  assert.equal(result.width, 40);
  assert.equal(result.height, 28);
  assert.equal(result.errors.length, 0, result.errors.join('\n'));
  assert.ok(result.objectCount > 100, 'reference room should exercise many terrain and object tiles');
  for (const required of ['water', 'wood', 'wall', 'mountain', 'path', 'roof', 'building', 'props']) {
    assert.ok(result.categories[required] > 0, `missing category: ${required}`);
  }

  const roofIds = new Set(fixture.room.data
    .map((object) => object.id)
    .filter((id) => id.startsWith('OBJ_ROOF_')));
  assert.deepEqual(roofIds, new Set(['OBJ_ROOF_6', 'OBJ_ROOF_7', 'OBJ_ROOF_8']));
});

test('compound path IDs are themed as paths rather than forest or mountain', () => {
  const result = spawnSync('python', [
    'scripts/render-strict-room-proposals.py',
    '--family',
    'OBJ_WOOD_PATH',
    'OBJ_MOUNTAIN_PATH',
    'OBJ_WOOD_0',
    'OBJ_MOUNTAIN_0',
  ], { encoding: 'utf8' });

  assert.equal(result.status, 0, result.stderr);
  assert.deepEqual(JSON.parse(result.stdout), ['path', 'path', 'wood', 'mountain']);
});

test('every visible mockup draw traces back to the room fixture or the renderer base', async () => {
  const fixture = await loadFixture();
  const draws = buildDrawList(fixture.room);

  assert.ok(draws.length > 100);
  assert.ok(draws.some((draw) => draw.sourceKind === 'renderer-base'));
  assert.ok(draws.some((draw) => draw.sourceKind === 'room-object'));
  assert.equal(draws.some((draw) => draw.sourceKind === 'invented-decoration'), false);

  for (const draw of draws) {
    assert.ok(['renderer-base', 'room-object'].includes(draw.sourceKind), JSON.stringify(draw));
    if (draw.sourceKind !== 'room-object') continue;
    const source = fixture.room.data[draw.objectIndex];
    assert.ok(source, `draw references missing room object ${draw.objectIndex}`);
    assert.equal(draw.id, source.id);
    assert.equal(draw.gridX, source.x);
    assert.equal(draw.gridY, source.y);
  }
});

test('all themes use exactly the same room-derived draw list', async () => {
  const fixture = await loadFixture();
  const baseline = buildDrawList(fixture.room, 'hellenic').map(({ theme, ...draw }) => draw);

  for (const theme of ['roman', 'colonial', 'moorish', 'mesoamerican']) {
    const candidate = buildDrawList(fixture.room, theme).map(({ theme: ignored, ...draw }) => draw);
    assert.deepEqual(candidate, baseline, `${theme} changed room geometry or object placement`);
  }
});

test('generated themed PNGs carry an audit proving identical room-derived geometry', async () => {
  const fixture = await loadFixture();
  const expected = buildDrawList(fixture.room, 'hellenic').map(({ theme, ...draw }) => draw);
  const outputRoot = new URL('../artwork/strict-room-proposals/', import.meta.url);
  const audit = JSON.parse(await readFile(new URL('audit.json', outputRoot), 'utf8'));

  assert.deepEqual(audit.themes, ['hellenic', 'roman', 'colonial', 'moorish', 'mesoamerican']);
  assert.equal(audit.roomId, fixture.room.id);
  assert.equal(audit.roomObjectCount, fixture.room.data.length);
  assert.deepEqual(audit.draws, expected);

  for (const theme of audit.themes) {
    const png = await readFile(new URL(`${theme}.png`, outputRoot));
    assert.equal(png.toString('ascii', 1, 4), 'PNG');
    assert.equal(png.readUInt32BE(16), 1280);
    assert.equal(png.readUInt32BE(20), 696);
  }
});
