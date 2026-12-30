# FROSTFAUST ("Frost Fist") – Klaus vs. Krampus

[Deutsche Fassung](README.de.md)

A one-on-one fighting game in the spirit of "Street Fighter II" for the **Amiga 500** (OCS, 512 KB chip + 512 KB expansion, PAL),
written entirely in 68000 assembly and running at 50 frames per second.

![Title screen](bilder/titel.png)
![Snowball](bilder/schneeball.png)
![Sunset](bilder/abendrot.png)

Santa KLAUS and the horned KRAMPUS settle things on a frozen lake, under the northern lights, at sunset and in icy blue light.
Characters, stage, graphics and sounds are original creations. In-game text is German.
Made with Claude (Anthropic) as programmer and artist, from ideas and play-testing by ruehof.

## Testers with a real A500 wanted!

So far the game has only been tested in the cycle-exact WinUAE emulator with the free AROS ROM, never on real hardware or with an
original Kickstart. If you own an A500 with 1 MB, please try `FROSTFAUST.adf` and open an issue. Useful details:

- Kickstart version, type of memory expansion, floppy drive or Gotek
- Does it boot and load all the way to the title screen?
- Is the scrolling smooth, or do you see flicker, stray lines or gaps in the fighters?
- Do music and effects sound right?

## Running it

- **Real Amiga:** write the ADF to a disk or put it on a Gotek. It boots by itself.
- **Windows:** install [WinUAE](https://www.winuae.net) and double-click `start.bat`.
- **Other emulators:** A500, OCS, 68000, 512 KB chip + 512 KB slow RAM, PAL, ADF in DF0.

## Controls

Joystick in port 2, or keyboard: **WASD**, **F** = fire, **G** = second button.
Player 2: joystick in port 1, or **cursor keys**, **K** / **L**.

| Input (facing right) | Move |
|---|---|
| fire | punch |
| forward + fire | kick |
| down + fire | sweep |
| up + fire | uppercut |
| fire while jumping | jump kick |
| down, then forward + fire | snowball / fireball |
| back + fire | whirlwind kick |
| hold back | block |

**ESC** returns to the title. **R** shows the raster time (the border turns red once the next frame is done).
Best of three rounds, 60 seconds each. The computer opponent reacts faster from round to round.
A demo fight starts after 30 seconds on the title screen.
Menu: KLAUS SPIELEN = play Klaus, KRAMPUS SPIELEN = play Krampus, ZWEI SPIELER = two players, ZUSCHAUEN = watch.

![K.O.](bilder/ko.png)
![Icy blue light](bilder/morgen.png)

## What the hardware does

| Part | Use |
|---|---|
| Playfields | Dual playfield, 3+3 bitplanes: stage behind, fighters in front |
| Copper: colours | 7 stage colours rewritten on every raster line, about 280 colours on screen; three times of day |
| Copper: scrolling | Sky at 1/8, mountains 1/4, village 1/2; every line of the ice has its own speed (0.5 to 1.3) |
| Copper: reflections | Fighters mirrored in the ice through a negative modulo, with ripples on every line |
| Copper: sprites | All 8 channels reused several times per frame: portraits (15 colours) → reindeer sleigh → the fighters' clothes |
| Copper: blitter | Starts the clearing blits by itself while the CPU is already running the game logic |
| Blitter | Fighters up to about 100 pixels tall; the rear one as a plain copy, the front one cookie-cut |
| Sprites + bobs | The fighters have "holes" through which 4 sprites each show with colours of their own |
| Paula | 4 channels, own player without busy waiting. Effects share channel 4 |
| Disk | Own boot block and MFM track loader, no operating system |

## Resolution and frame rate

**310 × 216 pixels** are visible. That leaves 96 of the 312 PAL lines free of bitplane DMA, which is when the blitter draws.
The missing 10 pixels are the price of fine scrolling *and* all 8 sprites at the same time.

Measured in the cycle-exact emulator, CPU vs CPU: **0 dropped frames in 1558 frames of fighting**, 167 of 312 raster lines used on
average, 308 at most. A frame is occasionally dropped while a round is being set up or when the final caption fades in.

## Memory

- **Chip RAM:** stage, two frame buffers, two copper lists, sprites, samples, 3 cache slots per fighter
- **Expansion:** program and all poses (38 per fighter); the CPU computes the mirrored ones while loading

The program relocates itself and runs in real fast RAM or in the A501 expansion at `$C00000`. The latter is strictly speaking
"slow RAM", because it shares the bus with the custom chips. All measurements were made with this slower case.

## Building

You need Windows, Python 3 and [vasm](http://sun.hasenbraten.de/vasm/) (put `vasmm68k_mot.exe` into `tools/vasm/`).

```
pip install -r requirements.txt
python build.py
```

- `src/`: assembly sources. `main.s` main loop and music, `game.i` rules and AI, `draw.i` blitter, sprites and copper, `boot.s` and `loader.i` boot block and track loader
- `gfx/`: Python scripts that compute all graphics and sounds on the PC
- `tools/`: emulator settings and test scripts. They remote-control WinUAE, expected in `tools/winuae` or named by the `WINUAE` variable
- `build.py prof` adds measuring points for the raster time; rebuild without `prof` afterwards

Source comments are in German.

## Third-party parts

- Music: own arrangement of the motif from "Shchedryk" (Mykola Leontovych, 1916, public domain), known in English as "Carol of the Bells"
- Captions were rendered with the fonts built into Pillow (Aileron and a small bitmap font)

This project is not affiliated with the owners of "Street Fighter".

## License

[MIT](LICENSE)
