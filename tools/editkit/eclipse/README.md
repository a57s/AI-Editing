# G63 ECLIPSE / 60 FPS

**17,367 Sekunden · 1080 × 1920 · 60 fps · 1.042 Bilder · H.264 / AAC**

Das Edit orientiert sich am neuen Ton. Der Bass setzt nach einer Pause bei rund 5,68 Sekunden wieder ein. Dort wechselt die Nahaufnahme der Scheinwerfer durch eine zerbrechende Glasfläche zur roten Bühne. Das letzte Kamerabild nähert sich der Startperspektive an. Kein zusätzlicher Text, keine separate Musik oder Effektspur.

## Schnitt

| Zeit | Bild und Bewegung |
|---|---|
| 0,00–0,73 s | Frontalaufnahme und Kameraschwenk mit roten Lichtspuren um die Karosserie. |
| 0,73–2,85 s | Schwarz-weißer Realclip in Bewegung, drei Bildstreifen in Rot und Schwarz-Weiß, Freisteller über schrumpfender Bildfläche. |
| 2,85–4,97 s | Glasbruch, umlaufende Lichtbahnen, Blitze, animierte Montage aus Einzelteilen und rotierende Kamera. |
| 4,97–5,68 s | Fahrt auf den Kühlergrill, Scheinwerfer und kurzer Wechsel zur Konturzeichnung. |
| 5,68–8,50 s | Bass-Einsatz, Glasbruch und roter Lichtring. Übergang über die Scheinwerfer in die kalte Heckansicht. |
| 8,50–11,32 s | Blaue Tunnelfahrt, Funken am Rad, zerbrechende Nahaufnahme und steigende Kamera. |
| 11,32–14,15 s | Rollen der Kamera über das Dach, Wechsel in den roten Tunnel, Rücklicht und Frontfahrt. |
| 14,15–17,37 s | Zoom durch den Stern, grafischer Rastereffekt mit Blitz, Rückfahrt zum Startwinkel. |

## Ton und Zeitmessung

Der Sound stammt ausschließlich aus der hochgeladenen Datei „ScreenRecording_12-26-2026 17-01-43_1.mp4“. Verwendet wurde der Abschnitt ab 0,53333 s bis etwa 17,90 s der Quellzeitachse (Stereo, 44,1 kHz). Sehr kurze Blenden an den Rändern verhindern harte Audioabbrüche. Der alte BMW-Ton und das separate Sounddesign sind nicht enthalten. Die Rechte am Ton sind separat zu klären. Der Upload ist vom Projektarchiv ausgenommen.

Die erste kräftige Transiente liegt bei etwa 0,56 Sekunden der Originalspur. Die folgenden Impulse haben rund 706 ms Abstand. Das Schnittraster liegt bei 85 BPM mit Zwischenakzenten. Die Kamera- und Effektwerte werden pro Bild berechnet. Die Aufnahmen von der Straße wurden mit 60 fps aus der 4K-Quelle entnommen. Für den Bildschirmausbruch wird ein freigestelltes Einzelbild animiert.

## Quellen und Nutzung

- 3D-Modell „2025 Mercedes-Benz G-Class AMG G 63“ von Ddiaz Design, https://sketchfab.com/ddiaz-design
- Original laut eingebetteten glTF-Daten https://sketchfab.com/3d-models/2025-mercedes-benz-g-class-amg-g-63-f583b5bfc17346c08573dc4f1edebefe
- Datei aus https://raw.githubusercontent.com/purohitshaswat-collab/Mercedes-g63/HEAD/2025_mercedes-benz_g-class_amg_g_63.glb . Das unveränderte GLB liegt bei. SHA-256 siehe SHA256SUMS.
- Modell und eigene visuelle Bearbeitung unter CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/ . Urheber nennen, nur nichtkommerziell verwenden und Bearbeitungen unter derselben Lizenz weitergeben. Änderungen im Render umfassen Material, Licht, Inszenierung, Kamerafahrten und Compositing. Keine Verbindung zu Mercedes-Benz.
- Realfilm ohne dessen Ton, mehrere Ausschnitte aus der Pexels-Aufnahme „The front end of a black Mercedes G-Class“ (2160 × 3840) https://www.pexels.com/video/the-front-end-of-a-black-mercedes-g-class-15526409/ . Separat unter https://www.pexels.com/license/ . Die Originaldatei ist nicht im ZIP. footage.sh ruft die Quelle ab und bereitet die Frames vor.
- Asphalt 02, Rob Tuytel https://polyhaven.com/a/asphalt_02 . Verwendet wurden Albedo und Normal Map. Die heruntergeladene Roughness-Map wurde nicht eingesetzt.
- Studio Small 09 von Sergej Majboroda https://polyhaven.com/a/studio_small_09 . Umgebungslicht für die Reflexionen auf dem Auto. Poly-Haven-Assets unter CC0 https://polyhaven.com/license .

