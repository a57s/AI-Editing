# Vom 3D-Modell zum fertigen Edit

[Start](../README.md) · [Vorlagen](TEMPLATES.md) · [Beat-Erkennung](BEATS.md)

Du brauchst ein statisches Modell mit Flächen. Für den ersten Versuch eignet sich **GLB** mit eingebetteten Texturen. Alle Befehle in dieser Anleitung starten im entpackten Hauptordner. Die Installation steht in der [README](../README.md).

## 1 · Erst die Bühne testen

```bash
python kit.py doctor
python kit.py render --config demo.json
```

Öffne `out/demo/render.mp4`. Du solltest die G-Klasse sehen und bei 1,5 s einen Glasbruch. Die stumme Demo hat 180 Bilder. Wenn der OpenGL-Test fehlschlägt, prüfe den Grafiktreiber bzw. unter Linux EGL und Mesa. Du kannst weiterhin Beats analysieren oder ein bereits gerendertes Video mit `--clip` bearbeiten.

## 2 · Eigene Dateien vorbereiten

| Format | Was in den Ordner `inputs/` gehört |
|---|---|
| GLB | Die Datei mit möglichst allen Texturen im Modell. Für den Einstieg `model.glb` nennen. |
| glTF | Die JSON-Datei mit der Endung .gltf und alle referenzierten Puffer und Texturen. Relative Unterordner beibehalten. |
| OBJ | Das Objekt, die zugehörige .mtl und die Bilder mit den dort referenzierten Dateinamen. |
| STL | Die Geometrie. Plane ein einfarbiges Material ein. |
| PLY | Ein Dreiecksnetz, optional mit Vertexfarben. Eine reine Punktwolke hat keine Flächen. |
| FBX oder BLEND | In Blender öffnen bzw. importieren und als GLB exportieren. |

Übernimm nur Assets, deren Nutzung für dein Projekt erlaubt ist. Lege zu eigenen Modellen eine kurze Textdatei mit Urheber, Quelle, Lizenz und Änderungen ab.

## 3 · In Blender für die Montage vorbereiten

1. Arbeite an einer Kopie. Öffne eine BLEND-Datei direkt oder wähle unter **Datei → Importieren** das Quellformat. Lösche den Standardwürfel, falls du in eine leere Szene importierst.
2. Richte das Objekt so aus, dass es in Blender auf der XY-Ebene steht. Wähle im Objektmodus die gewünschten Teile und nutze bei statischer Geometrie **Strg+A → Rotation und Skalierung**. Kontrolliere die Position der Teile anschließend in der Seitenansicht.
3. **Für die Selbstmontage** müssen mehrere Netze vorhanden sein. Belasse Räder, Türen, Karosserie, Scheiben und Haube als einzelne Objekte. Bei einem zusammengefügten Netz im Bearbeitungsmodus ein Bauteil auswählen und mit **P → Auswahl** abtrennen. **P → Nach losen Teilen** eignet sich nur für bereits getrennte Inseln und kann tausende Kleinteile erzeugen. Das Kit bewegt Teilnetze, keine nach Namen erkannten Baugruppen.
4. Prüfe Flächennormalen und UVs. Bei falsch herum sichtbaren geschlossenen Flächen im Bearbeitungsmodus alles auswählen und mit **Umschalt+N** nach außen neu berechnen. Verwende einfache Materialien mit Principled BSDF. Komplexe prozedurale Farben zuerst in eine UV-Textur backen.
5. Exportiere nur die gewünschten Objekte über **Datei → Exportieren → glTF 2.0**, Format **glTF Binary (.glb)**. Wähle die Option für ausgewählte Objekte, aktiviere Materialien und UVs und verwende die übliche Ausrichtung **+Y oben**. Lass Draco-Kompression für den ersten Test aus. Wandle nötige Modifikatoren auf der Arbeitskopie in Geometrie um.
6. Speichere unter `inputs/model.glb`. Öffne die exportierte Datei probeweise in einer neuen Szene. Kontrolliere, dass Texturen, Proportionen und Abstände stimmen und kein großer Bühnenboden mitexportiert wurde.

