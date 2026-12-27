import {
  ROOM_HEIGHT,
  ROOM_WIDTH,
  TILE_HEIGHT,
  TILE_WIDTH,
  isRoof,
  layerFor,
  spriteFor,
  subtypeSprite,
} from './object-registry.js';

const STATUS_HEIGHT = TILE_HEIGHT;
const WORLD_WIDTH = ROOM_WIDTH * TILE_WIDTH;
const WORLD_HEIGHT = ROOM_HEIGHT * TILE_HEIGHT;
const SCREEN_WIDTH = WORLD_WIDTH;
const SCREEN_HEIGHT = STATUS_HEIGHT + WORLD_HEIGHT;
const PLAYER_LAYER = 11;
const ORIGINAL_ATLAS_WIDTH = 256;
const HERO_FRAME_SIZE = 64;
const CREATURE_FRAME_SIZE = 128;

const FONT_GLYPHS =
  'abcdefghijklmnopqrstuvwxyzäöüß_ '
  + 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ^° '
  + '0123456789.,!?\'"-+=/\\%()<>:;[]`´'
  + '$#&@*éúíóáýèùìòà';

const PALETTE = [
  '#000000', '#ffff00', '#00a84f', '#acacac', '#af00af', '#af0000', '#ff0000', '#ffac00',
  '#00ff52', '#afffaf', '#00a8af', '#0000ff', '#4f50ff', '#00004f', '#4f5000', '#ffffff',
];

const NPC_COLORS = [
  ['#ffff00', '#ffac00'],
  ['#ff0000', '#af0000'],
  ['#acff00', '#00a84f'],
  ['#00a8af', '#00004f'],
  ['#acacac', '#525252'],
];

// Tobor builds every robot from three animated colour masks. Keeping those
// masks restores the original two-step gait, while this restrained island
// palette replaces the old random neon combinations with brass, sea glass,
// weathered copper and deep maritime outlines.
const ROBOT_PALETTES = [
  ['#173f45', '#e1b653', '#2f817d'],
  ['#244854', '#d99a43', '#6aa69a'],
  ['#243f3b', '#edc76a', '#b76d43'],
  ['#183c4d', '#cda14c', '#3f8f91'],
  ['#34413d', '#e2b760', '#6b9e86'],
];

const tile = (x, y, width = TILE_WIDTH, height = TILE_HEIGHT) => ({ x, y, width, height });

function makeCanvas(width, height) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  return canvas;
}

