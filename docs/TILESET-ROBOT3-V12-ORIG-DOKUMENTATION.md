# Bildatlas-Dokumentation: `tileset-robot3-v12-orig.png`

Diese Dokumentation bezieht sich ausschließlich auf die Datei:

`public/games/insel-der-ruinen/tileset-robot3-v12-orig.png`

Sie beschreibt die PNG als eigenständigen Bildatlas und als Vorlage für Bild-KI. Es geht hier um:

- Bildgröße und Raster,
- Position und Inhalt jeder relevanten Zelle,
- zusammengehörige Animationsbilder,
- Proportionen und Ausrichtung,
- Transparenz,
- nahtlose Kanten,
- zusammengesetzte Mehrzellenmotive,
- und Anforderungen an neu generierte Varianten.

Die Datei selbst enthält nur Einzelbilder. Sie „bewegt“ nichts von allein. Wenn unten „Animation“ steht, bedeutet das: Mehrere benachbarte Zellen sind als aufeinanderfolgende Bilder derselben Bewegung gezeichnet.

## 1. Unveränderliche technische Daten

| Eigenschaft | Wert |
|---|---:|
| Dateiformat | PNG mit RGBA |
| Gesamtbreite | 512 Pixel |
| Gesamthöhe | 1024 Pixel |
| reguläre Zellbreite | 32 Pixel |
| reguläre Zellhöhe | 24 Pixel |
| Rasterspalten | 16 |
| reguläre Bildreihen | R00 bis R29 |
| Rasterursprung | links oben bei `(0,0)` |
| Abstand zwischen Zellen | 0 Pixel |
| Außenrand | 0 Pixel |
| transparente Pixel | 231.851 |
| sichtbare Pixel | 292.437 |
| vorhandene Alphawerte | ausschließlich 0 und 255 |

Die Datei darf beim Bearbeiten nicht skaliert, zugeschnitten, automatisch eingerahmt oder „an Inhalt angepasst“ werden.

## 2. Koordinatensystem

Jede reguläre Zelle wird als `Cxx/Ryy` bezeichnet:

- `C` = Spalte von links,
- `R` = Reihe von oben.

Das Pixelrechteck einer Zelle ist:

```text
x = Spalte × 32
y = Reihe × 24
Breite = 32
Höhe = 24
```

Beispiel:

```text
C10/R00
x = 10 × 32 = 320
y = 0 × 24 = 0
Rechteck = (320, 0, 32, 24)
```

### 2.1 X-Koordinaten der Spalten

| Spalte | X | Spalte | X |
|---|---:|---|---:|
| C00 | 0 | C08 | 256 |
| C01 | 32 | C09 | 288 |
| C02 | 64 | C10 | 320 |
| C03 | 96 | C11 | 352 |
| C04 | 128 | C12 | 384 |
| C05 | 160 | C13 | 416 |
| C06 | 192 | C14 | 448 |
| C07 | 224 | C15 | 480 |

### 2.2 Y-Koordinaten der regulären Reihen

| Reihe | Y | Reihe | Y | Reihe | Y |
|---|---:|---|---:|---|---:|
| R00 | 0 | R10 | 240 | R20 | 480 |
| R01 | 24 | R11 | 264 | R21 | 504 |
| R02 | 48 | R12 | 288 | R22 | 528 |
| R03 | 72 | R13 | 312 | R23 | 552 |
| R04 | 96 | R14 | 336 | R24 | 576 |
| R05 | 120 | R15 | 360 | R25 | 600 |
| R06 | 144 | R16 | 384 | R26 | 624 |
| R07 | 168 | R17 | 408 | R27 | 648 |
| R08 | 192 | R18 | 432 | R28 | 672 |
| R09 | 216 | R19 | 456 | R29 | 696 |

## 3. Transparenz

### 3.1 Alpha statt Hintergrundfarbe

Transparenz wird ausschließlich durch den Alphakanal beschrieben:

- Alpha 0: unsichtbar,
- Alpha 255: vollständig sichtbar.

Schwarz, Weiß, Gelb oder Magenta sind normale sichtbare Farben, wenn ihr Alpha 255 beträgt. Sie dürfen nicht als automatische Transparenzfarbe behandelt werden.

### 3.2 Harte Masken

Die Datei besitzt keine halbtransparenten Randpixel. Das hat drei Vorteile:

