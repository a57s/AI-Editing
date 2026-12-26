# Herkunft, Nutzungsbedingungen und Prüfungen

[Zurück zum Einstieg](../README.md) · [Vollständiges Protokoll des G63-Projekts](../eclipse/README.md)

## 3D-Modell und Vorschauen

**2025 Mercedes-Benz G-Class AMG G 63** von [Ddiaz Design](https://sketchfab.com/ddiaz-design) · [Modellseite laut glTF-Metadaten](https://sketchfab.com/3d-models/2025-mercedes-benz-g-class-amg-g-63-f583b5bfc17346c08573dc4f1edebefe) · [Bezugsdatei](https://raw.githubusercontent.com/purohitshaswat-collab/Mercedes-g63/HEAD/2025_mercedes-benz_g-class_amg_g_63.glb)

Das Originalmodell liegt unverändert in `eclipse/car.glb`. Die sechs MP4-Vorschauen und ihre Vorschaubilder verwenden dieses Modell. Die visuelle Bearbeitung umfasst Materialanpassungen, Kamerabewegungen, Licht, Animation und Compositing. Für das Modell und diese Bearbeitungen gilt [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Nenne den Urheber, verlinke Quelle und Lizenz, kennzeichne Änderungen, nutze das Material nur nichtkommerziell und gib Bearbeitungen unter derselben Lizenz weiter. Übernimm die Angaben auch dann in die Beschreibung, wenn eine Plattform die MP4-Metadaten entfernt. Keine Verbindung zu Mercedes-Benz.

Für ein kommerzielles Projekt verwende ein dafür freigegebenes eigenes Modell und prüfe die übrigen Medienrechte. Die Wahl der Vorlage allein tauscht das Modell nicht aus.

**Beispiel für die Namensnennung**

> 3D-Modell „2025 Mercedes-Benz G-Class AMG G 63“ von Ddiaz Design, https://sketchfab.com/3d-models/2025-mercedes-benz-g-class-amg-g-63-f583b5bfc17346c08573dc4f1edebefe · Licht, Material, Kamera und Animation bearbeitet · CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/

## Licht, Boden, Film und Ton

- [Asphalt 02](https://polyhaven.com/a/asphalt_02) von Rob Tuytel liefert die Bodenfarbe und Normal Map. [Studio Small 09](https://polyhaven.com/a/studio_small_09) von Sergej Majboroda liefert die HDR-Umgebung. Beide von [Poly Haven unter CC0](https://polyhaven.com/license).
- Der Originalschnitt verweist auf [The front end of a black Mercedes G-Class](https://www.pexels.com/video/the-front-end-of-a-black-mercedes-g-class-15526409/) unter der [Pexels-Lizenz](https://www.pexels.com/license/). Der Realclip ist nicht beigepackt. Nur der gesonderte alte Ablauf in `eclipse/footage.sh` kann ihn abrufen. Für die neuen sechs Vorlagen wird er nicht benötigt.
- Der eigene Musikupload und die ursprünglichen Referenzvideos sind ausgenommen. Die sechs Vorschauen sind stumm. Die Beispiel-Beatmap wurde anhand numerischer Testimpulse erstellt. Die Rechte für deine Tonspur und eigene Clips klärst du separat.

## Was das Archiv enthält

Der Ordner `eclipse/` entspricht dem bisherigen Projektarchiv einschließlich der ursprünglichen [Prüfsummen](../eclipse/SHA256SUMS) und des damaligen [Prüfprotokolls](../eclipse/QC.txt). Die ursprüngliche fertige MP4 ist ein eigener Export. Das Archiv dokumentiert ihre Herstellung. Das Projekt setzt für eine identische Wiederholung die damals verwendete Tonquelle und den Realclip voraus.

Die neue Oberfläche `START.html` mit der lokalen Beat-Erkennung in `engine/browser-beats.js`, der Aufruf `kit.py`, der Ordner `engine/`, die JSON-Vorlagen, Beispiele und Tests bilden den allgemeinen Ablauf. Die 3D-Bühne verwendet auch `eclipse/space.frag`, `eclipse/glass.py` und die dortigen Umgebungsdateien. Behalte die Ordnerstruktur beim Entpacken bei.

## Abhängigkeiten und Tests

Der vollständige Ablauf nutzt [Python](https://www.python.org/), [FFmpeg und ffprobe](https://ffmpeg.org/), [NumPy](https://numpy.org/), [SciPy](https://scipy.org/), [OpenCV](https://opencv.org/), [Pillow](https://python-pillow.org/), [Trimesh](https://trimesh.org/), [ModernGL](https://moderngl.readthedocs.io/) und [glcontext](https://github.com/moderngl/glcontext). Sie werden separat installiert. Die Paketbereiche stehen in [requirements.txt](../requirements.txt). Für Beatmaps genügt [requirements-beats.txt](../requirements-beats.txt) zusammen mit FFmpeg.

Im Hauptordner ausführen, um den eigenen Rechner zu prüfen.

```bash
python kit.py doctor
python tests/test_core.py
python tests/test_render.py
python kit.py render --config demo.json
```

- Der Kerntest prüft elf vorgegebene Tempi zwischen 70 und 180 BPM, Stille, manuelle Marken, den JSON-Import und die lückenlose Bildfolge der Vorlagen.
- Der Rendertest erzeugt ein unabhängiges, einfaches Modell in einem temporären Ordner. Er prüft das Einlesen von GLB, OBJ, STL und PLY, rendert das GLB und verwendet den Export anschließend als Clip. Er testet auch Wiederholung und den Wechsel der Bildrate beim Beatmap-Import.
- Die Browseranalyse wurde in Chromium mit elf Impulsfolgen, Stille und einer Audiospur geprüft. Der JSON-Export wurde als Beatmap übernommen. Die Prüfumgebung lief unter Linux mit Python 3.12 und Mesa über EGL. Windows, macOS und beliebige Drittmodelle wurden nicht flächendeckend getestet. Das Ergebnis hängt von Codec-Unterstützung, Treibern und den Eingabedateien ab.

Die exakten FFmpeg-Argumente eines neuen Exports stehen in `ffmpeg.json`. Sie beschreiben den Aufruf aus Python mit Bilddaten über die Standardeingabe. Um ihn zu wiederholen, starte den zugehörigen `kit.py render`-Befehl mit derselben Jobdatei. Prüfe vor dem Weitergeben von Exportprotokollen, ob darin lokale Dateipfade stehen.