function stableNumber(value) {
  let hash = 2166136261;
  for (const char of String(value ?? '')) {
    hash ^= char.charCodeAt(0);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

function isHalfTile(id) {
  if (/^OBJ_(?:WALL|SAND_WALL)_(?:NE|NW|SE|SW)$/.test(id)) return true;
  if (/^OBJ_WATER_(?:NE|NW|SE|SW)$/.test(id)) return true;
  if (/^OBJ_TUNNEL#/.test(id)) return true;
  if (/^OBJ_WOOD_[1-4]$/.test(id)) return true;
  const mountain = id.match(/^OBJ_MOUNTAIN_(\d+)$/);
  return mountain ? Number(mountain[1]) >= 4 : false;
}

export class ToborRenderer {
  constructor(canvas, gameData) {
    this.canvas = canvas;
    this.tileset = gameData.tileset;
    this.heroSheet = gameData.heroSheet;
    this.classicPlayerAnimation = gameData.manifest.presentation?.classicPlayerAnimation === true;
    this.creatureSheet = gameData.creatureSheet;
    this.style = gameData.style;
    this.gameData = gameData;
    this.atlasScale = Number(gameData.manifest.presentation?.atlasScale)
      || this.tileset.width / ORIGINAL_ATLAS_WIDTH
      || 1;
    this.renderScale = Number(gameData.manifest.presentation?.renderScale) || 1;
    this.time = 0;
    canvas.width = SCREEN_WIDTH * this.renderScale;
    canvas.height = SCREEN_HEIGHT * this.renderScale;
    this.context = canvas.getContext('2d', { alpha: false });
    this.context.imageSmoothingEnabled = false;
    this.groundPattern = gameData.groundTexture
      ? this.context.createPattern(gameData.groundTexture, 'repeat')
      : null;
    this.cavePattern = gameData.caveTexture
      ? this.context.createPattern(gameData.caveTexture, 'repeat')
      : null;
    this.tintCanvas = makeCanvas(TILE_WIDTH * this.renderScale, TILE_HEIGHT * this.renderScale);
    this.tintContext = this.tintCanvas.getContext('2d');
    this.fontCanvas = makeCanvas(8 * this.renderScale, 10 * this.renderScale);
    this.fontContext = this.fontCanvas.getContext('2d');
    this.lightCanvas = makeCanvas(SCREEN_WIDTH * this.renderScale, SCREEN_HEIGHT * this.renderScale);
    this.lightContext = this.lightCanvas.getContext('2d');
    canvas.dataset.logicalWidth = String(SCREEN_WIDTH);
    canvas.dataset.logicalHeight = String(SCREEN_HEIGHT);
    canvas.dataset.renderScale = String(this.renderScale);
  }

  render(engine, deltaSeconds) {
    this.time += deltaSeconds;
    if (!engine.currentRoom) return;

    this.canvas.dataset.playerX = engine.player.x.toFixed(3);
    this.canvas.dataset.playerY = engine.player.y.toFixed(3);
    this.canvas.dataset.playerMoving = String(engine.player.moving);

    const context = this.context;
    context.setTransform(this.renderScale, 0, 0, this.renderScale, 0, 0);
    context.imageSmoothingEnabled = false;
    this.drawGround(context, engine);

    this.drawRoom(context, engine);
    this.drawLighting(context, engine);
    this.drawStatusLine(context, engine);
  }

  drawGround(context, engine) {
    const underground = engine.currentRoom.darkness > 0;
    context.fillStyle = underground ? '#4b4c47' : '#fff7dc';
    context.fillRect(0, STATUS_HEIGHT, WORLD_WIDTH, WORLD_HEIGHT);
    const pattern = underground ? this.cavePattern : this.groundPattern;
    if (pattern) {
      context.save();
      context.globalAlpha = underground ? 0.38 : 0.09;
      context.fillStyle = pattern;
      context.fillRect(0, STATUS_HEIGHT, WORLD_WIDTH, WORLD_HEIGHT);
      context.restore();
    }
    context.fillStyle = '#fffdf2';
    context.fillRect(0, 0, SCREEN_WIDTH, STATUS_HEIGHT);
  }

  drawRoom(context, engine) {
    const playerX = Math.round(engine.player.x);
    const playerY = Math.round(engine.player.y);
    const underRoof = engine.objectsAt(playerX, playerY).some((object) => isRoof(object.id));
    const objects = engine.roomObjects()
      .map((object, index) => ({ object, index, layer: layerFor(object.id) }))
      .sort((a, b) => a.layer - b.layer || a.index - b.index);

    let playerDrawn = false;
    for (const entry of objects) {
      if (!playerDrawn && entry.layer > PLAYER_LAYER) {
        this.drawPlayer(context, engine);
        playerDrawn = true;
      }
      if (underRoof && isRoof(entry.object.id)) continue;
      this.drawObject(context, entry.object, engine);
    }
    if (!playerDrawn) this.drawPlayer(context, engine);
  }

  drawAtlasAt(context, sprite, x, y, alpha = 1) {
    if (!sprite) return;
    context.save();
    context.globalAlpha = alpha;
    context.drawImage(
      this.tileset,
      sprite.x * this.atlasScale,
      sprite.y * this.atlasScale,
      sprite.width * this.atlasScale,
      sprite.height * this.atlasScale,
      Math.round(x),
      Math.round(y),
      sprite.width,
      sprite.height,
    );
    context.restore();
  }

  drawSprite(context, sprite, gridX, gridY, alpha = 1) {
    this.drawAtlasAt(
      context,
      sprite,
      gridX * TILE_WIDTH,
      STATUS_HEIGHT + gridY * TILE_HEIGHT,
      alpha,
    );
  }

  drawHdActor(
    context,
    image,
    sourceX,
    sourceY,
    sourceSize,
    gridX,
    gridY,
    { width = 20, height = 20, alpha = 1, flipX = false } = {},
  ) {
    if (!image) return false;
    const drawX = gridX * TILE_WIDTH + (TILE_WIDTH - width) / 2;
    const drawY = STATUS_HEIGHT + gridY * TILE_HEIGHT + TILE_HEIGHT - height;
    const alignedX = Math.round(drawX * this.renderScale) / this.renderScale;
    const alignedY = Math.round(drawY * this.renderScale) / this.renderScale;
    context.save();
    context.globalAlpha = alpha;
    context.imageSmoothingEnabled = true;
    if (flipX) {
      context.translate(alignedX + width, alignedY);
      context.scale(-1, 1);
      context.drawImage(image, sourceX, sourceY, sourceSize, sourceSize, 0, 0, width, height);
    } else {
      context.drawImage(image, sourceX, sourceY, sourceSize, sourceSize, alignedX, alignedY, width, height);
    }
    context.restore();
    return true;
  }

  drawHero(context, facing, secondFrame, gridX, gridY, alpha = 1) {
    const column = { down: 0, up: 1, left: 2, right: 3 }[facing] ?? 0;
    return this.drawHdActor(
      context,
      this.heroSheet,
      column * HERO_FRAME_SIZE,
      (secondFrame ? 1 : 0) * HERO_FRAME_SIZE,
      HERO_FRAME_SIZE,
      gridX,
      gridY,
      { width: 22, height: 22, alpha },
    );
  }

  drawCreature(context, column, gridX, gridY, dimensions = {}) {
    return this.drawHdActor(
      context,
      this.creatureSheet,
      column * CREATURE_FRAME_SIZE,
      0,
      CREATURE_FRAME_SIZE,
      gridX,
      gridY,
      dimensions,
    );
  }

  styleSource(group, name) {
    const map = this.style?.maps?.[group];
    const image = this.style?.images?.[group];
    const sprite = map?.sprites?.[name];
    if (!map || !image || !sprite) return null;
    if (sprite.crop) {
      return {
        image,
        x: sprite.crop[0],
        y: sprite.crop[1],
        width: sprite.crop[2],
        height: sprite.crop[3],
      };
    }
    const x1 = Math.floor(sprite.col * image.width / map.columns);
    const y1 = Math.floor(sprite.row * image.height / map.rows);
    const x2 = Math.floor((sprite.col + 1) * image.width / map.columns);
    const y2 = Math.floor((sprite.row + 1) * image.height / map.rows);
    return { image, x: x1, y: y1, width: x2 - x1, height: y2 - y1 };
  }

  drawStyleSource(context, source, dx, dy, width, height, { flipX = false, flipY = false } = {}) {
    if (!source) return false;
    context.save();
    context.imageSmoothingEnabled = true;
    context.translate(flipX ? dx + width : dx, flipY ? dy + height : dy);
    context.scale(flipX ? -1 : 1, flipY ? -1 : 1);
    context.drawImage(
      source.image,
      source.x,
      source.y,
      source.width,
      source.height,
      0,
      0,
      width,
      height,
    );
    context.restore();
    return true;
  }

  drawModernProp(context, name, gridX, gridY, options = {}) {
    const source = this.styleSource('objects', name);
    const width = options.width ?? 18;
    const height = options.height ?? 18;
    const dx = gridX * TILE_WIDTH + (TILE_WIDTH - width) / 2;
    const dy = STATUS_HEIGHT + gridY * TILE_HEIGHT + TILE_HEIGHT - height;
    return this.drawStyleSource(context, source, dx, dy, width, height, options);
  }

  drawModernObject(context, object) {
    if (!this.style) return false;
    const { id, x, y } = object;
    // Terrain keeps Tobor's original interlocking masks. The HD atlas supplies
    // the new materials inside those masks; full replacement cells would turn
    // coves and forest edges back into visible squares.
    if (id === 'OBJ_SAND_PLANT_0') return this.drawModernProp(context, 'grassTuft', x, y, { width: 14, height: 13 });
    if (id === 'OBJ_SAND_PLANT_1') return this.drawModernProp(context, 'whiteFlowers', x, y, { width: 13, height: 12 });
    if (id === 'OBJ_SAND_PLANT_2') return this.drawModernProp(context, 'coralFlowers', x, y, { width: 13, height: 12 });
    if (id === 'OBJ_TREE') return this.drawModernProp(context, 'tree', x, y, { width: 24, height: 24 });
    if (id === 'OBJ_NOTICE') return this.drawModernProp(context, 'note', x, y, { width: 13, height: 13 });
    if (id === 'OBJ_ISOLATOR') return this.drawModernProp(context, 'ruinBlock', x, y, { width: 15, height: 15 });
    if (id === 'OBJ_BANK') return this.drawModernProp(context, 'chestClosed', x, y, { width: 17, height: 16 });
    if (id === 'OBJ_STAIRS_UP' || id === 'OBJ_STAIRS_DOWN') return this.drawModernProp(context, 'stairs', x, y, { width: 17, height: 15, flipY: id === 'OBJ_STAIRS_DOWN' });
    if (id === 'OBJ_GRATE') return this.drawModernProp(context, 'waterGate', x, y, { width: 17, height: 17 });
    if (id === 'OBJ_ELECTRIC_FLOOR_PLATE_0') return this.drawModernProp(context, 'plate', x, y, { width: 14, height: 13 });
    if (id === 'OBJ_ELECTRIC_FLOOR_PLATE_1') return this.drawModernProp(context, 'receiverOn', x, y, { width: 14, height: 13 });
    if (id === 'OBJ_MIRROR_0') return this.drawModernProp(context, 'mirrorSlash', x, y, { width: 15, height: 15 });
    if (id === 'OBJ_MIRROR_1') return this.drawModernProp(context, 'mirrorBackslash', x, y, { width: 15, height: 15 });
    if (id === 'OBJ_LAMP') return this.drawModernProp(context, 'lantern', x, y, { width: 14, height: 16 });
    if (id === 'OBJ_TORCH' && object.type > 0) return this.drawModernProp(context, 'brazierOn', x, y, { width: 15, height: 16 });
    return false;
  }

  drawTintedSprite(context, sprite, gridX, gridY, color) {
    const tint = this.tintContext;
    const width = sprite.width * this.renderScale;
    const height = sprite.height * this.renderScale;
    tint.setTransform(1, 0, 0, 1, 0, 0);
    tint.clearRect(0, 0, this.tintCanvas.width, this.tintCanvas.height);
    tint.globalCompositeOperation = 'source-over';
    tint.drawImage(
      this.tileset,
      sprite.x * this.atlasScale,
      sprite.y * this.atlasScale,
      sprite.width * this.atlasScale,
      sprite.height * this.atlasScale,
      0,
      0,
      width,
      height,
    );
    tint.globalCompositeOperation = 'source-in';
    tint.fillStyle = color;
    tint.fillRect(0, 0, width, height);

    // Tobor nutzt separate Farbmasken. Gerichtetes Licht gibt den Figuren Tiefe,
    // ohne Silhouette, Animation oder das Kollisionsraster zu verändern.
    tint.globalCompositeOperation = 'source-atop';
    const shade = tint.createLinearGradient(0, 0, width, height);
    shade.addColorStop(0, 'rgba(255,255,255,.28)');
    shade.addColorStop(0.42, 'rgba(255,255,255,0)');
    shade.addColorStop(1, 'rgba(0,0,0,.38)');
    tint.fillStyle = shade;
    tint.fillRect(0, 0, width, height);
    const highlight = tint.createRadialGradient(
      width * 0.28,
      height * 0.2,
      0,
      width * 0.28,
      height * 0.2,
      width * 0.62,
    );
    highlight.addColorStop(0, 'rgba(255,255,255,.28)');
    highlight.addColorStop(1, 'rgba(255,255,255,0)');
    tint.fillStyle = highlight;
    tint.fillRect(0, 0, width, height);
    tint.globalCompositeOperation = 'source-over';
    context.drawImage(
      this.tintCanvas,
      Math.round(gridX * TILE_WIDTH),
      Math.round(STATUS_HEIGHT + gridY * TILE_HEIGHT),
      sprite.width,
      sprite.height,
    );
  }

  drawDimensionalSprite(context, sprite, gridX, gridY, strength = 1) {
    const tint = this.tintContext;
    const width = sprite.width * this.renderScale;
    const height = sprite.height * this.renderScale;
    tint.setTransform(1, 0, 0, 1, 0, 0);
    tint.clearRect(0, 0, this.tintCanvas.width, this.tintCanvas.height);
    tint.globalCompositeOperation = 'source-over';
    tint.drawImage(
      this.tileset,
      sprite.x * this.atlasScale,
      sprite.y * this.atlasScale,
      sprite.width * this.atlasScale,
      sprite.height * this.atlasScale,
      0,
      0,
      width,
      height,
    );

    tint.globalCompositeOperation = 'source-atop';
    const depth = tint.createLinearGradient(0, 0, width, height);
    depth.addColorStop(0, `rgba(255,248,208,${0.22 * strength})`);
    depth.addColorStop(0.46, 'rgba(255,255,255,0)');
    depth.addColorStop(1, `rgba(0,20,30,${0.28 * strength})`);
    tint.fillStyle = depth;
    tint.fillRect(0, 0, width, height);
    tint.globalCompositeOperation = 'source-over';
    context.drawImage(
      this.tintCanvas,
      Math.round(gridX * TILE_WIDTH),
      Math.round(STATUS_HEIGHT + gridY * TILE_HEIGHT),
      sprite.width,
      sprite.height,
    );
  }

  drawGroundShadow(context, gridX, gridY, width = 0.68, alpha = 0.24) {
    const centerX = (gridX + 0.5) * TILE_WIDTH;
    const centerY = STATUS_HEIGHT + (gridY + 0.86) * TILE_HEIGHT;
    context.save();
    context.fillStyle = `rgba(14,18,18,${alpha})`;
    context.beginPath();
    context.ellipse(centerX, centerY, TILE_WIDTH * width * 0.5, TILE_HEIGHT * 0.13, 0, 0, Math.PI * 2);
    context.fill();
    context.restore();
  }

  drawObject(context, object, engine) {
    if (object.visible === false || object.alive === false) return;
    if (object.id === 'OBJ_START_POSITION' || object.id.startsWith('OBJ_TELEPORT_END_')) return;
    if (object.id.startsWith('MARKER_') || object.id.startsWith('DRIFT_')) return;
    if (object.id === 'OBJ_SPOT') {
      if (engine.game.metadata.ringEffects && engine.inventoryHas('OBJ_RING#2')) {
        this.drawSprite(context, spriteFor(object.id), object.x, object.y);
      }
      return;
    }

    if (this.drawModernObject(context, object)) return;

    if (object.subType > 0 && isHalfTile(object.id)) {
      this.drawSprite(context, subtypeSprite(object.subType), object.x, object.y);
    }

    if (object.id.startsWith('OBJ_TELEPORT_START_')) {
      if (object.content == null) return;
      this.drawSprite(context, object.type === 0 ? tile(32, 312) : tile(80, 312), object.x, object.y);
      if (object.content) this.drawSprite(context, spriteFor(object.content), object.x, object.y);
      return;
    }

    if (object.id === 'OBJ_ROOM_EXIT' && (engine.roomRobotCount === 0 || engine.currentRoom.treeTimer > 0)) {
      const horizontal = object.x === 0 || object.x === ROOM_WIDTH - 1;
      this.drawSprite(context, horizontal ? tile(16, 12) : tile(32, 12), object.x, object.y);
      return;
    }

    if (object.id === 'OBJ_BARRIER' && (engine.roomRobotCount === 0 || engine.currentRoom.treeTimer > 0)) {
      this.drawSprite(context, tile(224, 96), object.x, object.y);
      return;
    }

    if (engine.inventoryHas('OBJ_COMPASS') && object.id === 'OBJ_MOUNTAIN_PATH') {
      this.drawSprite(context, tile(144, 264), object.x, object.y);
      return;
    }
    if (engine.inventoryHas('OBJ_COMPASS') && object.id === 'OBJ_WOOD_PATH') {
      this.drawSprite(context, tile(160, 252), object.x, object.y);
      return;
    }

    if (object.id === 'OBJ_ROBOT') {
      this.drawRobot(context, object);
      return;
    }
    if (object.id === 'OBJ_NPC' || object.id === 'OBJ_DEALER') {
      this.drawNpc(context, object);
      return;
    }
    if (object.id === 'OBJ_EXPLOSION') {
      const duration = object._explosionDuration ?? 2.5;
      const frame = Math.min(5, Math.floor(((object._explosionTime ?? 0) / duration) * 6));
      this.drawSprite(context, tile(64 + frame * 16, 0), object.renderX ?? object.x, object.renderY ?? object.y);
      return;
    }
    if (object.id.startsWith('OBJ_SHOOTER_') && (object._reload ?? 0) > 0) {
      this.drawSprite(context, tile(144 + object.type * 16, 336), object.x, object.y);
      return;
    }
    if (object.id === 'OBJ_PLANT_GROWING') {
      const sprites = [
        [112, 312], [176, 312], [96, 312], [128, 312], [192, 312], [96, 312],
        [144, 312], [208, 312], [96, 312], [160, 312], [224, 312], [96, 312],
      ];
      const [x, y] = sprites[object.type] ?? sprites[2];
      this.drawSprite(context, tile(x, y), object.x, object.y);
      return;
    }
    if (object.id === 'OBJ_ANDROID_EGG') {
      let sprite;
      if (object.type === 100) sprite = tile(240, 276);
      else if (object.type === 101) sprite = tile(240, 312);
      else sprite = tile(208 + Math.floor((object.type % 4) / 2) * 16, 216 + (object.type % 2) * 12);
      this.drawSprite(context, sprite, object.x, object.y);
      return;
    }
    if (object.id === 'OBJ_WATCHER') {
      this.drawSprite(context, tile(80 + (object._frame ?? 0) * 16, 60), object.x, object.y);
      return;
    }
    if (object.id === 'OBJ_TORCH') {
      const x = object.type === 0 ? 80 : 96 + (Math.floor(object._torchTime ?? 10) % 2 === 0 ? 0 : 16);
      this.drawSprite(context, tile(x, 348), object.x, object.y);
      return;
    }
    if (object.id === 'OBJ_WALL_DISSOLVE' || object.id === 'OBJ_WALL_SAND_DISSOLVE') {
      const frame = Math.min(4, Math.floor((1 - (object._dissolveTime ?? 5) / 5) * 5));
      const x = (object.id === 'OBJ_WALL_SAND_DISSOLVE' ? 64 : 0) + frame * 16;
      const y = object.id === 'OBJ_WALL_SAND_DISSOLVE' ? 168 : 60;
      this.drawSprite(context, tile(x, y), object.x, object.y);
      return;
    }
    if (object.id === 'OBJ_ANDROID') {
      this.drawGroundShadow(context, object.renderX ?? object.x, object.renderY ?? object.y, 0.62, 0.2);
      this.drawDimensionalSprite(
        context,
        tile(176 + object.type * 16, 120),
        object.renderX ?? object.x,
        object.renderY ?? object.y,
        0.72,
      );
      return;
    }
    if (object.id === 'OBJ_SCORPION') {
      let sprite;
      if (object.type === 0) sprite = tile(208, 168);
      else {
        const right = (object._lastDirection?.x ?? 0) > 0;
        const secondFrame = (object._motion?.progress ?? 0) > 0.5;
        sprite = tile((right ? 144 : 176) + (secondFrame ? 16 : 0), 168);
      }
      this.drawGroundShadow(context, object.renderX ?? object.x, object.renderY ?? object.y, 0.6, 0.16);
      this.drawDimensionalSprite(context, sprite, object.renderX ?? object.x, object.renderY ?? object.y, 0.76);
      return;
    }
    if (object.id === 'OBJ_SHARK') {
      const right = (object._lastDirection?.x ?? 0) > 0;
      const x = object._hunting ? (right ? 144 : 112) : (right ? 160 : 128);
      this.drawDimensionalSprite(context, tile(x, 120), object.renderX ?? object.x, object.renderY ?? object.y, 0.7);
      return;
    }
    if (object.id === 'OBJ_DOPPELGANGER') {
      const x = (object._motion?.progress ?? 0) > 0.5 ? 48 : 32;
      this.drawGroundShadow(context, object.renderX ?? object.x, object.renderY ?? object.y, 0.62, 0.2);
      const horizontal = (object._lastDirection?.x ?? 0);
      const vertical = (object._lastDirection?.y ?? 0);
      const facing = Math.abs(horizontal) > Math.abs(vertical)
        ? (horizontal < 0 ? 'left' : 'right')
        : (vertical < 0 ? 'up' : 'down');
      if (this.drawHero(
        context,
        facing,
        (object._motion?.progress ?? 0) > 0.5,
        object.renderX ?? object.x,
        object.renderY ?? object.y,
        0.72,
      )) return;
      this.drawDimensionalSprite(context, tile(x, 0), object.renderX ?? object.x, object.renderY ?? object.y);
      return;
    }

    this.drawSprite(
      context,
      spriteFor(object.id),
      object.renderX ?? object.x,
      object.renderY ?? object.y,
    );
  }

  drawRobot(context, object) {
    const seed = stableNumber(object.runtimeId);
    const variant = seed % 7;
    const secondFrame = (object._motion?.progress ?? 0) > 0.5;
    const spriteX = variant * 32 + (secondFrame ? 16 : 0);
    const colors = ROBOT_PALETTES[seed % ROBOT_PALETTES.length];
    this.drawGroundShadow(context, object.renderX ?? object.x, object.renderY ?? object.y, 0.58, 0.17);
    for (let layer = 0; layer < 3; layer += 1) {
      this.drawTintedSprite(
        context,
        tile(spriteX, 84 + layer * 12),
        object.renderX ?? object.x,
        object.renderY ?? object.y,
        colors[layer],
      );
    }
  }

  drawNpc(context, object) {
    const baseX = object.id === 'OBJ_DEALER' ? 64 : 128;
    const secondFrame = (object._motion?.progress ?? 0) > 0.5;
    const x = object.renderX ?? object.x;
    const y = object.renderY ?? object.y;
    const colorIndex = object.flag >= 0 && object.flag <= 4 ? object.flag : 4;
    this.drawGroundShadow(context, x, y, 0.62, 0.22);
    this.drawDimensionalSprite(context, tile(baseX + (secondFrame ? 16 : 0), 276), x, y, 0.8);
    this.drawTintedSprite(context, tile(baseX + 32, 276), x, y, NPC_COLORS[colorIndex][0]);
    this.drawTintedSprite(context, tile(baseX + 48, 276), x, y, NPC_COLORS[colorIndex][1]);
  }

  drawPlayer(context, engine) {
    const player = engine.player;
    if (player.visible === false) return;
    const overall = engine.inventoryHas('OBJ_OVERALL');
    if (!overall && this.heroSheet && !this.classicPlayerAnimation) {
      const secondFrame = Boolean(player.moving && engine.motion && engine.motion.progress > 0.5);
      this.drawGroundShadow(context, player.x, player.y, 0.62, 0.2);
      this.drawHero(context, player.facing, secondFrame, player.x, player.y);
      return;
    }
    let sprite;
    if (!player.moving || !engine.motion) {
      sprite = overall ? tile(0, 156) : tile(16, 0);
    } else {
      const secondFrame = engine.motion.progress > 0.5;
      sprite = overall
        ? tile(16 + (secondFrame ? 16 : 0), 156)
        : tile(32 + (secondFrame ? 16 : 0), 0);
    }
    this.drawGroundShadow(context, player.x, player.y, 0.58, 0.22);
    this.drawDimensionalSprite(context, sprite, player.x, player.y, 0.75);
  }

  drawStatusLine(context, engine) {
    context.fillStyle = '#ffffff';
    context.fillRect(0, 0, SCREEN_WIDTH, STATUS_HEIGHT);
    const isolator = tile(240, 0);
    for (let x = 0; x < 8; x += 1) {
      this.drawAtlasAt(context, isolator, x * TILE_WIDTH, 0);
      this.drawAtlasAt(context, isolator, (39 - x) * TILE_WIDTH, 0);
    }

    const statusCharlie = engine.motion?.tunnel
      ? tile(240, 120)
      : engine.inventoryHas('OBJ_OVERALL') ? tile(16, 156) : tile(32, 0);
    this.drawAtlasAt(context, statusCharlie, 8 * TILE_WIDTH + TILE_WIDTH / 2, 0);

    const garlic = Math.ceil(engine.garlic);
    if (garlic > 0) {
      if (garlic < 100) this.drawPixelText(context, 200, 0, String(garlic).padStart(2, '0'));
      else this.drawAtlasAt(context, tile(192, 24), 200, 0);
      this.drawAtlasAt(context, tile(192, 24), 184, 0);
    }

    const pointsLabel = this.gameData.text('TXT_STATUS_POINTS', 'Punkte');
    const livesLabel = this.gameData.text('TXT_STATUS_LIVES', 'Leben');
    this.drawPixelText(
      context,
      224,
      0,
      `${pointsLabel} ${String(Math.round(engine.points)).padStart(8, '0')} ${livesLabel} ${engine.lives}`,
    );

    if (engine.gold > 0) {
      this.drawAtlasAt(context, tile(96, 12), 416, 0);
      this.drawPixelText(context, 440, 0, String(engine.gold).padStart(3, ' '));
    }
    this.drawAtlasAt(context, tile(112, 12), 471, 0);
    this.drawPixelText(context, 488, 0, String(engine.inventory.size).padStart(2, ' '));
  }

  drawPixelText(context, x, y, value, color = '#000000') {
    let cursor = x;
    for (const character of String(value)) {
      const index = FONT_GLYPHS.indexOf(character);
      if (index >= 0) {
        const sourceX = (index % 16) * 8;
        const sourceY = 430 + Math.floor(index / 16) * 10;
        const font = this.fontContext;
        const width = 8 * this.renderScale;
        const height = 10 * this.renderScale;
        font.setTransform(1, 0, 0, 1, 0, 0);
        font.clearRect(0, 0, width, height);
        font.globalCompositeOperation = 'source-over';
        font.drawImage(
          this.tileset,
          sourceX * this.atlasScale,
          sourceY * this.atlasScale,
          8 * this.atlasScale,
          10 * this.atlasScale,
          0,
          0,
          width,
          height,
        );
        font.globalCompositeOperation = 'source-in';
        font.fillStyle = color;
        font.fillRect(0, 0, width, height);
        font.globalCompositeOperation = 'source-over';
        context.drawImage(this.fontCanvas, cursor, y, 8, 10);
      }
      cursor += 8;
    }
  }

  drawLighting(context, engine) {
    const darkness = engine.currentRoom.darkness;
    if (darkness === 0) return;
    const light = this.lightContext;
    light.setTransform(this.renderScale, 0, 0, this.renderScale, 0, 0);
    light.clearRect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT);
    light.fillStyle = darkness === 1 ? 'rgba(0,0,0,.8)' : '#000000';
    light.fillRect(0, STATUS_HEIGHT, WORLD_WIDTH, WORLD_HEIGHT);

    const cutLight = (gridX, gridY, radius) => {
      const centerX = gridX * TILE_WIDTH;
      const centerY = STATUS_HEIGHT + gridY * TILE_HEIGHT;
      light.save();
      light.globalCompositeOperation = 'destination-out';
      light.translate(centerX, centerY);
      light.scale(1, TILE_HEIGHT / TILE_WIDTH);
      const gradient = light.createRadialGradient(0, 0, 0, 0, 0, radius * TILE_WIDTH);
      gradient.addColorStop(0, 'rgba(0,0,0,1)');
      gradient.addColorStop(0.72, 'rgba(0,0,0,.92)');
      gradient.addColorStop(1, 'rgba(0,0,0,0)');
      light.fillStyle = gradient;
      light.beginPath();
      light.arc(0, 0, radius * TILE_WIDTH, 0, Math.PI * 2);
      light.fill();
      light.restore();
    };

    if (engine.inventoryHas('OBJ_LAMP')) cutLight(engine.player.x + 0.5, engine.player.y + 0.5, 5);
    for (const object of engine.roomObjects()) {
      if (object.id === 'OBJ_TORCH' && object.type > 0) cutLight(object.x + 0.5, object.y + 0.5, 6 - object.type / 4);
      if (object.id === 'OBJ_LAMP') cutLight(object.x + 0.5, object.y + 0.5, 3);
    }
    context.drawImage(this.lightCanvas, 0, 0, SCREEN_WIDTH, SCREEN_HEIGHT);
  }
}