- keine dunklen Farbsäume,
- keine hellen Halos,
- klare Pixelkonturen auf jedem Hintergrund.

Eine Bild-KI darf zwar feinere Details erzeugen, sollte an der Silhouette aber weiterhin nur Alpha 0 oder 255 verwenden.

### 3.3 Transparente Zellbereiche

Bei Figuren, Gegenständen, Effekten, Pflanzen und Eckstücken muss alles außerhalb des Motivs transparent bleiben. Eine KI darf dort keinen schwarzen, weißen oder farbigen Zellhintergrund ergänzen.

Bei vollflächigen Boden-, Wasser-, Wald-, Mauer- und Felskacheln ist die Zelle dagegen absichtlich bis an die Außenkante sichtbar.

## 4. Proportionen und Anker

### 4.1 Einzelobjekte

Ein Einzelobjekt sitzt normalerweise:

- horizontal ungefähr mittig,
- mit seinem optischen Fußpunkt nahe dem unteren Zellenrand,
- mit transparentem Freiraum um die Silhouette.

Der Gegenstand darf nicht willkürlich bis an alle vier Zellränder vergrößert werden.

### 4.2 Figuren

Figuren bleiben vollständig innerhalb von 32×24 Pixeln. Zusammengehörige Bewegungsframes müssen:

- denselben Fußpunkt besitzen,
- dieselbe ungefähre Körperhöhe besitzen,
- denselben Schwerpunkt behalten,
- nur Arme, Beine, Blickrichtung oder Körperhaltung verändern.

Wenn der Körper zwischen Frames seitlich versetzt wird, wirkt die Figur später hüpfend oder vibrierend.

### 4.3 Landschaft

Landschaftskacheln dürfen ihre vorhandene Außenform nicht ändern. Realistischere Textur gehört in die Form hinein; die Form selbst ist der verbindliche Bauplan.

## 5. Regeln für nahtlose Kanten

### 5.1 Grundanschlüsse

```text
Nordkante ↔ Südkante der oberen Nachbarzelle
Ostkante  ↔ Westkante der rechten Nachbarzelle
Südkante ↔ Nordkante der unteren Nachbarzelle
Westkante ↔ Ostkante der linken Nachbarzelle
```

### 5.2 Sicherer Bearbeitungsbereich

Bei allen Landschaftszellen gilt für Bild-KI:

- Alphamaske vollständig erhalten,
- äußere 6 Pixel jeder 32×24-Zelle möglichst unverändert lassen,
- neue Details vor allem im Innenbereich von `x+6` bis `x+25` und `y+6` bis `y+17` erzeugen.

Damit bleibt die Außenkontur kompatibel, während die Mitte deutlich detaillierter werden kann.

### 5.3 Eckformen

Die Kürzel geben an, in welcher Ecke das Material sichtbar ist:

| Form | N | E | S | W |
|---|---|---|---|---|
| voll | Material | Material | Material | Material |
| NW | Material | offen | offen | Material |
| NE | Material | Material | offen | offen |
| SW | offen | offen | Material | Material |
| SE | offen | Material | Material | offen |

Materialkanten dürfen nur an Materialkanten derselben Landschaft anschließen. Offene Kanten treffen auf transparenten Untergrund oder eine ebenfalls offene Gegenseite.

### 5.4 Vollflächige Texturen

Bei einer vollflächigen Zelle müssen:

- linker und rechter Rand als wiederholbare Textur funktionieren,
- oberer und unterer Rand als wiederholbare Textur funktionieren,
- Helligkeit und Materialgröße an allen vier Kanten vergleichbar bleiben.

Große Steine, Baumkronen, Wellen oder Schatten dürfen nicht an einer Zellkante abgeschnitten erscheinen, wenn sie in der Gegenzelle nicht exakt fortgesetzt werden.

## 6. Vollständiger Katalog R00 bis R29

In den Tabellen bedeutet:

- **statisch**: ein einzelnes, unbewegtes Motiv,
- **Varianten**: verschiedene Typen oder Richtungen, keine zeitliche Bewegung,
- **Animation**: aufeinanderfolgende Bewegungs- oder Effektbilder,
- **Komposit**: mehrere Zellen werden deckungsgleich kombiniert,
- **Übergang**: Landschaftsteil mit verbindlicher transparenter Außenform.

### R00 – Figurenstart, Explosion und rote Mauer