## 4 · Modell prüfen und ausrichten

```bash
python kit.py inspect --model inputs/model.glb --output out/infos
python kit.py render --model inputs/model.glb --template polar --size 360x640 --duration 3 --output out/ansicht
```

In `out/infos/model.json` stehen die Anzahl der Teilnetze und Dreiecke, Abmessungen vor und nach der automatischen Skalierung sowie bis zu 60 Materialnamen. Das Kit richtet die gewählte Hochachse nach oben, dreht das Modell, zentriert es horizontal und stellt seinen tiefsten Punkt auf den Boden. Es skaliert alle Teile gemeinsam. Das Seitenverhältnis bleibt erhalten.

| Symptom | Nächster Versuch |
|---|---|
| Das Auto liegt auf der Seite | Bei einem Z-up-Export `--up Z`, bei X-up `--up X` ausprobieren. Für negative Achsen z. B. `--up=-Z` schreiben. |
| Die Kamera beginnt am Heck | `--yaw 180` dreht das Modell. Bei seitlicher Front `--yaw 90` oder `--yaw -90` testen. |
| Das Modell erscheint winzig | In Blender weit entfernte Hilfsobjekte, Bodenflächen oder einzelne verirrte Vertices entfernen. |
| Die Bauteile bleiben zusammen | Bei `"multi_part": false` gibt es nur ein Netz. Bauteile vor dem Export trennen. Bei mehreren Netzen auch die erste Einstellung der Vorlage prüfen. |
| Der Bildrand schneidet Teile ab | Die Vorlage kopieren, in der ersten Fahrt beide `zoom`-Werte reduzieren und `punch` verkleinern. |
| Texturen fehlen | Die Pfade in glTF bzw. MTL kontrollieren oder als unkomprimiertes GLB mit UVs und eingebetteter Basisfarbe exportieren. |
| Das Rendern dauert lange | Mit 360 × 640 testen. Große verdeckte Innenräume und überflüssige Geometrie in einer Kopie reduzieren. |

## 5 · Zusammenbau und finaler Schnitt

```bash
python kit.py render --model inputs/model.glb --template assembly --bpm 120 --duration 4 --size 360x640 --output out/aufbau
python kit.py render --model inputs/model.glb --template assembly --audio inputs/song.mp3 --duration 15 --size 1080x1920 --fps 60 --output out/final
```

Wenn eine Achsenkorrektur nötig war, ergänze sie bei jedem Render oder speichere `"up": "Z"` und `"yaw": 90` in deiner Jobdatei. Beim Zusammenbau bewegen sich die Teilnetze in den ersten rund zwei Dritteln der ersten Einstellung an ihre gespeicherten Plätze. Für mehr Zeit erhöhe den ersten Wert von `beats_per_shot`. Ein früh gesetzter Drop kann diese Einstellung verkürzen.

## Grenzen der Darstellung

Der Renderer verarbeitet statische Dreiecksnetze, Grundfarbtexturen, Vertexfarben, einfache Metall- und Rauheitswerte sowie Emissionsfarben. Texturen werden für die Echtzeitdarstellung auf maximal 2048 Pixel pro Kante verkleinert. Sehr transparente Pixel werden ausgeschnitten. Durchsichtiges Glas mit Brechung und komplexe Blender-Materialien werden vereinfacht. Der Glasbruch ist ein separater Bildeffekt.

Skelettanimationen, Morph Targets, echte Radphysik und eingebettete Animationsspuren werden nicht abgespielt. Für solche Animationen kannst du sie in Blender als Video ausgeben und anschließend mit `--clip` schneiden. Die Zusatzbeleuchtung an genau vermessenen Scheinwerfern gilt für die mitgelieferte G63 in Standardausrichtung. Der allgemeine Import arbeitet mit den Materialien deines Modells.

Verwende für neue Modelle `kit.py`. Das archivierte `eclipse/mesh.py` und die vorberechnete Abschattung gehören zum ursprünglichen Fahrzeug. Lass `eclipse/car.glb` an seinem Platz.