## Dateien und Ablauf

- Die Szenen sind stilisierte 3D-Aufnahmen mit echten Kamerabewegungen im Modellraum. Das Realfahrzeug im Intro hat eine andere Frontpartie. Die rote und die blaue Lichtbühne sowie der Tunnel werden in OpenGL berechnet.
- beats.py misst Energiepeaks. timing.py setzt die Akzente auf das Bildraster. Die Bildnummern beginnen bei null.
- mesh.py gruppiert die Teilnetze. Embree verfolgt 80 Strahlen pro Vertex, um lokale Lichtabschattung zu bestimmen. Das Resultat ao.npy ist enthalten.
- studio.py, vehicle.vert, vehicle.frag und space.frag liefern getrennte Renderpässe für Spiegelung, nassen Asphalt, Auto, Nebel, Lichtring und Tunnel. trails.py zeichnet bewegte 3D-Lichtstreifen mit Tiefentest und Spiegelungen.
- cameras.py gibt die Kamerabahnen, Blickpunkte, Lichtfarben, Objektivparameter und Zeitwerte für die Montage vor. Pro Bild werden auch die projizierten Positionen der Scheinwerfer und Rückleuchten gespeichert.
- intro.py und main.py verbinden den Realfilm mit den 3D-Passagen. glass.py projiziert das vorherige Motiv auf dreidimensional rotierende Bruchstücke. transitions.frag steuert die bewegten Blenden zwischen zwei Einstellungen. optics.py und optical.frag berechnen Nachleuchten, Schockwellen, Unschärfe, Rasterdruck, Lichtlecks und Farbsäume.
- finish.py enthält den vollständigen FFmpeg-Aufruf mit Tonfilter und Metadaten. verify.py prüft Bildanzahl, aufeinanderfolgende Bilder und Tonversatz.

## Reproduktion unter Linux

Getestet mit Python 3.12 und OpenGL über EGL. Benötigt werden FFmpeg, ffprobe und für den Abruf des Realclips curl. Im entpackten Projekt einen Ordner upload mit dem oben genannten Screenrecording anlegen. Die Originalaufnahme des Fahrzeugs kann als real.mp4 im Projektordner liegen. Andernfalls lädt footage.sh sie herunter. Die übrigen für den Render nötigen Assets sind enthalten.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash footage.sh
# Optionale erneute Beschaffung der Umgebung
# bash fetch.sh
python beats.py
# Optionaler Neuaufbau der beiliegenden ao.npy
# python mesh.py
OPENBLAS_NUM_THREADS=1 python cameras.py
python check.py a
python check.py b
OPENBLAS_NUM_THREADS=1 python finish.py
python verify.py
```

## Exportprüfung

Die MP4 wurde komplett decodiert. 1.042 Bilder, 60 fps und keine identischen Nachbarbilder in der Prüfgröße. Der Audiostream der Bildschirmaufnahme beginnt bei 0,008345 s. Der Abgleich der decodierten Tonspuren ergibt 0,525 s Versatz. Zusammen entspricht das dem Schnitt bei rund 0,533 s auf der Zeitachse der Aufnahme. Das Prüfprotokoll liegt in QC.txt.
