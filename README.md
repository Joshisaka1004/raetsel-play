# Rätsel-Play · Interaktive Rätsel

Interaktive Web-Version ausgewählter **Nummernschiffe**-Rätsel (klassisch & Sonderformen) von `#Jochen V.` – direkt spielbar auf iPhone, iPad, Android und Desktop.

**Live spielen:** https://joshisaka1004.github.io/raetsel-play/

## Neues Rätsel hinzufügen
1. Im **Rätselwerkstatt Studio** beim Export **„App-JSON (mit Lösung & Tipps)“** aktivieren.
2. Die exportierte `*_app.json` hier in `puzzles/` ablegen.
3. In `puzzles/index.json` eintragen (und bei Bedarf als `"default"` setzen).
4. Per Direktlink teilen: `https://joshisaka1004.github.io/raetsel-play/?p=<id>`

## Entangled Japanese Sums
Eigene Spielseite im Ordner `entangled/`: `https://joshisaka1004.github.io/raetsel-play/entangled/?p=<id>`

Neues Rätsel hinzufügen (im Repo `Opus_56`, Ordner `entangled_japanese_sums`):
```bash
python3 export_web.py <rätsel>.json --index 1 --id entangled_001 --title "Entangled Japanese Sums #001" --out <pfad>/raetsel-play/entangled/puzzles
```
Das Skript prüft die Eindeutigkeit, schreibt die Datei samt Tipps und trägt sie in `entangled/puzzles/index.json` ein.

## Doppelstern (Star Battle)
Eigene Spielseite im Ordner `doppelstern/`: `https://joshisaka1004.github.io/raetsel-play/doppelstern/?p=<id>`

Neues Rätsel hinzufügen (mit der `*_loesung.json` aus der Rätselwerkstatt):
```bash
python3 tools/doppelstern_export.py <rätsel>_loesung.json --id doppelstern_002 --title "Doppelstern #002" --level medium
```
Das Skript prüft die Eindeutigkeit, schreibt die Datei samt Tipps und trägt sie in `doppelstern/puzzles/index.json` ein.
Die Tipps reichen bis Stufe „Mittel“; schwerere Rätsel lehnt es ab. Vorschaubild und Titel für X stehen fest im Kopf von
`doppelstern/index.html`.
