# ChatGPT-Bildprompts für „Insel der Ruinen“

## Bilder in dieser Reihenfolge hochladen

1. **LAYOUT / unveränderliche Geometrie**  
   `C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_21-02-18-945_486bfb.png`
2. **QUALITÄT / Material, Licht und Atmosphäre**  
   `C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_20-42-07-868_0919b3.png`
3. **ROBOT-3 / Lesbarkeit und Retro-Spielcharakter**  
   `C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_20-41-04-393_68ac98.png`
4. Optional: klassische Tobor-Referenz  
   `C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_20-40-11-748_6bc3f7.png`

Erzeuge jede Stilrichtung am besten in einem **neuen Chat**, damit ChatGPT nicht schrittweise vom unveränderlichen Layout abdriftet. Immer nur **ein Bild**, keine Fünfer-Collage, erzeugen lassen.

---

## Gemeinsamer Präzisionsblock

Diesen Block vollständig vor jede Stilrichtung setzen:

```text
Use IMAGE 1 as an immutable spatial layout and occupancy mask. Edit and restyle IMAGE 1; do not invent a new map. IMAGE 2 is a visual-quality reference only. IMAGE 3 is a gameplay-readability reference only. Never copy the composition of Images 2 or 3.

ABSOLUTE GEOMETRY LOCK:
- Preserve the exact wide landscape framing, camera position, orthographic near-top-down view, room boundaries and complete visible room from IMAGE 1. No crop, zoom, rotation, isometric conversion or perspective change.
- Preserve every occupied and empty area from IMAGE 1 one-for-one: the top forest belt and its central opening, the left forest mass, the right forest mass, all empty sand areas, the exact central path network, the irregular lower shoreline, every water cell, both parallel bridge lanes, the central rock formation, all three ruin groups, every wall segment, opening, doorway, roof segment, chest, coin, key, lamp, grate, marker, character and small plant marker.
- Keep the coastline, forest boundaries, paths, walls, bridge and rock formation in the exact same positions, lengths, widths and silhouettes as IMAGE 1. The room is based on a fixed 40 x 28 gameplay grid. Adjacent tiles may visually blend into seamless organic edges, but their occupancy must not expand into empty cells.
- Do not add, remove, move, merge, duplicate or resize gameplay objects. Do not add new trees, bushes, flowers, stones, shells, ruins, paths, buildings, statues, columns, boats, islands, cliffs or decorative props.
- Empty sand may receive only subtle non-semantic material texture, fine grain and lighting variation. It must not receive discrete scenery objects.
- Vegetation may overhang only from existing forest or plant cells. Water foam may exist only along the existing water/land boundary. Shadows must stay close to the object that casts them and must not imply additional obstacles.
- Preserve the upper HUD as an unchanged clean strip with exactly: “Punkte 00000000   Leben 3”. Do not garble, rewrite or decorate this text.

QUALITY REQUIREMENTS:
- Replace the crude repeated circles, flat rectangles, sterile grid lines and simple geometric placeholders of IMAGE 1 with professionally designed game-ready terrain and object art.
- Every material must have its own form language: layered vegetation canopies, irregular but connected path edges, translucent water depth, shoreline foam, eroded rock volumes, individual masonry blocks, believable roof caps, readable doors, bridge planks and distinctive small props.
- Use one consistent upper-left sunlight direction, baked contact shadows, restrained ambient occlusion, coherent scale and a clear foreground/midground hierarchy.
- Avoid obvious repeated stamps. Create several subtle variants inside occupied cells while preserving the exact cell occupancy and gameplay silhouette.
- Keep traversable ground calm and readable. Keep blocked terrain visually solid. Keep interactive props unmistakable at game scale.
- The result must look like a polished commercial game screenshot, not a level editor, vector diagram, procedural Pillow rendering, debug visualization or generic AI landscape.
- No text labels except the preserved HUD. No frame, no legend, no mockup border.

OUTPUT:
Create one complete high-resolution game screenshot in the same wide aspect ratio as IMAGE 1. Preserve the full room. Restyle only; do not redesign the layout.
```

---

# Stil 1 – Sonnige mediterrane Inselruinen

