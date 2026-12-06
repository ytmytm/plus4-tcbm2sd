# Dragon Wars — one D82, Plus/4 + TCBM2SD

Development branch: `dragon-wars-d82`. This directory was copied from the current
`dragon_wars` working tree; the original directory is unchanged.

The active version is in `src/`. Mount `src/dragon_wars-d82.d82` on TCBM2SD device
8, then `LOAD"DRAGON WARS",8,1` and `RUN`. It starts the original intro directly.
All five original disk sides are mapped onto this single mounted image. Reads
and writes use the existing GEOS-style TCBM2SD `U0` block protocol; no image
switching is needed. The current save is stored inside the D82.

D82 is 1,066,496 bytes (4166 sectors); D80 is 533,248 bytes. The five original
D64s occupy 3415 sectors. The built D82 additionally contains the intro program
and all 147 numbered paragraphs. It has 181 free DOS blocks.

```sh
make -C src
make -C src test
python3 tests/test_vice.py
```

See `src/README.md` for the layout and emulator setup. `disasm/` and `repack/`
are historical copies, not the D82 build path.

No new startup menu, VDC code, or expansion-specific code is included. This
version uses the stock 64 KB Plus/4 memory configuration. Paragraphs open at the original map events. The horizontal cursor keys or J/L turn pages. K returns to the game.
The current-game-only character editor is future work.
The inherited intro's U/UTILS route is still unsupported; it is not a character
editor port.

## Emulator checks

The 64 KiB Plus/4 campaign replay follows nine redone routes with the prepared
starting party. It reaches the pit in Magan, the four illustrated epilogue
pages and the separate “The End” screen. A native save made at the pit also
continues in a fresh emulator with the body in the party's inventory.
The route opens paragraphs 3, 4, 9, 14, 29, 55, 64, 70, 94, 98, 100, 113 and
121 during play. A separate catalog test compares all 249 pages of the 147
paragraphs with the transcription. See `src/README.md` for replay commands
and the Pi1551 fast-write fix.
