# Tileset-Dokumentation – Insel der Ruinen

Diese Dokumentation beschreibt den tatsächlichen Atlasvertrag der Webapp:

- die Rasterung und das Koordinatensystem,
- jede vom Spiel benutzte Atlaszelle,
- Animationen und zusammengesetzte Sprites,
- Transparenz und Ebenen,
- die Regeln für nahtlose Landschaftskanten,
- und einen sicheren Arbeitsablauf für eigene Änderungen.

Verbindliche technische Quellen sind:

- `src/tobor/object-registry.js`
- `src/tobor/renderer.js`
- `src/tobor/game-loader.js`
- `public/games/insel-der-ruinen/game.json`
- `public/games/insel-der-ruinen/rooms.json`

## 1. Wichtiger aktueller Zustand

Das Manifest verweist momentan auf:

`public/games/insel-der-ruinen/tileset-robot3-v12.png`

Diese Datei wurde nach ihrer Erzeugung verändert und hat momentan:

- 889 × 1769 Pixel,
- kein Alphaband,
- ein anderes, allgemeines RPG-Atlaslayout.

Sie erfüllt den unten dokumentierten Tobor-Atlasvertrag daher derzeit **nicht**. Mit ihr stimmen Kachelkoordinaten, Transparenz und Zuschnitt im Renderer nicht mehr.

Die intakte Sicherung des vorgesehenen HD-Atlas ist:

`public/games/insel-der-ruinen/tileset-robot3-v12-orig.png`

Eigenschaften der intakten Sicherung:

- 512 × 1024 Pixel,
- RGBA/32 Bit,
- ausschließlich Alpha 0 oder 255,
- 32 × 24 Pixel pro HD-Kachel,
- identisches logisches Layout wie das Original.

Das unveränderte Spieloriginal ist:

`public/games/insel-der-ruinen/tileset-original.png`

Eigenschaften des Originals:

- 256 × 512 Pixel,
- RGBA/32 Bit,
- 16 × 12 Pixel pro Kachel.

Die folgende Dokumentation bezieht sich auf dieses originale Layout und dessen korrekte 2×-HD-Fassung.

## 2. Raster und Koordinaten

### 2.1 Zwei Größen gleichzeitig

Die Spiellogik arbeitet weiterhin mit Tobors Originalmaß:

- logische Kachelbreite: 16 Pixel,
- logische Kachelhöhe: 12 Pixel,
- 16 Atlas-Spalten,
- Spaltennummern `C00` bis `C15`.

Die HD-Datei ist exakt doppelt so groß:

- HD-Kachelbreite: 32 Pixel,
- HD-Kachelhöhe: 24 Pixel,
- keine Abstände oder Ränder zwischen Kacheln.

`game.json` legt dafür `atlasScale: 2` fest. Der Renderer multipliziert alle originalen Quellkoordinaten mit 2.

### 2.2 Umrechnung

Für eine Zelle `C`/`R` gilt:

| Größe | X | Y | Breite | Höhe |
|---|---:|---:|---:|---:|
| Originalatlas | `C × 16` | `R × 12` | 16 | 12 |
| HD-Atlas | `C × 32` | `R × 24` | 32 | 24 |

Beispiel `OBJ_WALL`:

- Zelle: `C10/R00`
- Originalrechteck: `(160, 0, 16, 12)`
- HD-Rechteck: `(320, 0, 32, 24)`

Die im Quellcode verwendeten Werte wie `tile(160, 0)` sind immer Koordinaten des 256×512-Originalatlas.

### 2.3 Zielgröße auf dem Bildschirm

Eine Atlaszelle wird logisch weiterhin als 16×12-Spielpixel gezeichnet. Der Canvas selbst wird mit `renderScale: 2` ausgegeben. Dadurch entspricht eine 32×24-HD-Zelle im Browser normalerweise 32×24 echten Canvaspixeln, ohne Zwischenräume.

`imageSmoothingEnabled` ist für Atlasgrafiken deaktiviert. Harte Pixelkanten bleiben daher erhalten.

## 3. Transparenz

### 3.1 Technische Regel

Transparenz kommt ausschließlich aus dem Alphakanal:

- Alpha 0 = vollständig durchsichtig,
- Alpha 255 = vollständig sichtbar.

Die intakte HD-Sicherung enthält keine halbtransparenten Pixel. Das ist beabsichtigt.

Schwarz, Weiß oder Magenta sind **keine** Transparenzfarben. Wenn der Alphakanal fehlt, zeichnet der Browser diese Farben als sichtbare Rechtecke.

### 3.2 Export aus einem Bildprogramm

Beim Speichern unbedingt:

- PNG mit RGBA/Alphakanal verwenden,
- exakte Größe 512×1024 beibehalten,
- nicht zuschneiden,
- nicht „an Inhalt anpassen“,
- keine Außenränder hinzufügen,
- keine Kachelabstände hinzufügen,
- keine automatische Skalierung ausführen,
- keine Hintergrundebene einrechnen,
- keine JPEG-Kompression verwenden.

Für Landschaftsmasken und Sprites ist es am sichersten, Alpha nur als 0 oder 255 zu verwenden. Halbtransparente Randpixel erzeugen bei Pixelgrafik schnell dunkle oder helle Säume.

### 3.3 Ebenen

Der Renderer zeichnet in dieser Reihenfolge:

1. Grundfarbe und wiederholte Bodenstruktur,
2. Landschaftskacheln, Layer 0,
3. Gegenstände, Layer 10,
4. Spieler und bewegliche Figuren, Layer 11,
5. Beobachter und Schützen, Layer 15,
6. Brücke, Layer 20,
7. Dächer, Layer 30,
8. Beleuchtung,
9. Statuszeile.

Durchsichtige Bereiche einer Kachel zeigen also die darunterliegende Ebene.

## 4. Was gar nicht aus diesem Tileset kommt

Eine Änderung im Atlas ist bei folgenden sichtbaren Elementen wirkungslos oder nur ein Fallback:

| Element | Tatsächliche Quelle |
|---|---|
| moderne Hauptfigur | `public/assets/rokor-walk-summer-v4.png` |
| Hauptfigur-Karte | `public/assets/rokor-walk.json` |
| moderne Requisiten | `public/assets/tileset.png` und `public/assets/tileset.json` |
| Landschaftsersatzgrafiken | `public/assets/landscape-atlas-light.png` |
| Bodenstruktur | `ground-robot3-v12.png` |
| Höhlen-Grundstruktur | `cave-robot3-v12.png` |

Der Renderer ersetzt momentan diese Atlasobjekte durch moderne Requisiten:

- `OBJ_SAND_PLANT_0`, `_1`, `_2`
- `OBJ_TREE`
- `OBJ_NOTICE`
- `OBJ_ISOLATOR`
- `OBJ_BANK`
- `OBJ_STAIRS_UP`, `OBJ_STAIRS_DOWN`
- `OBJ_GRATE`
- `OBJ_ELECTRIC_FLOOR_PLATE_0`, `_1`
- `OBJ_MIRROR_0`, `_1`
- `OBJ_LAMP`
- eine brennende `OBJ_TORCH`

Ihre Atlaszellen müssen für Kompatibilität trotzdem bestehen bleiben, sind im aktuellen Spielbild aber nicht die primäre Darstellung.

## 5. Animationsprinzip

Der Atlas enthält keine Zeitangaben. Der Renderer entscheidet anhand des Objektzustands, welche Zelle gezeigt wird.

| Objekt | Frames | Ablauf |
|---|---:|---|
| klassische Charlie-Figur | 1 Standbild + 2 Schritte | Schritt 1 bis 50 % eines Feldweges, danach Schritt 2 |
| aktuelle HD-Hauptfigur | separates Sprite-Sheet | zwei Laufphasen je Blickrichtung |
| Overall-Figur | 1 Standbild + 2 Schritte | wie klassische Charlie-Figur |
| Explosion | 6 | gleichmäßig über standardmäßig 2,5 Sekunden |
| Roboter | 2 je Variante | Wechsel bei 50 % eines Feldweges |
| Android | 3 | Typ wird beim Start einer Bewegung zyklisch weitergeschaltet |
| Hai | 4 Zustände | links/rechts und ruhig/jagend |
| Skorpion | 1 ruhender + 4 laufende Zustände | links/rechts, jeweils zwei Schritte |
| Beobachter | 3 | zufälliger Frame ungefähr einmal pro Sekunde |
| Fackel | aus + 2 Flammenframes | brennend alternierende Darstellung |
| Mauerauflösung | 5 | über 5 Sekunden |
| Sandmauerauflösung | 5 | über 5 Sekunden |
| wachsende Pflanze | 12 Richtungs-/Wachstumszustände | Zustandsfolge, kein Endlosloop |
| Android-Ei | 6 sichtbare Stadien | vier zyklische Ei-Bilder, dann zwei Schlupfbilder |
| Schütze | je Richtung normal + Nachladebild | Nachladebild solange `_reload > 0` |
| NPC/Händler | 2 Bewegungsschritte + 2 Farbmasken | Schrittwechsel bei 50 % des Feldweges |

## 6. Nahtregeln für Landschaft

### 6.1 Grundregel

Benachbarte Zellen berühren sich ohne Überlappung:

- Nordkante einer Zelle trifft Südkante der Zelle darüber,
- Ostkante trifft Westkante der rechten Nachbarzelle,
- Südkante trifft Nordkante der unteren Nachbarzelle,
- Westkante trifft Ostkante der linken Nachbarzelle.

Es gibt kein automatisches Autotiling. `rooms.json` nennt für jedes Feld bereits die richtige Variante. Beim reinen Ersetzen der Grafik muss deshalb vor allem die vorhandene Maske erhalten bleiben.

### 6.2 Sicherste Bearbeitungsregel

Für jede 32×24-HD-Landschaftszelle:

- Alphamaske unverändert aus `tileset-robot3-v12-orig.png` übernehmen,
- äußere 6 HD-Pixel jeder Kante unverändert lassen,
- neue Details vorzugsweise nur im Rechteck `x+6 … x+25`, `y+6 … y+17` malen,
- bei vollflächigen Texturen gegenüberliegende Kanten als wiederholbare Textur behandeln.

Der Generator baut genau nach diesem Prinzip: strenge gemeinsame Außenkanten, ausdrucksvollere Mitte.

### 6.3 Bedeutung der Ecknamen

`NW`, `NE`, `SW`, `SE` bezeichnet den Teil der Kachel, in dem das Material liegt:

```text
NW | NE
---+---
SW | SE
```