```text
ART DIRECTION: SUNLIT MEDITERRANEAN ADVENTURE REMAKE

Transform the locked layout into premium high-resolution 2D game art set on a warm Mediterranean island. Use softly hand-painted but crisp pre-rendered sprites and seamless tile transitions. This should be the closest quality direction to IMAGE 2 without copying its map.

- Ground: warm pale-gold beach sand with subtle grain, gentle sun bleaching and restrained tonal variation; no added pebbles or plants.
- Forest: dense Mediterranean maquis and olive-like foliage, layered irregular leaf clusters, warm yellow-green highlights, cooler dark green depth and soft edge shadows. No circular stamp pattern.
- Water: luminous turquoise-to-aquamarine shallows, visible depth variation inside existing water cells, fine white foam exactly along the locked shoreline, gentle transparent wave detail.
- Paths: worn pale limestone and compacted sand, naturally chipped edges inside the occupied path cells, seamless connections, no visible sterile square grid.
- Rocks: sunlit ivory limestone with warm ochre cracks, believable stacked volumes and tight contact shadows; preserve the exact rock-cell footprint.
- Ruins: weathered honey-colored limestone blocks, small terracotta roof caps only where roof cells already exist, eroded edges, subtle age stains and restrained attached vines that remain within existing wall silhouettes.
- Bridge: weathered sun-bleached timber, individually readable planks, dark gaps and coherent contact shadow.
- Props and hero: detailed, colorful, readable adventure-game sprites with consistent scale and upper-left lighting.

Mood: bright, welcoming, maritime, adventurous, warm summer noon. Rich and attractive but never cluttered. Not photorealistic, not cartoon-comic, not isometric.
```

---

# Stil 2 – Game of Robot 3 als hochwertiges 32-Bit-Remake

```text
ART DIRECTION: PREMIUM 32-BIT PIXEL-ART REMAKE

Restyle the locked room as meticulously hand-pixelled premium 32-bit game art. Preserve the clarity and bold map readability of IMAGE 3, but use far richer materials, cleaner silhouettes and a modern remaster level of craftsmanship.

- Render at a coherent pixel scale with crisp hard pixel clusters; no antialiasing blur, no vector circles, no noisy one-pixel confetti.
- Forest: organic connected canopy clusters with several distinct leaf shapes, dark interior depth, bright sun-facing crowns and irregular locked edges. Never use repeated circular stamps.
- Water: deep cobalt and bright cyan pixel bands, patterned wave highlights, a sharp readable foam edge on the exact shoreline.
- Ground and paths: warm sand with sparse dithering; red-gold stone or compact-earth paths with bold edge pixels and clearly connected junctions.
- Rocks: chunky multi-tone pixel clusters with strong highlights and dark undersides, not rows of identical white triangles.
- Ruins: individually shaded masonry blocks, strong dark openings, readable doors and roof caps, saturated but controlled Mediterranean colors.
- Props: iconic two-to-four-tone silhouettes with outlines only where needed; every coin, chest, key, grate, lamp and character must remain in its original position.
- Use a limited but vibrant palette, strong value separation and deliberate pixel-level texture variation.

Mood: classic PC adventure energy, immediately playable and charming, but visibly more sophisticated than old Tobor graphics. No smooth vector art, no modern soft painting, no isometric camera.
```

---

# Stil 3 – Modernes vorgerendertes 3D-Diorama

```text
ART DIRECTION: MODERN PRE-RENDERED 3D GAME DIORAMA

Transform the locked room into a polished modern pre-rendered 3D tile game while retaining the exact orthographic near-top-down camera and every occupied cell. The result should look like a high-budget remake whose 3D assets were rendered into efficient 2D sprite atlases.

- Use stylized physically based materials: fine sand roughness, translucent turquoise water, porous limestone, painted weathered masonry, aged timber and layered foliage.
- Forest cells become dense low-poly-to-mid-poly canopy masses with varied leaf volumes, coherent global lighting and tight baked shadows, but no vegetation outside the locked forest footprint.
- Paths become shallow embedded stone surfaces with bevelled edges and sand accumulation contained within path cells.
- Rocks become sculpted limestone formations with believable mass and erosion, keeping the exact original footprint and gameplay silhouette.
- Ruins use dimensional stone blocks, narrow ledges and roof caps; do not increase wall thickness into adjacent empty cells.
- Water receives subtle refraction, depth color and small foam only along the existing shoreline; no reflections that hide gameplay.
- Props and hero are compact, readable 3D characters and objects rendered with the same camera and scale.
- Use warm upper-left sunlight, soft baked ambient occlusion and short contact shadows. Keep all walkable areas unobstructed.

Mood: premium miniature island adventure, tactile and believable, bright and inviting. Not isometric, not toy-like plastic, not clay, not a free-standing floating island, no depth-of-field blur.
```

---

# Stil 4 – Koloniale tropische Abenteuerinsel

```text
ART DIRECTION: TROPICAL COLONIAL ISLAND ADVENTURE

Restyle the locked room as a richly illustrated tropical island adventure with sun-bleached colonial-era materials. Preserve every wall, opening and object from IMAGE 1; the cultural direction changes materials and craftsmanship only, never geometry.

- Ground: warm cream sand with subtle coral-beige tonal variation and clean traversable readability.
- Forest: lush layered tropical broadleaf canopy, emerald and deep teal shadows, occasional warm sunlit leaf tips only inside existing forest cells. No new palm trees or isolated plants.
- Water: clear Caribbean turquoise with darker blue depth, narrow white lace foam on the exact shoreline.
- Paths: aged coral-stone paving and compact sand, rounded wear and small cracks contained inside path cells.
- Ruins: sun-faded cream stucco over coral-stone masonry, restrained turquoise paint remnants and terracotta caps only on existing roof/wall elements. No new windows, balconies or buildings.
- Rocks: pale coral limestone with warm peach shadows and irregular erosion.
- Bridge: dark tropical hardwood planks with brass or rope details integrated only into the existing bridge sprite.
- Props and hero: colorful classic adventure-game sprites with strong silhouettes and slightly richer saturated accents.

Mood: bright Caribbean exploration, sun, salt and history; colorful but not kitschy. High-resolution illustrated game art, not comic outlines, not isometric, no added decorative architecture.
```