| Zelle | Pixelrechteck | Darstellung | Art |
|---|---|---|---|
| C00 | `(0,0,32,24)` | leer bzw. transparent | Reserve |
| C01 | `(32,0,32,24)` | grüne Hauptfigur im Stand | statisch |
| C02 | `(64,0,32,24)` | Hauptfigur, Laufschritt A | Animation |
| C03 | `(96,0,32,24)` | Hauptfigur, Laufschritt B | Animation |
| C04 | `(128,0,32,24)` | kleine dunkle Explosionsfunken | Animation 1/6 |
| C05 | `(160,0,32,24)` | kleine orange Explosion | Animation 2/6 |
| C06 | `(192,0,32,24)` | größere orange Explosion | Animation 3/6 |
| C07 | `(224,0,32,24)` | große Explosion | Animation 4/6 |
| C08 | `(256,0,32,24)` | auslaufende Explosionsfunken | Animation 5/6 |
| C09 | `(288,0,32,24)` | letzte Funken | Animation 6/6 |
| C10 | `(320,0,32,24)` | vollflächige rote Ziegelmauer | nahtlos voll |
| C11 | `(352,0,32,24)` | rote Mauer in NE | Übergang NE |
| C12 | `(384,0,32,24)` | rote Mauer in SW | Übergang SW |
| C13 | `(416,0,32,24)` | rote Mauer in SE | Übergang SE |
| C14 | `(448,0,32,24)` | rote Mauer in NW | Übergang NW |
| C15 | `(480,0,32,24)` | grauer quadratischer Steinblock | statisch |

Nahtgruppe: C10 bis C14 müssen dieselbe Ziegelfarbe, Fugenstärke und Beleuchtungsrichtung besitzen.

### R01 – Ausgang, Zaun, Werte und Schriftstücke

| Zelle(n) | Pixelbereich | Darstellung | Art |
|---|---|---|---|
| C00 | `x0,y24` | rotes geschlossenes Ausgangsfeld | Zustand |
| C01 | `x32,y24` | geöffneter seitlicher Ausgang | Zustand |
| C02 | `x64,y24` | geöffneter vertikaler Ausgang | Zustand |
| C03 | `x96,y24` | graue Truhe/Bank | statisch |
| C04 | `x128,y24` | elektrischer Zaun | statisch |
| C05 | `x160,y24` | Totenschädel | statisch |
| C06 | `x192,y24` | Goldbarren | statisch |
| C07 | `x224,y24` | kleines Inventar-/Sacksymbol | statisch |
| C08 | `x256,y24` | heller Metall-/Platinbarren | statisch |
| C09 | `x288,y24` | harte graue Wandfläche | nahtlos voll |
| C10 | `x320,y24` | rote Ziegelwandvariante | nahtlos voll |
| C11 | `x352,y24` | Sanduhr/Uhr | statisch |
| C12 | `x384,y24` | Ausrufezeichen/Markierung | statisch |
| C13 | `x416,y24` | Zeitung/Notizzettel | statisch |
| C14 | `x448,y24` | roter Magnet | Variante |
| C15 | `x480,y24` | grüner Magnet | Variante |

### R02 – Sand, Pflanze, Pfeile und Sammelobjekte

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C04 | fünf lockere Sand-/Punktmuster | transparente Varianten |
| C05 | grüner Baum bzw. Tannenbaum | statisch |
| C06 | Pfeil nach rechts | Richtungsvariante |
| C07 | Pfeil nach oben | Richtungsvariante |
| C08 | Pfeil nach links | Richtungsvariante |
| C09 | Pfeil nach unten | Richtungsvariante |
| C10 | heller Diamant | Variante |
| C11 | blauer Diamant | Variante |
| C12 | Knoblauch | statisch |
| C13 | orangefarbener Beutel/Flasche | statisch |
| C14 | violette Flasche | statisch |
| C15 | Boden-/Nestmuster | statisch |

Alle Pixelrechtecke liegen bei `y=48`; X ergibt sich aus der Spaltentabelle.

### R03 – 15 Türen

| Zellen | Darstellung | Art |
|---|---|---|
| C00…C14 | 15 graue Türen mit verschiedenfarbigen Oberkanten und Schlössern | Farb-/Schlossvarianten |
| C15 | buntes Legacy-/Dekorfeld | statisch |

Alle Türen müssen exakt dieselbe Türform und Position behalten. Nur Kennfarbe und Schlossfarbe wechseln.