Beispiel `OBJ_WATER_NE`: Wasser liegt vor allem oben rechts. Unten links bleibt transparent und zeigt den Untergrund.

### 6.4 Untergrund bei halben Kacheln

Bei halben Wand-, Wasser-, Wald-, Tunnel- und Bergkacheln kann `subType` zuerst einen Untergrund zeichnen. Danach folgt die transparente Übergangskachel.

| `subType` | zuerst gezeichneter Untergrund |
|---:|---|
| 1 | `OBJ_SAND#0` |
| 2 | `OBJ_WOOD_0` |
| 3 | `OBJ_WOOD_5` |
| 4 | `OBJ_WOOD_6` |
| 5 | `OBJ_GRASS_1` |
| 6 | `OBJ_MOUNTAIN_0` |
| 7 | `OBJ_MOUNTAIN_1` |
| 8 | `OBJ_MOUNTAIN_2` |
| 9 | `OBJ_MOUNTAIN_3` |
| 10 | `OBJ_PATH` |
| 11 | `OBJ_WALL` |
| 12 | `OBJ_WALL_BLACK` |
| 13 | `OBJ_WALL_HARD` |
| 14 | `OBJ_SAND_WALL` |
| 15 | `OBJ_SAND_WALL_HARD` |
| 16 | `OBJ_WATER_SHALLOW` |
| 17 | `OBJ_WATER_DEEP` |
| 18 | enthüllter Bergpfad |

Deshalb darf der transparente Teil einer Übergangskachel nicht mit einer festen Hintergrundfarbe gefüllt werden.

## 7. Exakte Übergangsfamilien

### 7.1 Rote Wand, schwarze Wand und Sandwand

Alle drei Familien benutzen dasselbe Prinzip:

| Form | rote Wand | schwarze Wand | Sandwand | Materialseiten |
|---|---|---|---|---|
| voll | `C10/R00` | `C03/R11` | `C02/R10` | N, E, S, W |
| NE | `C11/R00` | `C04/R11` | `C03/R10` | N und E |
| SW | `C12/R00` | `C05/R11` | `C04/R10` | S und W |
| SE | `C13/R00` | `C06/R11` | `C05/R10` | S und E |
| NW | `C14/R00` | `C07/R11` | `C06/R10` | N und W |

Eine materialtragende Seite muss an eine materialtragende Gegenseite anschließen. Eine offene Seite muss an offenen Grund oder an eine passend offene Übergangsseite anschließen.

Für alle Eckfamilien gilt damit folgende exakte Seitenlogik:

| Form | N | E | S | W |
|---|---|---|---|---|
| voll | Material | Material | Material | Material |
| NW | Material | offen | offen | Material |
| NE | Material | Material | offen | offen |
| SW | offen | offen | Material | Material |
| SE | offen | Material | Material | offen |

Konkrete Anschlussmengen innerhalb derselben Materialfamilie:

- Eine Material-Ostkante (`voll`, `NE`, `SE`) trifft rechts auf eine Material-Westkante (`voll`, `NW`, `SW`).
- Eine Material-Südkante (`voll`, `SW`, `SE`) trifft unten auf eine Material-Nordkante (`voll`, `NW`, `NE`).
- Eine offene Ostkante (`NW`, `SW`) trifft rechts auf offenen Untergrund oder eine offene Westkante (`NE`, `SE`).
- Eine offene Südkante (`NW`, `NE`) trifft unten auf offenen Untergrund oder eine offene Nordkante (`SW`, `SE`).

Diese Mengen beschreiben die grobe Materialbelegung. Die diagonale Pixelkontur innerhalb der Zelle bleibt trotzdem unverändert aus dem Original zu übernehmen.

### 7.2 Wasser

| Objekt | Zelle | Form |
|---|---|---|
| `OBJ_WATER_SHALLOW` | `C00/R06` | vollständig, flach |
| `OBJ_WATER_DEEP` | `C01/R06` | vollständig, tief |
| `OBJ_WATER_DEADLY` | `C03/R06` | vollständig, tödlich |
| `OBJ_WATER_NW` | `C05/R06` | Wasser im Nordwesten |
| `OBJ_WATER_SW` | `C06/R06` | Wasser im Südwesten |
| `OBJ_WATER_NE` | `C07/R06` | Wasser im Nordosten |
| `OBJ_WATER_SE` | `C08/R06` | Wasser im Südosten |

Flach und tief dürfen direkt aneinander liegen. Ihre Außenkanten müssen denselben Wassergrund besitzen. Die vier Eckzellen behalten dagegen zwingend ihre originale Alphamaske; nur der sichtbare Wasseranteil darf neu texturiert werden.

### 7.3 Wald

| Objekt | Zelle | Form |
|---|---|---|
| `OBJ_WOOD_0` | `C00/R21` | voll |
| `OBJ_WOOD_1` | `C01/R21` | Nordwest-Ecke |
| `OBJ_WOOD_2` | `C02/R21` | Südwest-Ecke |
| `OBJ_WOOD_3` | `C03/R21` | Südost-Ecke |
| `OBJ_WOOD_4` | `C04/R21` | Nordost-Ecke |
| `OBJ_WOOD_5` | `C05/R21` | voll, Texturvariante |
| `OBJ_WOOD_6` | `C06/R21` | voll, Texturvariante |
| enthüllter Waldpfad | `C10/R21` | Ersatz bei Kompass |
| `OBJ_WOOD_PATH` | `C07/R21` | versteckter Pfad |