---

# Stil 5 – Wilde verlorene Insel, realistisch gemalte Ruinen

```text
ART DIRECTION: WILD LOST-ISLAND RUINS, CINEMATIC 2D GAME ART

Restyle the locked room as a more rugged, mysterious and natural lost island while keeping the surface scene bright enough for clear gameplay. Use realistic hand-painted 2D sprites and tile-compatible organic silhouettes, not a free-form concept painting.

- Ground: sunlit pale sand with slightly cooler shadow pockets and subtle wind-worn texture; no extra debris.
- Forest: dense wild coastal jungle with layered leaf species, deep green interior mass, bright rim-lit upper leaves and uneven but exactly locked boundaries.
- Water: saturated teal ocean with transparent shallows, stronger depth transitions and energetic but narrow foam along the existing irregular coastline.
- Paths: weathered ancient sandstone slabs partly softened by sand, but fully visible and strictly contained in path cells.
- Rocks: rugged layered sandstone and pale volcanic inclusions, strong sculpted volume and warm/cool light separation; exact footprint unchanged.
- Ruins: ancient eroded sandstone masonry with carved surface wear, dark readable openings and restrained moss attached only to existing walls. No extra columns, statues or temple structures.
- Bridge: heavy aged hardwood with wet darkened ends and clear individual planks.
- Props and hero: realistic but strongly readable painted sprites, slightly brighter accent colors than the environment.

Mood: adventurous, ancient and slightly mysterious, with brilliant coastal sunlight and richer natural depth. Not dark horror, not overgrown beyond occupied vegetation cells, not photorealistic photography, not a matte painting.
```

---

## Korrekturprompt: Layout ist verändert worden

```text
Discard the changed composition and redo this as an image edit of IMAGE 1. Geometry is not negotiable. Match IMAGE 1 at pixel level for the coastline, water occupancy, forest boundaries, all path centerlines and widths, bridge lanes, rock footprint, every ruin wall, doorway, opening, prop and character. Do not add or remove anything. Apply the selected art style only inside the corresponding existing regions. Preserve empty sand as empty sand. Keep the camera, crop, aspect ratio and HUD unchanged.
```

## Korrekturprompt: Es sieht wieder flach oder prozedural aus

```text
Keep the locked geometry unchanged, but raise the asset quality substantially. Replace repeated circles, rectangles, triangles, uniform grid lines and flat fills with individually designed professional game sprites: layered canopy volumes, eroded masonry, sculpted rock forms, coherent path edging, translucent water depth, foam, bevels, baked contact shadows and material-specific microtexture. Do not solve this by adding scenery. Improve form, material, light and silhouette only within already occupied cells.
```

## Korrekturprompt: ChatGPT hat freie Dekoration erfunden

```text
Remove every plant, flower, rock, shell, ruin, path extension, building detail or prop that has no exact counterpart in IMAGE 1. Empty sand must contain only continuous sand grain and lighting, never discrete scenery. Forest overhang may originate only from occupied forest cells. Wall decoration must remain attached inside existing wall silhouettes. Preserve all legitimate original props one-for-one.
```

## Korrekturprompt: Bild ist zu isometrisch oder beschnitten

```text
Return to the exact orthographic near-top-down camera, full-room framing and wide aspect ratio of IMAGE 1. No isometric projection, no horizon, no cinematic camera angle, no zoom and no crop. Every room edge, the complete lower water area and the entire upper forest belt must remain visible.
```

## Korrekturprompt: Es ist nur eine Farbvariante

```text
This must be a complete art-direction redesign, not a palette swap. Redesign the shape language and rendering of every asset family while preserving its locked footprint: ground texture, connected path edges, forest canopy structure, water and foam, rock construction, masonry blocks, roof treatment, doors, bridge, props, character, lighting and contact shadows. Keep geometry identical, but make the selected style unmistakable even in grayscale and at thumbnail size.
```

## Wichtiger Realitätscheck

ChatGPT kann die Komposition mit diesen Vorgaben wesentlich besser erhalten, garantiert aber keine pixelgenaue 40-x-28-Belegung. Die generierten Bilder sind daher **Art-Direction-Mockups**. Vor einer Umsetzung muss das gewählte Bild wieder gegen `mockup-room.json` beziehungsweise die echte `rooms.json` geprüft und in echte ID-basierte Tiles/Sprites zerlegt werden.
