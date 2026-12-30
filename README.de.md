# FROSTFIST – Klaus gegen Krampus

[English version](README.md)

![Titelbild](bilder/titel.png)
![Schneeball](bilder/schneeball.png)
![Abendrot](bilder/abendrot.png)

Ein Kampfspiel im Geist von „Street Fighter II“ für den **Amiga 500** (OCS, 512 KB Chip + 512 KB Erweiterung, PAL),
komplett in 68000-Assembler. Figuren, Bühne, Musik und Geräusche sind eigene Schöpfungen, nichts stammt von Capcom.
Entstanden mit Claude (Anthropic) als Programmierer und Grafiker, nach Ideen und Spieltests von ruehof.
Die Texte im Spiel sind englisch. Version 1.0 hieß FROSTFAUST und war deutsch.

**Starten:** [WinUAE](https://www.winuae.net) installieren und `start.bat` doppelklicken. Oder `FROSTFIST.adf` in einen anderen
Emulator bzw. auf eine echte Diskette übertragen; sie bootet von selbst.

## Steuerung

Joystick in Port 2 oder Tastatur: **WASD**, **F** = Feuer, **G** = zweiter Knopf.
Spieler 2: Joystick in Port 1 oder **Cursortasten**, **K** / **L**.

| Eingabe (Blick nach rechts) | Aktion |
|---|---|
| Feuer | Schlag |
| vor + Feuer | Tritt |
| runter + Feuer | Fußfeger |
| hoch + Feuer | Kinnhaken |
| Feuer im Sprung | Sprungtritt |
| runter, dann vor + Feuer | Schneeball / Feuerball |
| zurück + Feuer | Wirbelkick |
| zurück halten | Deckung |

**ESC** = zurück zum Titel. **R** = Rasterzeit-Anzeige: der Rahmen wird rot, sobald das nächste Bild fertig ist.
Zwei Gewinnrunden, 60 Sekunden je Runde. Der Computergegner reagiert von Runde zu Runde schneller.
Nach 30 Sekunden im Titelbild startet ein Vorführkampf.

## Was die Hardware tut

| Baustein | Einsatz |
|---|---|
| Playfields | Dual Playfield 3+3 Bitplanes: hinten die Bühne, vorn die Kämpfer |
| Copper: Farben | 7 Bühnenfarben je Rasterzeile neu, rund 280 Farben im Bild; drei Tageszeiten |
| Copper: Scrolling | Himmel 1/8, Berge 1/4, Dorf 1/2, Eisfläche je Zeile eigene Geschwindigkeit (0,5 bis 1,3) |
| Copper: Spiegelung | Kämpfer im Eis über negatives Modulo, mit Wellen je Zeile |
| Copper: Sprites | Alle 8 Kanäle mehrfach je Bild: Porträts (15 Farben) → Rentierschlitten → Kleidung der Kämpfer |
| Copper: Blitter | Startet die Lösch-Blits selbst, während die CPU schon die Spiellogik rechnet |
| Blitter | Kämpfer bis etwa 100 Pixel hoch; hinterer als reine Kopie, vorderer als Cookie-Cut |
| Sprites + BOBs | Die Kämpfer haben „Löcher“, durch die je 4 Sprites mit eigenen Farben scheinen |
| Paula | 4 Kanäle, eigener Player ohne Warteschleifen; Effekte teilen sich Kanal 4 |
| Diskette | Eigener Bootblock und MFM-Trackloader, kein Betriebssystem |

## Auflösung und Bildtakt

Sichtbar sind **310 × 216 Pixel**. 216 Zeilen lassen 96 der 312 PAL-Zeilen ohne Bitplane-DMA, dort zeichnet der Blitter.
Die 10 fehlenden Pixel zur vollen Breite sind der Preis für Feinscrolling *und* alle 8 Sprites gleichzeitig.

Gemessen im taktgenauen Emulator, Computer gegen Computer: **0 verpasste Bilder in 1558 Kampfbildern**,
im Mittel 167 und höchstens 308 von 312 Zeilen. Beim Rundenaufbau und beim Einblenden der Schlussschrift fällt gelegentlich ein Bild aus.

## Speicher

- **Chip-RAM:** Bühne, zwei Bildpuffer, zwei Copperlisten, Sprites, Samples, je 3 Cache-Plätze für Kampfbilder
- **Erweiterung:** Programm und alle Posen (38 je Figur); Spiegelbilder rechnet die CPU beim Laden

Das Programm reloziert sich selbst und läuft in echtem Fast-RAM oder in der A501-Erweiterung bei `$C00000`.
Letztere ist streng genommen „Slow-RAM“, weil sie sich den Bus mit den Custom-Chips teilt. Gemessen wurde mit diesem langsameren Fall.

## Musik

Eigenes Arrangement nach dem Motiv von „Schtschedryk“ (Mykola Leontowytsch, 1916, gemeinfrei).

## Selbst bauen

Nötig sind Windows, Python 3 und [vasm](http://sun.hasenbraten.de/vasm/) (`vasmm68k_mot.exe` nach `tools/vasm/`).

```
pip install -r requirements.txt
python build.py
```

- `src/`: Assembler. `boot.s` Bootblock, `loader.i` Trackloader, `main.s` Hauptschleife und Musik, `game.i` Spielregeln und KI, `draw.i` Blitter, Sprites und Copper
- `gfx/`: Python-Skripte, die Grafik und Klang berechnen (nur auf dem PC, nicht auf dem Amiga)
- `build.py prof`: baut Messpunkte für die Rasterzeit ein
- `tools/`: Emulator-Einstellungen und die Testskripte `t1` bis `t13`. Sie erwarten WinUAE in `tools/winuae` oder über die Variable `WINUAE`. Meldet vasm zu weite Kurzsprünge, korrigiert `tools/fixbr.py` sie beim Bauen

## Nicht geprüft

Echter Amiga 500, Original-Kickstart (getestet wurde mit dem freien AROS-ROM) und echter Joystick.
Der Ton wurde anhand der Paula-Register mit der Partitur verglichen, aber nicht angehört.

## Fremde Bestandteile

Die Schriftzüge sind mit den in Pillow eingebauten Schriften gerechnet (Aileron und eine Bitmap-Schrift).
Das Projekt steht in keiner Verbindung zu den Rechteinhabern von „Street Fighter“.

## Lizenz

[MIT](LICENSE)
