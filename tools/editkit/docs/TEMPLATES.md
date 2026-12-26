# Sechs Vorlagen für deinen Schnitt

[Startseite mit Vorschauen](../START.html) · [Installation](../README.md) · [3D-Modelle](MODELLE.md) · [Beats](BEATS.md)

Jeder Name verlinkt auf die stumme Vorschau. Die kleinen Vorschauen laufen mit 24 fps. Die normale Ausgabe ist auf 60 fps eingestellt.

| Look | Geeignet für | Beats pro Einstellung | Übergang | Datei |
|---|---|---|---|---|
| [Eclipse](../examples/eclipse.mp4) | Rot und Eisblau, Lichtring, Glasbruch am Drop | 2 · 1 · 1 · 2 | Kreisblende | [eclipse.json](../templates/eclipse.json) |
| [Velocity](../examples/velocity.mp4) | Schnelle Fahrten im Lichttunnel, starke Zoomimpulse | 1 · 1 · 2 | Seitlicher Wischer | [velocity.json](../templates/velocity.json) |
| [Assembly](../examples/assembly.mp4) | Einzelteile setzen sich im ersten Kamerabogen zusammen | 4 · 2 · 2 | Scan von oben | [assembly.json](../templates/assembly.json) |
| [Noir](../examples/noir.mp4) | Schwarz-Weiß mit langsamen Kamerabewegungen | 4 · 4 · 2 | Weiche Überblendung | [noir.json](../templates/noir.json) |
| [Ink](../examples/ink.mp4) | Kontrastreiche Grafik mit rotem Rasterdruck | 1 · 2 · 1 | Diagonaler Schnitt | [ink.json](../templates/ink.json) |
| [Polar](../examples/polar.mp4) | Kühle Produktaufnahmen und Details mit wenig Shake | 3 · 3 · 4 | Kreisblende | [polar.json](../templates/polar.json) |

## Einen Look ausprobieren

```bash
python kit.py templates
python kit.py render --config demo.json --template velocity --output out/velocity-test
python kit.py plan --map examples/beats.json --template polar --output out/polar-plan
```

Der zweite Befehl nutzt das mitgelieferte Modell. Der dritte zeigt den Einfluss der Vorlage auf den Schnittplan, ohne ein Video zu rendern. Mit derselben Beatmap kannst du zwei Looks direkt vergleichen.

## Job und Vorlage getrennt bearbeiten

- Die **Jobdatei** legt die Eingaben, die Länge, die Auflösung und den Ausgabeordner fest. Die [Beispieldatei](../project.json) erwartet Dateien unter `inputs/`. Pfade in einer Jobdatei sind relativ zu dieser Datei. Optionen auf der Kommandozeile haben Vorrang und verwenden den aktuellen Ordner.
- Die **Vorlage** legt Kamera, Bühne, Schnittfolge und Effekte fest. Du kannst einen vorhandenen Look kopieren oder das folgende Beispiel als `mein-look.json` im Hauptordner speichern. In der Jobdatei verweist `"template": "mein-look.json"` darauf.
- Nutze in JSON einen Dezimalpunkt, doppelte Anführungszeichen und keine Kommentare. Deine eigene Vorlagendatei kannst du direkt per Pfad verwenden. Die Auswahl auf der HTML-Startseite zeigt die sechs eingebauten Looks.

```json
{
  "id": "copper",
  "name": "Copper",
  "description": "Warme Kante, lange erste Fahrt und kurzer Gegenschnitt.",
  "room": [0, 1],
  "palette": ["#ff8338", "#ffd9ac"],
  "beats_per_shot": [4, 1, 2],
  "transition": "dissolve",
  "assemble_first": false,
  "glass_on_drop": false,
  "effects": {
    "punch": 0.06, "shake": 0.005, "roll": 3,
    "glow": 0.4, "split": 0.002, "flash": 0,
    "lines": 0.1, "ink": 0, "mono": 0
  },
  "shots": [
    {"yaw": [-42, 14], "pitch": [12, 4], "zoom": [0.86, 1.02]},
    {"yaw": [155, 198], "pitch": [7, 18], "zoom": [1.01, 0.92]}
  ]
}
```