`WOOD_0`, `WOOD_5` und `WOOD_6` müssen untereinander in allen vier Richtungen wiederholbar sein. Bei `WOOD_1` bis `WOOD_4` muss die Alphamaske exakt erhalten bleiben.

### 7.4 Berge

| Objekte | Zellen | Form |
|---|---|---|
| `MOUNTAIN_0…3` | `C11…C14/R22` | vier vollflächige Varianten |
| `MOUNTAIN_4…7` | `C08…C11/R24` | Nordost-Übergänge |
| `MOUNTAIN_8…11` | `C12…C15/R24` | Nordwest-Übergänge |
| `MOUNTAIN_12…15` | `C08…C11/R25` | Südwest-Übergänge |
| `MOUNTAIN_16…19` | `C12…C15/R25` | Südost-Übergänge |
| enthüllter Bergpfad | `C09/R22` | mit Kompass sichtbar |
| `OBJ_MOUNTAIN_PATH` | `C10/R22` | versteckter Pfad |

Die jeweils vier Zellen einer Eckgruppe besitzen dieselbe grobe Silhouette, aber verschiedene Materialdetails. Sie sind keine vier Animationsframes.

### 7.5 Höhlenmasken

`CAVE_12` ist die vollflächige Höhlentextur. `CAVE_0…11` sind Rand- und Eckmasken. Die folgende Prüftabelle nennt die Anzahl sichtbarer Originalpixel an `N/E/S/W`. Eine intakte Bearbeitung muss dieselbe Alphamaske behalten.

| Objekt | Zelle | sichtbare Randpixel N/E/S/W |
|---|---|---|
| `CAVE_0` | `C02/R15` | 16 / 9 / 13 / 12 |
| `CAVE_1` | `C03/R15` | 16 / 9 / 0 / 9 |
| `CAVE_2` | `C04/R15` | 16 / 12 / 11 / 8 |
| `CAVE_3` | `C05/R15` | 12 / 0 / 12 / 12 |
| `CAVE_4` | `C06/R15` | 12 / 12 / 12 / 0 |
| `CAVE_5` | `C07/R15` | 13 / 9 / 16 / 12 |
| `CAVE_6` | `C08/R15` | 0 / 9 / 16 / 9 |
| `CAVE_7` | `C09/R15` | 11 / 12 / 16 / 8 |
| `CAVE_8` | `C10/R15` | 0 / 8 / 12 / 0 |
| `CAVE_9` | `C11/R15` | 0 / 0 / 12 / 8 |
| `CAVE_10` | `C12/R15` | 13 / 8 / 0 / 0 |
| `CAVE_11` | `C13/R15` | 11 / 0 / 0 / 8 |
| `CAVE_12` | `C14/R15` | 16 / 12 / 16 / 12 |

Die Zahlen sind eine schnelle Kontrolle. Pixelgenaue Referenz bleibt die Alphamaske in `tileset-original.png`.

### 7.6 Tunnel

| Objekt | Zelle | offene Seite |
|---|---|---|
| `OBJ_TUNNEL#0` | `C12/R06` | Norden |
| `OBJ_TUNNEL#1` | `C13/R06` | Süden |
| `OBJ_TUNNEL#2` | `C14/R06` | Westen |
| `OBJ_TUNNEL#3` | `C15/R06` | Osten |

Die drei übrigen Seiten sind Höhlen-/Mauermaterial. Die Öffnung muss transparent bleiben.

### 7.7 Vollflächige Texturen

Diese Kacheln bedecken das komplette 16×12-Raster und benötigen wiederholbare Außenkanten:

- `OBJ_GRASS_0`, `OBJ_GRASS_1`
- `OBJ_HARD_SAND_0…7`
- `OBJ_BEDROCK_0…9`
- `OBJ_MOUNTAIN_0…3`
- `OBJ_CAVE_12`
- `OBJ_WALL`, `OBJ_WALL_BLACK`, `OBJ_WALL_HARD`
- `OBJ_SAND_WALL`, `OBJ_SAND_WALL_HARD`
- `OBJ_WATER_SHALLOW`, `OBJ_WATER_DEEP`, `OBJ_WATER_DEADLY`
- `OBJ_ICE_0…4`, `OBJ_ICE_DEADLY`
- `OBJ_PATH`

Bei diesen Zellen müssen rechte und linke Materialkante sowie obere und untere Materialkante optisch wiederholbar sein.

### 7.8 Dekorationen ohne Nahtzwang

Diese Landschaftselemente sind transparente Überlagerungen. Ihre Außenkante muss nicht an eine andere Kachel anschließen, soll aber transparent auslaufen:

- `OBJ_SAND#0…4`
- `OBJ_SAND_DECO_0…2`
- `OBJ_SAND_PLANT_0…2`
- `OBJ_SHADOW#0…2`
- Gegenstände, Figuren und Effekte.

## 8. Vollständiger Index der spielrelevanten Atlaszellen

Notation:

- `Cxx/Ryy` = logische Zelle,
- „statisch“ = kein Framewechsel im Renderer,
- „Zustand“ = separate Zelle für einen Spielzustand,
- „Animation“ = der Renderer wechselt zeitgesteuert oder bewegungsabhängig.