### R04 – 15 Schlüssel

| Zellen | Darstellung | Art |
|---|---|---|
| C00…C14 | 15 Schlüssel in unterschiedlichen Kennfarben | Farbvarianten |
| C15 | violett-gelbes Legacy-/Dekorfeld | statisch |

Alle Schlüssel besitzen dieselbe Silhouette und Ausrichtung. Eine KI soll nur Material, Licht und Kennfarbe verfeinern, nicht Größe oder Drehwinkel.

### R05 – Auflösung, Auge, Projektil und Munition

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C04 | rote Ziegelwand zerfällt von voll bis nahezu verschwunden | Animation 1/5 bis 5/5 |
| C05…C07 | drei Augen-/Beobachterzustände | Animation/Varianten |
| C08 | farbiger Doppel-/Klongegenstand | statisch |
| C09 | kleines rundes Projektil | statisch, transparente Umgebung |
| C10…C15 | sechs Munitionshaufen mit zunehmender Menge | Varianten |

Bei C00…C04 bleiben Wandposition und Zellkanten konstant; nur immer mehr Wandpixel verschwinden.

### R06 – Wasser und Tunnel

| Zelle | Darstellung | Art |
|---|---|---|
| C00 | helles/flaches Wasser | nahtlos voll |
| C01 | tiefes Wasser | nahtlos voll |
| C02 | kreisförmige Wasserbewegung | Effekt-/Wasservariante |
| C03 | gefährliches Wasser mit Ringmuster | nahtlos voll |
| C04 | transparente/kleine Wasserform | Reserve/Variante |
| C05 | Wasser in NW | Übergang NW |
| C06 | Wasser in SW | Übergang SW |
| C07 | Wasser in NE | Übergang NE |
| C08 | Wasser in SE | Übergang SE |
| C09 | grüne Wasserpflanze | statisch |
| C10 | harte braune Mauer-/Bodenfläche | nahtlos voll |
| C11 | blau-gelbes Tor-/Brückensymbol | statisch |
| C12 | Tunnel mit Öffnung oben | Übergang N |
| C13 | Tunnel mit Öffnung unten | Übergang S |
| C14 | Tunnel mit Öffnung links | Übergang W |
| C15 | Tunnel mit Öffnung rechts | Übergang E |

Wasser C00, C01 und C03 muss an allen vier Rändern dieselbe Wellenfrequenz und Grundfarbe besitzen. Die Eckmasken C05…C08 behalten ihre transparente Küstenkontur pixelgenau.

### R07 bis R09 – dreiteilige Roboterbilder

Die Spalten C00…C13 bilden sieben Roboterformen mit jeweils zwei Laufzuständen:

```text
Variante 0: C00, C01
Variante 1: C02, C03
Variante 2: C04, C05
Variante 3: C06, C07
Variante 4: C08, C09
Variante 5: C10, C11
Variante 6: C12, C13
```

| Reihe | Darstellung | Art |
|---|---|---|
| R07 | erste Farb-/Materialmaske jedes Roboters | Komposit |
| R08 | zweite Farb-/Materialmaske, deckungsgleich | Komposit |
| R09 | dritte Farb-/Materialmaske, deckungsgleich | Komposit |

Für jede Spalte müssen die drei Reihen exakt denselben Fußpunkt und dieselbe Teilform besitzen. Eine Bild-KI darf diese Reihen nicht als drei unabhängige Figuren interpretieren.

Zusätzliche Zellen:

| Zelle | Darstellung |
|---|---|
| C14/R07 | rundes Bodenauge/Zielpunkt |
| C15/R07 | Gitter |
| C14/R08 | helle/geöffnete Barriere |
| C15/R08 | geschlossene Barriere |
| C14/R09 | Treppe aufwärts |
| C15/R09 | Treppe abwärts |

### R10 – Sandmauer und Kreaturen

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00, C01 | zwei kleine Kreatur-/Fischgrafiken | Varianten |
| C02 | volle braune Sandmauer | nahtlos voll |
| C03 | Sandmauer NE | Übergang NE |
| C04 | Sandmauer SW | Übergang SW |
| C05 | Sandmauer SE | Übergang SE |
| C06 | Sandmauer NW | Übergang NW |
| C07 | Hai links, angreifend | Zustandsframe |
| C08 | Hai links, ruhig | Zustandsframe |
| C09 | Hai rechts, angreifend | Zustandsframe |
| C10 | Hai rechts, ruhig | Zustandsframe |
| C11…C13 | drei Android-/Roboterschritte | Animation 1/3 bis 3/3 |
| C14 | grauweißer Weg | nahtlos voll |
| C15 | kleine Tunnel-Figur | statisch |

