import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

import { layerFor, spriteFor } from '../src/tobor/object-registry.js';

export const STRICT_ROOM_WIDTH = 40;
export const STRICT_ROOM_HEIGHT = 28;

const exactIds = new Set([
  'OBJ_START_POSITION', 'OBJ_BRIDGE', 'OBJ_BANK', 'OBJ_GOLD', 'OBJ_NOTICE',
  'OBJ_TREE', 'OBJ_ISOLATOR', 'OBJ_LAMP', 'OBJ_TORCH', 'OBJ_STAIRS_UP',
  'OBJ_STAIRS_DOWN', 'OBJ_GRATE', 'OBJ_WATER_PLANT', 'OBJ_ROBOT',
  'OBJ_WATER_SHALLOW', 'OBJ_WATER_DEEP', 'OBJ_WATER_NW', 'OBJ_WATER_SW',
  'OBJ_WATER_NE', 'OBJ_WATER_SE', 'OBJ_PATH', 'OBJ_WOOD_PATH',
  'OBJ_MOUNTAIN_PATH', 'OBJ_BEDROCK_PATH', 'OBJ_WALL', 'OBJ_WALL_NE',
  'OBJ_WALL_NW', 'OBJ_WALL_SE', 'OBJ_WALL_SW', 'OBJ_SAND_WALL',
  'OBJ_SAND_WALL_NE', 'OBJ_SAND_WALL_NW', 'OBJ_SAND_WALL_SE',
  'OBJ_SAND_WALL_SW',
]);

const validPrefixes = [
  'OBJ_WOOD_', 'OBJ_GRASS_', 'OBJ_MOUNTAIN_', 'OBJ_BEDROCK_', 'OBJ_CAVE_',
  'OBJ_ROOF_', 'OBJ_SAND#', 'OBJ_SAND_DECO_', 'OBJ_SAND_PLANT_',
  'OBJ_DOOR#', 'OBJ_KEY#',
];

const categories = {
  water: /^OBJ_WATER_/,
  wood: /^OBJ_(?:WOOD_|GRASS_|TREE$|SAND_PLANT_)/,
  wall: /^OBJ_(?:WALL|SAND_WALL)/,
  mountain: /^OBJ_(?:MOUNTAIN_|BEDROCK_|CAVE_)/,
  path: /^OBJ_(?:PATH$|WOOD_PATH$|MOUNTAIN_PATH$|BEDROCK_PATH$|SAND#|SAND_DECO_)/,
  roof: /^OBJ_ROOF_/,
  building: /^OBJ_(?:DOOR#|TUNNEL#|ROOM_EXIT|BRIDGE|STAIRS_)/,
  props: /^OBJ_(?:BANK|ISOLATOR|NOTICE|GRATE|LAMP|TORCH|GOLD|KEY#|ROBOT|TREE$)/,
};

function isKnownId(id) {
  return exactIds.has(id) || validPrefixes.some((prefix) => id.startsWith(prefix));
}

export function validateStrictRoom(room) {
  const errors = [];
  const counts = Object.fromEntries(Object.keys(categories).map((name) => [name, 0]));
  if (!room || !Array.isArray(room.data)) errors.push('room.data must be an array');
  const data = Array.isArray(room?.data) ? room.data : [];

  data.forEach((object, index) => {
    if (!isKnownId(object.id)) errors.push(`object ${index}: unknown id ${object.id}`);
    if (!Number.isInteger(object.x) || object.x < 0 || object.x >= STRICT_ROOM_WIDTH) {
      errors.push(`object ${index}: x out of bounds (${object.x})`);
    }
    if (!Number.isInteger(object.y) || object.y < 0 || object.y >= STRICT_ROOM_HEIGHT) {
      errors.push(`object ${index}: y out of bounds (${object.y})`);
    }
    for (const [name, pattern] of Object.entries(categories)) {
      if (pattern.test(object.id)) counts[name] += 1;
    }
    spriteFor(object.id);
  });

  return {
    width: STRICT_ROOM_WIDTH,
    height: STRICT_ROOM_HEIGHT,
    objectCount: data.length,
    categories: counts,
    errors,
  };
}

export function buildDrawList(room, theme = 'hellenic') {
  const validation = validateStrictRoom(room);
  if (validation.errors.length) throw new Error(validation.errors.join('\n'));

  const draws = [{
    sourceKind: 'renderer-base',
    id: 'BASE_GROUND',
    gridX: 0,
    gridY: 0,
    layer: -1,
    theme,
  }];

  room.data
    .map((object, objectIndex) => ({ object, objectIndex, layer: layerFor(object.id) }))
    .sort((a, b) => a.layer - b.layer || a.objectIndex - b.objectIndex)
    .forEach(({ object, objectIndex, layer }) => {
      draws.push({
        sourceKind: 'room-object',
        objectIndex,
        id: object.id,
        gridX: object.x,
        gridY: object.y,
        layer,
        type: object.type ?? 0,
        subType: object.subType ?? 0,
        theme,
      });
    });

  return draws;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const projectRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  const outputRoot = resolve(projectRoot, 'artwork/strict-room-proposals');
  const fixturePath = resolve(outputRoot, 'mockup-room.json');
  const fixture = JSON.parse(readFileSync(fixturePath, 'utf8'));
  const themes = ['hellenic', 'roman', 'colonial', 'moorish', 'mesoamerican'];
  const draws = buildDrawList(fixture.room, themes[0]).map(({ theme, ...draw }) => draw);

  mkdirSync(outputRoot, { recursive: true });
  const render = spawnSync(
    'python',
    [
      resolve(projectRoot, 'scripts/render-strict-room-proposals.py'),
      fixturePath,
      outputRoot,
    ],
    { cwd: projectRoot, encoding: 'utf8' },
  );
  if (render.stdout) process.stdout.write(render.stdout);
  if (render.stderr) process.stderr.write(render.stderr);
  if (render.status !== 0) process.exit(render.status ?? 1);

  writeFileSync(resolve(outputRoot, 'audit.json'), `${JSON.stringify({
    roomId: fixture.room.id,
    roomObjectCount: fixture.room.data.length,
    themes,
    draws,
  }, null, 2)}\n`);
  console.log(`Strict room proposals written to ${outputRoot}`);
}
