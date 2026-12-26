# EditKit · Start

Ein Paket für kurze Edits aus einem **3D-Modell oder einem Videoclip** und einer eigenen Tonspur. Als eigenständiges Beispiel ist das vollständige G63-Eclipse-Projekt unter [eclipse/](eclipse/README.md) erhalten. Das neue Werkzeug nutzt dessen Lichtbühne und einige Effekte. Die sechs Vorlagen erzeugen eigene Schnitte.

## Der schnellste Einstieg

1. Entpacke die ganze ZIP. Öffne [START.html](START.html) lokal im Browser. Wähle eine Vorschau und spiele sie ab.
2. Für den ersten Test genügen die mitgelieferte G-Klasse und [demo.json](demo.json). Die Demo ist stumm, drei Sekunden lang und hat 60 fps. Die Startseite und die sechs kurzen Videos funktionieren ohne Python.
3. Für eigene Dateien kopiere beispielsweise `model.glb` und `song.mp3` nach `inputs/`. Wähle in der Startseite die Dateinamen und speichere `job.json` neben `kit.py`. Alternativ bearbeite [project.json](project.json).
4. Für die Arbeit mit einem KI-Assistenten öffne [AI_START.md](AI_START.md). Dort steht ein direkt verwendbarer Auftrag in Deutsch und Englisch. Wenn eine KI keine ZIPs öffnen kann, kopiere den Inhalt von [AI_TEXT_ONLY.txt](AI_TEXT_ONLY.txt) in den Chat. Alle sechs Vorlagen stehen auch dort.
5. Wenn du nur die Beats brauchst, klicke in der Startseite auf **Beat-Erkennung**, wähle deine Audiodatei und speichere die Zeitmarken als JSON oder CSV. Dieser Weg funktioniert ohne Python im lokalen Browser. [So verwendest du die Zeitmarken.](docs/BEATS.md)

**Beispielauftrag für eine neue KI-Unterhaltung**

> Lies AI_START.md und KIT.json aus der ZIP. Nutze meinen Clip und meinen Song mit der Vorlage Velocity. Schneide auf die erkannten Beats und gib mir ein 9:16-Video in 1080 × 1920 mit 60 fps. Falls du nicht rendern kannst, gib mir eine fertige job.json mit dem lokalen Befehl.

## Lokale Installation

Getestet unter Linux mit Python 3.12. FFmpeg und ffprobe müssen über die Kommandozeile erreichbar sein. Die 3D-Ausgabe benötigt eine OpenGL-3.3-Umgebung, etwa EGL mit Mesa unter Linux. Das Clip-Rendering und die Beat-Erkennung funktionieren ohne 3D-Kontext. Zum Installieren der Pakete ist gewöhnlich Internet nötig. Der eigentliche Schnitt arbeitet lokal.

**Linux und macOS** im entpackten Ordner

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python kit.py doctor
python kit.py render --config demo.json
```

**Windows PowerShell** im entpackten Ordner

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe kit.py doctor
.\.venv\Scripts\python.exe kit.py render --config demo.json
```

In den weiteren Beispielen steht `python` für den Interpreter der Umgebung. In PowerShell kannst du direkt `.\.venv\Scripts\python.exe` verwenden. Die Windows- und macOS-Befehle wurden hier nicht ausgeführt.

## Drei Wege zum Edit

| Ziel | Befehl |
|---|---|
| Eigener Auftrag aus der Startseite | `python kit.py render --config job.json` |
| Eigenes Modell und Song | `python kit.py render --model inputs/model.glb --audio inputs/song.mp3 --template eclipse --duration 15 --output out/film` |
| Videoclip mit neuem Ton | `python kit.py render --clip inputs/clip.mp4 --audio inputs/song.mp3 --template velocity --duration 12 --output out/clip` |

Für das Tonmaterial eines Handymitschnitts genügt `--audio inputs/aufnahme.mp4`. Standard sind 1080 × 1920 und 60 fps. Teste zunächst mit `--size 360x640 --duration 3`. Ein Durchlauf verarbeitet eine Bildquelle. Kurze Clips werden bei Bedarf wiederholt und formatfüllend zugeschnitten. Der Clip-Ton wird nur verwendet, wenn du den Clip auch als Audioquelle angibst. Ohne Audio erzeugt das Programm ein stummes Video mit einem rechnerischen Takt.

## Was kommt heraus?

Im ausgegebenen Zielordner findest du `render.mp4`, `preview.jpg`, `beats.json`, `beats.csv`, `timeline.json`, die gewählte Vorlage und die Exportdaten. Bei 3D kommt `model.json` hinzu. Bei einem bereits belegten Ordner legt das Werkzeug einen Ordner mit neuer Nummer an.

| Weitere Hilfe | Inhalt |
|---|---|
| [Modelle](docs/MODELLE.md) | Import, Ausrichtung, Materialien, Animation, Blender |
| [Beats](docs/BEATS.md) | Tempo, erste Zählzeit, Drop, Zeitmarken und Korrekturen |
| [Vorlagen](docs/TEMPLATES.md) | Alle sechs Looks, Parameter und eigene JSON-Rezepte |
| [KI-Start](AI_START.md) | Auftrag, Funktionsumfang und Ausweichmöglichkeiten |
| [Schnittstelle](KIT.json) | Maschinenlesbarer Einstieg |
| [Quellen](docs/SOURCES.md) | Modell, Nutzungsbedingungen und Tests |
| [Originalprojekt](eclipse/README.md) | Spezifische G63-Kamerafahrten und Originalschnitt |

Die G63 von Ddiaz Design und ihre visuelle Bearbeitung sind auf nichtkommerzielle Nutzung unter CC BY-NC-SA 4.0 beschränkt. Für andere Projekte kannst du eigene Assets einsetzen.