### R00

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00` | unbelegt/Fallback für unbekannte ID | nicht verwenden |
| `C01` | klassische Charlie-Standfigur | statisch; aktuelle Figur kommt aus separatem Sheet |
| `C02`, `C03` | klassische Charlie-Laufschritte; Doppelgänger-Fallback | 2 Bewegungsframes |
| `C04…C09` | Explosion 0…5 | 6 Frames über ca. 2,5 s |
| `C10` | `OBJ_WALL` | vollflächige rote Wand |
| `C11` | `OBJ_WALL_NE` | Übergang NE |
| `C12` | `OBJ_WALL_SW` | Übergang SW |
| `C13` | `OBJ_WALL_SE` | Übergang SE |
| `C14` | `OBJ_WALL_NW` | Übergang NW |
| `C15` | `OBJ_ISOLATOR` | statischer, schiebbarer Block; modern überschrieben |

### R01

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00` | `OBJ_ROOM_EXIT`, geschlossen | Zustand |
| `C01` | geöffneter seitlicher Raumausgang | Zustand |
| `C02` | geöffneter oberer/unterer Raumausgang | Zustand |
| `C03` | `OBJ_BANK` | statisch; modern überschrieben |
| `C04` | `OBJ_ELECTRIC_FENCE` | eingeschalteter Zustand |
| `C05` | `OBJ_SKULL` | statisch |
| `C06` | `OBJ_GOLD` und Statussymbol | statisch |
| `C07` | Status-/Inventarsymbol | nur Statuszeile |
| `C08` | `OBJ_PLATIN` | statisch |
| `C09` | `OBJ_WALL_HARD` | vollflächige harte Wand |
| `C10` | Legacy-Wandgrafik | derzeit nicht direkt referenziert |
| `C11` | `OBJ_CLOCK` | statisch |
| `C12` | `OBJ_EXCLAMATION_MARK` | statisch |
| `C13` | `OBJ_NOTICE` | statisch; modern überschrieben |
| `C14`, `C15` | `OBJ_MAGNET#0`, `#1` | zwei Gegenstandstypen, keine Animation |

### R02

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C04` | `OBJ_SAND#0…4` | statische, transparente Sanddekoration |
| `C05` | `OBJ_TREE` | statisch; modern überschrieben |
| `C06…C09` | `OBJ_ARROW_0…3` | vier Richtungen/Zustände |
| `C10`, `C11` | `OBJ_DIAMOND#0`, `#1` | zwei Gegenstandstypen |
| `C12` | `OBJ_GARLIC` | statisch |
| `C13` | `OBJ_ACID` | statisch |
| `C14` | `OBJ_ELEXIR` | statisch |
| `C15` | `OBJ_GROUND_NEST` | statisch |

### R03

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C14` | `OBJ_DOOR#0…14` | 15 statische Farb-/Schlosstypen |
| `C15` | Legacy-Grafik | nicht direkt referenziert |

### R04

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C14` | `OBJ_KEY#0…14` | Schlüssel passend zu Tür gleicher Nummer |
| `C15` | Legacy-Grafik | nicht direkt referenziert |

### R05

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C04` | Auflösung von `OBJ_WALL_DISSOLVE` | 5 Frames über 5 s |
| `C05…C07` | `OBJ_WATCHER`, Frames 0…2 | zufälliger Framewechsel |
| `C08` | `OBJ_CLONE` | statischer Gegenstand |
| `C09` | `OBJ_BULLET` | statisches Sprite, Position bewegt sich |
| `C10…C15` | `OBJ_MUNITION#0…5` | sechs Munitionsarten |

### R06

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00` | `OBJ_WATER_SHALLOW` | statische Wasserfläche |
| `C01` | `OBJ_WATER_DEEP` | statische Wasserfläche |
| `C02` | Legacy-Wassergrafik | nicht direkt referenziert |
| `C03` | `OBJ_WATER_DEADLY` | statische tödliche Wasserfläche |
| `C04` | Legacy-/Leerzelle | nicht direkt referenziert |
| `C05` | `OBJ_WATER_NW` | Eckmaske |
| `C06` | `OBJ_WATER_SW` | Eckmaske |
| `C07` | `OBJ_WATER_NE` | Eckmaske |
| `C08` | `OBJ_WATER_SE` | Eckmaske |
| `C09` | `OBJ_WATER_PLANT` | statisch |
| `C10` | `OBJ_SAND_WALL_HARD` | vollflächig |
| `C11` | Legacy-Grafik | nicht direkt referenziert |
| `C12…C15` | `OBJ_TUNNEL#0…3` | Öffnung N/S/W/E |

### R07, R08 und R09 – Roboter-Farbmasken

| Reihe | Zellen | Inhalt |
|---|---|---|
| `R07` | `C00…C13` | Roboter-Maske 1, sieben Varianten × zwei Schritte |
| `R08` | `C00…C13` | Roboter-Maske 2, exakt deckungsgleich |
| `R09` | `C00…C13` | Roboter-Maske 3, exakt deckungsgleich |

Der Renderer legt pro Roboter drei Masken derselben Spalte übereinander und färbt sie zur Laufzeit. Bei Änderungen müssen Silhouette, Frameposition und Ausrichtung über alle drei Reihen pixelgenau gleich bleiben.

Weitere Zellen:

| Zelle | Inhalt | Verhalten |
|---|---|---|
| `C14/R07` | `OBJ_SPOT` | nur mit passendem Ring sichtbar |
| `C15/R07` | `OBJ_GRATE` | statisch; modern überschrieben |
| `C14/R08` | offene Barriere | Zustand |
| `C15/R08` | `OBJ_BARRIER`, geschlossen | Zustand |
| `C14/R09` | `OBJ_STAIRS_UP` | modern überschrieben |
| `C15/R09` | `OBJ_STAIRS_DOWN` | modern überschrieben |

### R10

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00`, `C01` | Legacy-Kreaturengrafiken | derzeit nicht direkt referenziert |
| `C02` | `OBJ_SAND_WALL` | voll |
| `C03` | `OBJ_SAND_WALL_NE` | Übergang NE |
| `C04` | `OBJ_SAND_WALL_SW` | Übergang SW |
| `C05` | `OBJ_SAND_WALL_SE` | Übergang SE |
| `C06` | `OBJ_SAND_WALL_NW` | Übergang NW |
| `C07` | Hai links, jagend | Zustandsframe |
| `C08` | Hai links, ruhig | Zustandsframe |
| `C09` | Hai rechts, jagend | Zustandsframe |
| `C10` | Hai rechts, ruhig | Zustandsframe |
| `C11…C13` | Android Typ/Schritt 0…2 | zyklisch bei Bewegung |
| `C14` | `OBJ_PATH` | vollflächiger Weg |
| `C15` | Charlie-Tunnelsymbol | nur Statuszeile |

### R11

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00`, `C01`, `C02` | `OBJ_ROOF_0`, `_2`, `_4` | obere Dachsegmente |
| `C03` | `OBJ_WALL_BLACK` | voll |
| `C04` | `OBJ_WALL_BLACK_NE` | Übergang NE |
| `C05` | `OBJ_WALL_BLACK_SW` | Übergang SW |
| `C06` | `OBJ_WALL_BLACK_SE` | Übergang SE |
| `C07` | `OBJ_WALL_BLACK_NW` | Übergang NW |
| `C08` | `OBJ_ISOLATOR_SOFT` | statisch |
| `C09` | `OBJ_LAMP` | modern überschrieben |
| `C10` | `OBJ_DOPPELGANGER_ITEM` | statisch |
| `C11` | `OBJ_OVERALL` | Inventarobjekt |
| `C12…C14` | `OBJ_SAND_DECO_0…2` | transparente Dekoration |
| `C15` | Legacy-/Leerzelle | nicht direkt referenziert |

### R12

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C05` | `ROOF_1`, `_3`, `_5`, `_6`, `_7`, `_8` | weitere Dachsegmente |
| `C06` | `OBJ_FLIPPERS` | statischer Gegenstand |
| `C07` | `OBJ_SHOES` | statischer Gegenstand |
| `C08…C12` | `OBJ_BAGPACK#0…4` | fünf Rucksackstufen |
| `C13…C15` | `OBJ_HARD_SAND_0…2` | vollflächige Varianten |

### R13

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00` | Overall-Standfigur | Standframe |
| `C01`, `C02` | Overall-Laufschritte | zwei Bewegungsframes |
| `C03…C05` | `OBJ_SHADOW#0…2` | transparente Bodenschatten |
| `C06` | `OBJ_ELECTRIC_FENCE_OFF` | ausgeschalteter Zustand |
| `C07` | `OBJ_ISOLATOR_WATER` | statisch |
| `C08` | `OBJ_START_POSITION` | im Spiel unsichtbarer Marker |
| `C09`, `C10` | `OBJ_BUCKET#0`, `#1` | zwei Eimerzustände |
| `C11` | `OBJ_BRIDGE` | statisch, hoher Layer |
| `C12` | Legacy-/Leerzelle | nicht direkt referenziert |
| `C13…C15` | `OBJ_HARD_SAND_3…5` | vollflächige Varianten |

### R14

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C02` | `OBJ_SAND_PLANT_0…2` | statisch; modern überschrieben |
| `C03` | `OBJ_KNIFE` | statisch |
| `C04…C08` | Auflösung von `OBJ_WALL_SAND_DISSOLVE` | 5 Frames über 5 s |
| `C09`, `C10` | Skorpion rechts, Schritt 1/2 | Bewegungsframes |
| `C11`, `C12` | Skorpion links, Schritt 1/2 | Bewegungsframes |
| `C13` | ruhender Skorpion | Zustand |
| `C14`, `C15` | `OBJ_HARD_SAND_6`, `_7` | vollflächige Varianten |

### R15

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00` | `OBJ_ICE_DEADLY` | vollflächig |
| `C01` | unbelegt |
| `C02…C14` | `OBJ_CAVE_0…12` | Höhlen-Randmasken und Vollfläche |
| `C15` | `OBJ_BEDROCK_PATH` | statischer Pfad |

### R16 und R17

Diese Reihen enthalten römische Ziffern und alte Werkzeug-/Menügrafiken. Der aktuelle Webrenderer referenziert sie nicht als Raumkacheln.