### R11 – Dach, schwarze Mauer und Gegenstände

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00, C01, C02 | drei obere Dachsegmente | Mehrzellenmotiv |
| C03 | volle schwarze/graue Wand | nahtlos voll |
| C04 | schwarze Wand NE | Übergang NE |
| C05 | schwarze Wand SW | Übergang SW |
| C06 | schwarze Wand SE | Übergang SE |
| C07 | schwarze Wand NW | Übergang NW |
| C08 | weicher grauer Block | statisch |
| C09 | Lampe | statisch |
| C10 | Doppelgänger-/Maskengegenstand | statisch |
| C11 | Overall/Kleidung | statisch |
| C12…C14 | drei Sanddekorationen | transparente Varianten |
| C15 | transparent/Reserve |

### R12 – Dachunterteile, Ausrüstung, Rucksäcke, harter Sand

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C05 | sechs weitere Dachsegmente | Mehrzellenmotiv |
| C06 | Schwimmflossen | statisch |
| C07 | Schuhe | statisch |
| C08…C12 | fünf Rucksäcke/Säcke in unterschiedlichen Farben | Varianten |
| C13…C15 | drei harte Sand-/Bodenmuster | nahtlos voll |

### R13 – Figur mit Overall, Schatten und Brücke

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00 | Overall-Figur im Stand | statisch |
| C01, C02 | Overall-Figur, Laufschritt A/B | Animation |
| C03…C05 | drei Bodenschatten | transparente Varianten |
| C06 | ausgeschalteter Elektrozaun | Zustand |
| C07 | Wasserblock/Isolator | statisch |
| C08 | Start-/Markierungsfeld | statisch |
| C09, C10 | zwei Eimerzustände | Varianten |
| C11 | Holzbrücke | statisch |
| C12 | transparent/Reserve |
| C13…C15 | drei harte Sandmuster | nahtlos voll |

### R14 – Pflanzen, Messer, Auflösung und Skorpion

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C02 | grüne, rote und braune Pflanze | Varianten |
| C03 | Messer | statisch |
| C04…C08 | Sandmauer löst sich schrittweise auf | Animation 1/5 bis 5/5 |
| C09, C10 | Skorpion rechts, Schritt A/B | Animation |
| C11, C12 | Skorpion links, Schritt A/B | Animation |
| C13 | ruhender Skorpion | statisch |
| C14, C15 | harte Sandmuster | nahtlos voll |

### R15 – Eis, Höhlenkanten und Felsweg

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00 | gefährliches Eis | nahtlos voll |
| C01 | transparent/Reserve |
| C02…C13 | zwölf unterschiedliche Höhlen-/Felssilhouetten | Übergänge |
| C14 | vollflächiger Höhlenfels | nahtlos voll |
| C15 | Felsweg | nahtlos voll |

Für C02…C13 ist die vorhandene Alphamaske verbindlich. Sie bilden keine Animation, sondern zwölf unterschiedliche Rand- und Eckformen.

### R16 und R17 – römische Tafeln und Werkzeugvarianten

| Reihe | Darstellung | Art |
|---|---|---|
| R16, C00…C14 | Tafeln I bis XV | Varianten |
| R17, C00…C14 | passende Werkzeug-/Hackensymbole I bis XV | Varianten |
| C15/R16 | helle Spur-/Liniengrafik | statisch |
| C15/R17 | transparent/Reserve |

Tafeln und Werkzeuge sind paarweise nach Spalte zu verstehen.

### R18 und R19 – Logo, Ziel, Ei und Werkzeug

Die linken Bereiche C00…C09 enthalten zusammenhängende Teile eines großen TOBOR-/Logo- und Bannerbildes. Sie sind nicht als sechzehn unabhängige Motive zu gestalten.

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C10…C12/R18 | obere drei Zielsegmente | Mehrzellenmotiv |
| C10…C12/R19 | untere drei Zielsegmente | Mehrzellenmotiv |
| C13/R18, C13/R19, C14/R18, C14/R19 | vier Ei-/Brutstadien | Animation |
| C15/R18 | Samen | statisch |
| C15/R19 | Sichel | statisch |