```bash
python kit.py render --config demo.json --template mein-look.json --output out/copper
```

## So steuern die Werte den Schnitt

| Feld | Wirkung |
|---|---|
| `beats_per_shot` | Ganze Zahlen von 1 bis 64. Bei 120 BPM dauert ein Viererabschnitt rund zwei Sekunden. Ein Drop kann die Folge unterbrechen. Sehr kurze Schnitte unter rund 0,16 s werden gewöhnlich vermieden. |
| `shots` | Eine Liste von Fahrten. Jede Fahrt braucht für `yaw`, `pitch` und `zoom` ein Zahlenpaar aus Start- und Endwert. |
| `yaw` | Kamerawinkel um das Modell in Grad. Mit 350 bis 370 fährst du über die Nullmarke. 350 bis 10 fährt den langen Weg zurück. Der gleichnamige Jobwert dreht stattdessen das Modell einmalig. |
| `pitch` | Kamerahöhe als Winkel in Grad. Beginne mit 3 bis 25. Der Betrag muss unter 89 liegen. |
| `zoom` | Positiver Faktor. Werte unter 1 geben mehr Luft um das Motiv. Werte über 1 rücken näher heran. |
| `room` | 0 für Nebel, 1 oder 3 für die Ringbühne, 2 für den Tunnel. |
| `palette` | Lichtfarben als `#RRGGBB`. Bühne, Farbe, Kamerafahrt und Schnittfolge wiederholen sich jeweils unabhängig. |
| `transition` | `iris`, `whip`, `scan`, `slash` oder `dissolve`. Die Blende verwendet das letzte Bild der vorherigen Einstellung. |
| `assemble_first` | Bei `true` bewegen sich mehrere 3D-Teilnetze im ersten Shot zusammen. |
| `glass_on_drop` | Bei `true` zerspringt die vorherige Ansicht am gesetzten oder erkannten Drop in 3D. |

## Effekte abstimmen

Alle neun Felder unter `effects` in der Datei lassen. Setze einen Wert zum Abschalten auf 0. Die folgenden Bereiche sind Empfehlungen für den ersten Test.

| Feld | Startbereich | Wirkung |
|---|---|---|
| `punch` | 0 bis 0.18 | Kurzer Beat-Zoom |
| `shake` | 0 bis 0.03 | Abklingende Bewegung und Drehung nach einem Schlag |
| `roll` | 0 bis 14 | Seitliche Kameraneigung in Grad |
| `glow` | 0 bis 0.7 | Lichtsaum an hellen Stellen |
| `split` | 0 bis 0.02 | Rot-Blau-Versatz als Anteil der Bildbreite |
| `flash` | 0 bis 0.17 | Aufhellung bei Impulsen. Für ruhigere Edits 0 wählen. |
| `lines` | 0 bis 1 | Radiale Geschwindigkeitslinien |
| `ink` | 0 bis 1 | Anteil des rot-schwarzen Druckeffekts |
| `mono` | 0 oder 1 | Schwarz-Weiß. Für reines Schwarz-Weiß auch `ink`, `split` und `lines` deaktivieren und `dissolve` wählen. |

Bei **Videoclips** verarbeitet das Kit einen durchlaufenden Clip. Es setzt Zoom, Bildposition, Rotation, Blendeneffekte und Beat-Akzente auf das Bild. Der Clip wird mittig zugeschnitten und nötigenfalls wiederholt. Ein 30-fps-Clip liefert bei einer Ausgabe mit 60 fps weiterhin nur 30 verschiedene Quellbilder pro Sekunde. Die zusätzlichen Kamerabewegungen und Effekte werden für jedes Ausgabebild berechnet.

Bei **3D-Modellen** kommen der Kamerabogen im Raum, die Lichtbühne, Bodenspiegelung, Montage und Glasbruch hinzu. Für ein Projekt mit mehreren Quellclips oder einem Wechsel von Video zu 3D die Abschnitte getrennt rendern und in einem Schnittprogramm verbinden. Das [archivierte G63-Projekt](../eclipse/README.md) zeigt eine speziell programmierte Kombination.
