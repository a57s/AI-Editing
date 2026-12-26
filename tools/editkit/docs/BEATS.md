# Beat, Tempo und Bass-Drop

[Start](../README.md) · [Beispiel-JSON](../examples/beats.json) · [Beispiel-CSV](../examples/beats.csv) · [Schnittplan](../examples/timeline.json)

## Ohne Installation im Browser

1. Entpacke die ganze ZIP und öffne [START.html](../START.html) in einem Browser. Klicke oben auf **Beat-Erkennung**. Wähle die gewünschte Bildrate in den Projekteinstellungen, bevor du die Datei analysierst.
2. Wähle eine lokale Audiodatei. Der Browser analysiert die ganze Datei im Arbeitsspeicher. Nutze bei großen Videos lieber eine kurze WAV- oder MP3-Datei oder den Python-Befehl unten. Die unterstützten Formate hängen vom Browser ab.
3. Die Wellenform markiert passende Impulse türkis, ergänzte Zählzeiten grau und einen möglichen Drop orange. Lade `beats.json` für das Kit oder `beats.csv` für eine Tabelle herunter. Beide kannst du zusammen mit deiner Projektbeschreibung einer KI als Text geben.
4. Übernimm die Browser-Marken mit `--map beats.json`. Die normale Jobdatei auf der Startseite ist unabhängig und analysiert beim Rendern den gewählten Tonausschnitt mit Python. Wenn du die Browser-Marken in einem Job verwenden willst, entferne die Felder für Dauer, Offset, BPM und Drop und setze `"map": "beats.json"`.

Die lokale Schnellmessung nutzt die Web Audio API und zeitliche Energieänderungen in drei Frequenzbereichen. Die Python-Analyse arbeitet mit dem Frequenzspektrum. Kleine Abweichungen zwischen den beiden Methoden sind normal. Die Browser-Zeitmarken beginnen bei Dateianfang. Für einen Ausschnitt mit späterem Start erst eine neue Beatmap des Ausschnitts erzeugen.

## Nur Zeitmarken mit Python erzeugen

Für die Analyse reichen FFmpeg im Suchpfad sowie NumPy und SciPy. In der aktivierten Python-Umgebung aus dem Hauptordner starten. Wenn du bereits die vollständigen Abhängigkeiten installiert hast, kannst du die erste Zeile überspringen.

```bash
python -m pip install -r requirements-beats.txt
python kit.py beats --audio inputs/song.mp3 --fps 60 --output out/analyse
```

MP3, WAV, M4A oder die erste von FFmpeg lesbare Tonspur eines Videos funktionieren als Eingabe. Das Programm wählt den Audiostream mit Index 0. Ein eigener Song bleibt außerhalb des Vorlagenordners.

## Einen Ausschnitt aus einem Video nutzen

```bash
python kit.py plan --audio inputs/aufnahme.mp4 --start 4 --duration 12 --template velocity --fps 60 --output out/plan
python kit.py render --clip inputs/clip.mp4 --audio inputs/aufnahme.mp4 --map out/plan/beats.json --template velocity --fps 60 --output out/film
```

Der erste Befehl untersucht bis zu zwölf Sekunden Ton ab Sekunde vier der Quelldatei. Der zweite übernimmt den Zeitplan und die Tonposition. Die Bildquelle startet bei ihrem ersten Frame. **Alle Beat- und Drop-Zeiten beziehen sich auf den gewählten Tonausschnitt.** Ein Drop bei 6,25 s im Edit entspricht in diesem Beispiel 10,25 s in der Originalaufnahme und bei 60 fps dem Bild mit Index 375.

| Datei oder Feld | Bedeutung |
|---|---|
| `beats.json` | Wiederverwendbare Beatmap. Enthält `source_start`, `duration_sec`, `fps`, `frames`, `bpm` und Zeitmarken. |
| `beats.csv` | Alle Marken nach Zeit sortiert. In Tabellenprogrammen das Komma als Trennzeichen und den Punkt als Dezimalzeichen auswählen. |
| `beats` | Regelmäßiges Raster. Ein geschätzter Schlag kann auch in einer Pause liegen. |
| `attacks` | Gemessene deutliche Klangansätze, auch zwischen den Beats. |
| `strength` und `matched` | Relative Impulsstärke und Angabe, ob eine passende Spitze nahe dem Raster gefunden wurde. |
| `match_ratio` | Anteil der Rasterpunkte mit passendem Impuls. Der Wert misst die Übereinstimmung, keine Wahrscheinlichkeit für das richtige Tempo. |
| `drop` | Möglicher Bass-Wiedereinstieg mit `source = candidate`, manuell festgelegter Punkt oder `null`. |
| `timeline.json` | Mit `plan` und `render` erzeugter Schnittplan. Bildnummern beginnen bei 0. `start` gehört zur Einstellung, `end` bereits zur nächsten. |