### R18 und R19

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C10…C12/R18` | `OBJ_GOAL_0…2` | obere Zielsegmente |
| `C10…C12/R19` | `OBJ_GOAL_3…5` | untere Zielsegmente |
| `C13/R18`, `C13/R19`, `C14/R18`, `C14/R19` | Android-Ei, Stadien 0…3 | zyklische Ei-Frames |
| `C15/R18` | `OBJ_SEED` | statisch |
| `C15/R19` | `OBJ_SICKLE` | statisch |

Die übrigen Bereiche dieser Reihen sind Teile der alten TOBOR-/Menügrafik und werden nicht als Raumkacheln referenziert.

### R20

Legacy-Logo- und Menüelemente. Keine direkte Raumkachelreferenz im aktuellen Renderer.

### R21

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C06` | `OBJ_WOOD_0…6` | Waldfüllungen und Eckmasken |
| `C07` | `OBJ_WOOD_PATH` | versteckter Waldpfad |
| `C08`, `C09` | `OBJ_GRASS_0`, `_1` | vollflächige Varianten |
| `C10` | enthüllter Waldpfad | bei Kompass statt `WOOD_PATH` |
| `C11` | `OBJ_COMPASS` | statischer Gegenstand |
| `C12`, `C13` | `OBJ_FOOD#0`, `#1` | zwei Nahrungstypen |
| `C14`, `C15` | Legacy-/Leerzellen | nicht direkt referenziert |

### R22

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C08` | `OBJ_BEDROCK_0…8` | neun vollflächige Varianten |
| `C09` | enthüllter Bergpfad | bei Kompass sichtbar |
| `C10` | `OBJ_MOUNTAIN_PATH` | versteckter Bergpfad |
| `C11…C14` | `OBJ_MOUNTAIN_0…3` | vier vollflächige Varianten |
| `C15` | `OBJ_BEDROCK_9` | vollflächige Variante |

### R23

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C03` | `OBJ_RING#0…3` | vier Ringtypen |
| `C04`, `C05` | Händler, Schritt 1/2 | Bewegungsframes |
| `C06`, `C07` | Händler-Farbmasken 1/2 | über Bewegungsframe gelegt |
| `C08`, `C09` | NPC, Schritt 1/2 | Bewegungsframes |
| `C10`, `C11` | NPC-Farbmasken 1/2 | über Bewegungsframe gelegt |
| `C12…C14` | unbelegt/Legacy |
| `C15` | Android-Ei, Schlupfstadium 100 | Zustandsframe |

### R24 und R25

| Zellen | Inhalt | Verhalten |
|---|---|---|
| `C08…C11/R24` | `MOUNTAIN_4…7` | NE-Übergangsvarianten |
| `C12…C15/R24` | `MOUNTAIN_8…11` | NW-Übergangsvarianten |
| `C08…C11/R25` | `MOUNTAIN_12…15` | SW-Übergangsvarianten |
| `C12…C15/R25` | `MOUNTAIN_16…19` | SE-Übergangsvarianten |

`C00…C07` enthalten alte Pfeil-/Steuerungsgrafiken und werden im aktuellen Raumrenderer nicht direkt verwendet.

### R26

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00` | `OBJ_TELEPORT_START_0` | Startmarker |
| `C01` | `OBJ_TELEPORT_END_0` | im Spiel unsichtbar |
| `C02` | sichtbare Teleportbasis Typ 0 | unter Inhalt gezeichnet |
| `C03` | `OBJ_TELEPORT_START_1` | Startmarker |
| `C04` | `OBJ_TELEPORT_END_1` | im Spiel unsichtbar |
| `C05` | sichtbare Teleportbasis Typ 1 | unter Inhalt gezeichnet |
| `C06` | `OBJ_PLANT` | ausgewachsene Pflanze |
| `C07…C14` | Richtungs-/Wachstumsbilder | von zwölf Zuständen mehrfach benutzt |
| `C15` | Android-Ei, Schlupfstadium 101 | letzter Frame vor Android |

### R27

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00`, `C01` | `OBJ_ROBOT_FACTORY_0`, `_1` | zwei Zustände |
| `C02`, `C03` | `OBJ_MIRROR_0`, `_1` | zwei Ausrichtungen; modern überschrieben |
| `C04…C08` | `OBJ_ICE_0…4` | fünf Eisvarianten |
| `C09` | `OBJ_ICE_BLOCK` | schiebbarer Block |
| `C10…C12` | `OBJ_THERMOPLATE_0…2` | drei Zustände |
| `C13…C15` | `OBJ_ROOF_9…11` | obere Reihe eines 3×3-Daches |

### R28

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00`, `C01` | `OBJ_ELECTRIC_DOOR_0`, `_1` | geschlossen/offen |
| `C02`, `C03` | `OBJ_ELECTRIC_FLOOR_PLATE_0`, `_1` | aus/an; modern überschrieben |
| `C04` | `OBJ_TARGET` | statisch |
| `C05…C08` | `OBJ_SHOOTER_0…3` | vier Normalrichtungen |
| `C09…C12` | Schütze 0…3 beim Nachladen | vier Zustandsframes |
| `C13…C15` | `OBJ_ROOF_12…14` | mittlere Reihe des 3×3-Daches |

### R29

| Zelle(n) | Inhalt | Verhalten |
|---|---|---|
| `C00…C04` | Legacy-/Effektgrafiken | aktuell nicht direkt referenziert |
| `C05` | `OBJ_TORCH`, aus | Zustandsframe |
| `C06`, `C07` | brennende Fackel, Flamme 1/2 | alternierende Frames; modern überschrieben |
| `C08…C12` | unbelegt/Legacy |
| `C13…C15` | `OBJ_ROOF_15…17` | untere Reihe des 3×3-Daches |

## 9. Dächer und zusammengesetzte Mehrkachelobjekte

### 9.1 Erstes Dachset

Das erste Dachset ist unregelmäßig angeordnet:

```text
R11: ROOF_0  ROOF_2  ROOF_4
R12: ROOF_1  ROOF_3  ROOF_5  ROOF_6  ROOF_7  ROOF_8
```

Die Segmentnummer ist also nicht einfach `Zeile × Breite + Spalte`. `rooms.json` entscheidet über die Platzierung.

### 9.2 Zweites Dachset

`ROOF_9…17` ist ein reguläres 3×3-Set:

```text
R27:  9  10  11
R28: 12  13  14
R29: 15  16  17
       C13 C14 C15