Das Ziel bildet ein 3×2-Motiv. Alle sechs inneren Kanten müssen exakt fortlaufen.

### R20 – großes Logo und Bedienelemente

R20 enthält keine Reihe unabhängiger Landschaftskacheln. Sichtbar sind:

- weitere Teile des großen TOBOR-Schriftzugs,
- ein Zielbanner,
- Play-/Pause-Flächen,
- Cursor-/Auswahlgrafiken.

Bei einer KI-Neufassung sollte dieser Bereich entweder unverändert übernommen oder als zusammenhängende UI-Komposition bearbeitet werden.

### R21 – Wald, Pfad, Gras und Nahrung

| Zelle | Darstellung | Art |
|---|---|---|
| C00 | vollflächiger Wald | nahtlos voll |
| C01 | Wald in NW | Übergang NW |
| C02 | Wald in SW | Übergang SW |
| C03 | Wald in SE | Übergang SE |
| C04 | Wald in NE | Übergang NE |
| C05 | vollflächiger Wald, Variante B | nahtlos voll |
| C06 | vollflächiger Wald, Variante C | nahtlos voll |
| C07 | versteckter/verwachsener Waldpfad | nahtlos |
| C08, C09 | zwei Grasflächen | nahtlos voll |
| C10 | sichtbarer Waldpfad | nahtlos |
| C11 | Kompass | statisch |
| C12, C13 | zwei Nahrungs-/Brotvarianten | statisch |
| C14, C15 | transparent/Reserve |

Die Waldvarianten C00, C05 und C06 müssen untereinander an N/E/S/W ohne harte Zellgrenze mischbar sein.

### R22 – Grundfels und Berg

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C08 | neun vollflächige Fels-/Grundgesteinvarianten | nahtlos voll |
| C09 | sichtbarer Bergpfad | nahtlos |
| C10 | versteckter Bergpfad | nahtlos |
| C11…C14 | vier vollflächige Bergvarianten | nahtlos voll |
| C15 | zehnte Grundgesteinvariante | nahtlos voll |

### R23 – Ringe, Händler, Person und Ei

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C03 | roter, grüner, blauer und gelber Ring | Varianten |
| C04, C05 | Händler, Schritt A/B | Animation |
| C06, C07 | zwei Händler-Farbmasken | Komposit |
| C08, C09 | Person/NPC, Schritt A/B | Animation |
| C10, C11 | zwei Personen-Farbmasken | Komposit |
| C12…C14 | transparent/Reserve |
| C15 | aufgebrochenes Ei/Schlupfstadium | Animation |

### R24 und R25 – Bergübergänge

| Zellen | Darstellung | Art |
|---|---|---|
| C00…C07/R24 | gelbe Richtungspfeile | Richtungsvarianten |
| C00…C07/R25 | dieselben Richtungspfeile auf blauem Grund | Richtungsvarianten |
| C08…C11/R24 | vier Bergübergänge NE | Varianten gleicher Maske |
| C12…C15/R24 | vier Bergübergänge NW | Varianten gleicher Maske |
| C08…C11/R25 | vier Bergübergänge SW | Varianten gleicher Maske |
| C12…C15/R25 | vier Bergübergänge SE | Varianten gleicher Maske |

Die jeweils vier Zellen einer Berggruppe sind Materialvarianten, keine Animation.

### R26 – Teleport und Pflanzenwachstum

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C05 | zwei farbige Teleportgruppen aus Start, Ende und Basis | Mehrzellen-/Zustandsgruppe |
| C06 | ausgewachsene Pflanze | statisch |
| C07…C14 | acht Richtungs-/Wachstumsbilder | Animationsbausteine |
| C15 | letztes Schlupfstadium des Eis | Animation |

Die Pflanzenbilder C07…C14 behalten einen festen Mittelpunkt. Wachstum darf nicht als Verschiebung der gesamten Pflanze interpretiert werden.