## Korrigieren, wenn das Ohr etwas anderes sagt

1. Vergleiche mehrere Kicks mit `beats.csv`, am Anfang und am Ende. Ist der Schnitt nur zu hektisch, erhöhe zuerst `beats_per_shot` in der Vorlage.
2. Wenn jede zweite Kick fehlt, prüfe doppeltes Tempo. Fallen Schläge regelmäßig in die Zwischenräume, prüfe halbes Tempo. Gib mit `--bpm` einen Wert von 20 bis 360 vor.
3. Liegt das ganze Raster versetzt, setze `--offset` in Sekunden auf den ersten gewünschten Beat. Ein gesetzter Offset fixiert das regelmäßige Raster. Mit `--bpm` allein können sich die Marken noch an nahe Impulse anpassen.
4. Setze `--drop` auf den gewünschten Höhepunkt. Beim Rendern mit Eclipse und einem 3D-Modell beginnt dort der Glasbruch. Dafür muss mindestens ein vorheriges Bild existieren.
5. Bei wechselndem Tempo einzelne Marken direkt in der JSON-Datei verschieben. Bearbeite `seconds`, sortiere die Zeiten aufsteigend und speichere eine Kopie. Lösche unerwünschte Einträge oder setze `"drop": null`. Die Einstellung `bpm` allein verschiebt gespeicherte Einzelmarken nicht.

```bash
python kit.py plan --audio inputs/song.mp3 --duration 15 --bpm 85 --offset 0.12 --drop 5.77 --template eclipse --output out/korrigiert
python kit.py render --model inputs/model.glb --audio inputs/song.mp3 --map out/korrigiert/beats.json --template eclipse --output out/final
```

## Ein kleines eigenes Raster

Speichere dieses Beispiel als `inputs/takt.json`. Es funktioniert auch ohne Audiodatei.

```json
{
  "duration_sec": 2,
  "source_start": 0,
  "bpm": 120,
  "beats": [
    {"seconds": 0, "strength": 1.0},
    {"seconds": 0.5, "strength": 0.5},
    {"seconds": 1, "strength": 1.0},
    {"seconds": 1.5, "strength": 0.65}
  ],
  "drop": {"seconds": 1, "source": "manual"}
}
```

```bash
python kit.py plan --map inputs/takt.json --template eclipse --fps 60 --output out/raster
```

Bei `--map` stehen die Dauer und die Beat- und Drop-Zeiten in der JSON-Datei. Lasse `--bpm`, `--offset`, `--drop` und `--duration` auch in einer zugehörigen Jobdatei weg. Das Werkzeug berechnet die Bildnummern aus den Sekunden und der Zielbildrate neu. Ohne explizites `--start` gilt `source_start` aus der Beatmap. Für ein Ergebnis mit Ton muss zusätzlich `--audio` gesetzt sein. Eine CSV oder `timeline.json` dient der Kontrolle. Der Import erwartet die Beatmap im JSON-Format.

## Wie die Erkennung arbeitet

FFmpeg dekodiert den gewählten Ton zur Analyse mit 24 kHz in Mono. Alle 5 ms untersucht das Programm ein 60-ms-Fenster. Es kombiniert Bassanstieg und positive Änderungen im Frequenzspektrum, schätzt eine Periode über Autokorrelation im Bereich von ungefähr 65 bis 185 BPM und sucht den passenden Startpunkt. Regelmäßige Impulse können das Raster lokal nachführen. Die Ausgabe verwendet die gewählte Tonquelle und bleibt unabhängig von der Mono-Analyse.

Der Drop ist eine Schätzung aus dem Bassanstieg nach einem ruhigeren Abschnitt. Stimmen, Live-Tempo, Synkopen, sehr kurze Ausschnitte und gleichbleibender Bass können zu Fehlentscheidungen führen. Ohne belastbare Wiederholung bleibt `bpm` leer und der Editor erzeugt keine regelmäßigen Schnitte. Ein eigener Drop kann trotzdem eine Einstellung teilen. Ein stummer Test ohne Tonquelle nutzt standardmäßig ein vorgegebenes 120-BPM-Raster. Die Dateien unter `examples/` basieren auf gleichmäßig verteilten Testimpulsen.