```

Hier müssen die inneren Kanten exakt fortlaufen:

- `9.E ↔ 10.W`, `10.E ↔ 11.W`
- `12.E ↔ 13.W`, `13.E ↔ 14.W`
- `15.E ↔ 16.W`, `16.E ↔ 17.W`
- `9.S ↔ 12.N`, `12.S ↔ 15.N`
- `10.S ↔ 13.N`, `13.S ↔ 16.N`
- `11.S ↔ 14.N`, `14.S ↔ 17.N`

### 9.3 Ziel

Das Ziel besteht aus 3×2 Segmenten:

```text
R18: GOAL_0 GOAL_1 GOAL_2
R19: GOAL_3 GOAL_4 GOAL_5
       C10    C11    C12
```

Auch hier müssen alle inneren Horizontal- und Vertikalkanten fortlaufend gezeichnet werden.

## 10. Schrift und UI-Bereiche

Ab Originalkoordinate `y = 430` liegt die Pixelschrift. Sie verwendet **kein** 16×12-Raster:

- Glyphenbreite: 8 Pixel original / 16 Pixel HD,
- Glyphenhöhe: 10 Pixel original / 20 Pixel HD,
- 16 Glyphen pro Zeile,
- Start: Original `(0, 430)`, HD `(0, 860)`.

Die Zeichenreihenfolge kommt aus `FONT_GLYPHS` in `renderer.js`:

```text
abcdefghijklmnopqrstuvwxyzäöüß_ 
ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ^° 
0123456789.,!?'"-+=/\%()<>:;[]`´
$#&@*éúíóáýèùìòà
```

Die Schrift wird vom Renderer über ihre Alphamaske eingefärbt. Die sichtbare Farbe im Atlas ist deshalb weniger wichtig als Form und Alpha.

Zwischen den Raumkacheln bis `R29` und der Schrift befinden sich alte TOBOR-Logo-, Menü-, Auswahl- und Beleuchtungsgrafiken. Der aktuelle Webrenderer schneidet daraus keine Raumobjekte aus. Sie dürfen dennoch nicht verschoben werden, weil die Schrift feste absolute Y-Koordinaten besitzt.

## 11. Sicherer Bearbeitungsablauf

1. Nicht direkt die einzige Sicherung bearbeiten.
2. `tileset-robot3-v12-orig.png` duplizieren.
3. Kopie exakt 512×1024 und RGBA lassen.
4. Raster in der Bildbearbeitung auf 32×24 stellen, Ursprung `(0,0)`.
5. Für Landschaftselemente Alpha und äußere 6 Pixel sperren.
6. Bei Roboter-, NPC- und Händler-Masken alle übereinanderliegenden Reihen gemeinsam prüfen.
7. Keine Zellen verschieben, auch wenn freie Bereiche vorhanden sind.
8. Als PNG-32 exportieren.
9. Dateinamen in `game.json` eintragen.
10. Browser mit `Strg+F5` vollständig neu laden.

## 12. Abnahme-Checkliste

Vor dem Einsatz einer bearbeiteten Datei prüfen:

- [ ] exakt 512×1024 Pixel
- [ ] RGBA/Alphakanal vorhanden
- [ ] Kachelraster exakt 32×24
- [ ] kein Rand um das Gesamtbild
- [ ] keine Abstände zwischen Zellen
- [ ] keine automatische Interpolation/Weichzeichnung
- [ ] Landschafts-Alphamasken unverändert
- [ ] äußere 6 Pixel nahtkritischer Kacheln unverändert oder nachweislich kachelbar
- [ ] Roboter-Masken in R07/R08/R09 exakt deckungsgleich
- [ ] NPC-/Händlermasken in R23 deckungsgleich
- [ ] Explosion C04…C09/R00 vollständig
- [ ] Auflösungsframes R05 und R14 vollständig
- [ ] Schriftbereich ab HD-y 860 nicht verschoben
- [ ] `atlasScale` in `game.json` weiterhin 2
- [ ] im Browser Wald, Wasser, Mauern und Höhlen auf sichtbare Nähte prüfen
- [ ] Türen, Schlüssel, Inventar, Explosionen und Gegneranimationen prüfen

## 13. Visuelle Rasterübersichten

Die beigefügten Übersichten zeigen das unveränderte Original mit vergrößertem Raster:

- `docs/tileset-raster-r00-r14.png`
- `docs/tileset-raster-r15-r29.png`

Magenta Linien gehören nur zur Dokumentationsgrafik, nicht zum eigentlichen Tileset.