### R27 – Fabrik, Spiegel, Eis, Platten und Dach

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00, C01 | Roboterfabrik aus/an | Zustände |
| C02, C03 | Spiegel diagonal `/` und `\` | Richtungsvarianten |
| C04…C08 | fünf Eiskanten/-flächen | Übergangsvarianten |
| C09 | Eisblock | statisch |
| C10…C12 | drei farbige Temperaturplatten | Zustände |
| C13…C15 | obere Reihe eines 3×3-Daches | Mehrzellenmotiv |

### R28 – Elektrotechnik, Zielscheibe, Schützen und Dach

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00, C01 | elektrische Tür aus/an | Zustände |
| C02, C03 | Bodenplatte aus/an | Zustände |
| C04 | Zielscheibe | statisch |
| C05…C08 | vier Schützenrichtungen im Normalzustand | Richtungsvarianten |
| C09…C12 | dieselben vier Schützenrichtungen im zweiten Zustand | Zustandsframes |
| C13…C15 | mittlere Reihe des 3×3-Daches | Mehrzellenmotiv |

### R29 – Markierungen, Fackel und Dach

| Zelle(n) | Darstellung | Art |
|---|---|---|
| C00…C04 | fünf farbige runde Markierungen | Varianten |
| C05 | Fackel/Feuerstelle aus | Zustand |
| C06, C07 | zwei Flammenbilder | Animation A/B |
| C08…C12 | transparent/Reserve |
| C13…C15 | untere Reihe des 3×3-Daches | Mehrzellenmotiv |

Das Dach C13…C15/R27…R29 bildet exakt:

```text
C13/R27  C14/R27  C15/R27
C13/R28  C14/R28  C15/R28
C13/R29  C14/R29  C15/R29
```

Alle sechs horizontalen und sechs vertikalen inneren Berührungskanten müssen bildlich fortlaufen.

## 7. Bereich unterhalb des 32×24-Rasters

### 7.1 Transparenter Abstand

Der Bereich:

```text
x = 0…511
y = 720…859
```

ist größtenteils transparent. Er trennt den regulären 32×24-Atlas vom unteren Schrift-/UI-Bereich.

### 7.2 Pixelschrift

Die Pixelschrift beginnt bei:

```text
x = 0
y = 860
```

Sie benutzt ein eigenes Raster:

- Glyphenbreite 16 Pixel,
- Glyphenhöhe 20 Pixel,
- 16 Glyphen pro Zeile,
- nicht am 24-Pixel-Hauptraster ausgerichtet.

Die Reihenfolge ist:

```text
abcdefghijklmnopqrstuvwxyzäöüß_ 
ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ^° 
0123456789.,!?'"-+=/\%()<>:;[]`´
$#&@*éúíóáýèùìòà
```

Die Buchstaben müssen innerhalb jedes 16×20-Feldes an derselben Grundlinie stehen. Eine KI sollte diesen Bereich möglichst nicht neu zeichnen, weil generative Modelle Buchstaben häufig verfälschen.

### 7.3 Untere UI- und Lichtmasken

Die rechte Hälfte unterhalb von `y=860` enthält:

- rote Rahmenfragmente,
- helle und dunkle Auswahlfelder,
- kleine Plus-/Punkt-/Rautensymbole,
- zwei Diskettensymbole,
- helle und dunkle Rechteckrahmen,
- eine große radiale Lichtmaske.

Diese Motive sind keine 32×24-Landschaftszellen. Sie müssen als zusammenhängende UI- und Maskenbereiche behandelt werden. Besonders die radiale Lichtmaske darf nicht gekachelt oder mit einer Landschaftstextur überschrieben werden.

## 8. Verbindliche Nahtgruppen

### 8.1 Rote Wand

```text
voll C10/R00
NE   C11/R00
SW   C12/R00
SE   C13/R00
NW   C14/R00
```

Gleiches Material, gleiche Fugen, identische Lichtquelle.

### 8.2 Schwarze Wand

```text
voll C03/R11
NE   C04/R11
SW   C05/R11
SE   C06/R11
NW   C07/R11
```

### 8.3 Sandmauer

```text
voll C02/R10
NE   C03/R10
SW   C04/R10
SE   C05/R10
NW   C06/R10
```

### 8.4 Wasser

```text
voll/flach C00/R06
voll/tief  C01/R06
gefährlich C03/R06
NW         C05/R06
SW         C06/R06
NE         C07/R06
SE         C08/R06
```

### 8.5 Wald

```text
voll A C00/R21
NW     C01/R21
SW     C02/R21
SE     C03/R21
NE     C04/R21
voll B C05/R21
voll C C06/R21
```

### 8.6 Berg

```text
voll: C11…C14/R22
NE:   C08…C11/R24
NW:   C12…C15/R24
SW:   C08…C11/R25
SE:   C12…C15/R25
```

### 8.7 Höhle

```text
Übergangsmasken: C02…C13/R15
volle Fläche:    C14/R15
```

Die zwölf Masken dürfen nicht gegeneinander vertauscht oder gespiegelt werden.

## 9. Vorgabe für eine Bild-KI

### 9.1 Empfohlene Methode

Nicht den gesamten Atlas frei neu generieren lassen. Besser:

1. Originaldatei als strukturelle Referenz verwenden.
2. Pro Materialfamilie oder kleiner Zellgruppe arbeiten.
3. Alphamaske und Zellposition sperren.
4. Nur sichtbare RGB-Pixel neu gestalten.
5. Äußere 6 Pixel der Landschaftszellen schützen.
6. Ergebnis wieder exakt an derselben Position einsetzen.

### 9.2 Positive Promptvorlage

```text
Überarbeite den bereitgestellten Sprite-Atlas innerhalb seiner bestehenden
Silhouetten. Behalte Canvasgröße 512×1024 Pixel, RGBA, Rasterursprung (0,0)
und 32×24 Pixel pro regulärer Zelle exakt bei. Keine Zelle verschieben,
vergrößern, verkleinern oder neu anordnen. Transparente Pixel bleiben
vollständig transparent. Erhalte sämtliche Außenkonturen und die äußeren
6 Pixel jeder Landschaftskachel. Gestalte nur die sichtbaren Flächen
detaillierter, sonniger, maritimer und plastischer. Alle Animationsframes
behalten denselben Fußpunkt, Maßstab und Schwerpunkt. Zusammengehörige
Wand-, Wasser-, Wald-, Berg- und Höhlenvarianten verwenden identische
Materialien, Lichtquelle und Kanten. Pixel-art-tauglich, klar lesbar,
keine Schriftänderungen.
```

### 9.3 Negative Promptvorlage

```text
Keine Größenänderung, kein Zuschneiden, keine neuen Ränder, keine Abstände
zwischen Zellen, kein neuer Hintergrund, keine schwarzen Rechteckflächen,
keine Änderung der Alphamaske, keine halbtransparenten Halos, keine
verschobenen Figuren, keine anderen Proportionen zwischen Frames, keine
vertauschten Kacheln, keine abgeschnittenen Großmotive, keine unleserliche
KI-Schrift, keine sichtbaren Kachelgrenzen, keine unterschiedlichen
Lichtquellen innerhalb derselben Materialfamilie.
```

## 10. Qualitätskontrolle eines KI-Ergebnisses

- [ ] Bild ist exakt 512×1024 Pixel.
- [ ] PNG besitzt einen Alphakanal.
- [ ] Transparenz ist nicht durch Schwarz oder Weiß ersetzt.
- [ ] Hauptraster beginnt exakt bei `(0,0)`.
- [ ] Jede reguläre Zelle ist exakt 32×24 Pixel.
- [ ] Keine Kachel wurde verschoben oder neu sortiert.
- [ ] R00/C04…C09 bildet weiterhin sechs Explosionsstufen.
- [ ] R05/C00…C04 und R14/C04…C08 bleiben Zerfallsfolgen.
- [ ] Roboterteile R07/R08/R09 sind pixelgenau deckungsgleich.
- [ ] Figurenframes besitzen denselben Fußpunkt.
- [ ] Wasser-, Wald-, Mauer-, Berg- und Höhlenalphamasken sind unverändert.
- [ ] Vollflächen sind horizontal und vertikal wiederholbar.
- [ ] Das Ziel C10…C12/R18…R19 ist nahtlos 3×2.
- [ ] Das Dach C13…C15/R27…R29 ist nahtlos 3×3.
- [ ] Schriftbereich ab y=860 ist nicht verschoben oder verfälscht.
- [ ] Transparenter Zwischenraum y=720…859 bleibt erhalten.

## 11. Rasterbilder

Die folgenden Dokumentationsbilder wurden direkt aus `tileset-robot3-v12-orig.png` erzeugt. Das grauweiße Schachbrett zeigt Transparenz; die magentafarbenen Linien gehören nicht zum Atlas.

- `docs/tileset-v12-raster-r00-r14.png`
- `docs/tileset-v12-raster-r15-r29.png`

