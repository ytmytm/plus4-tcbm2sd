# Laser Squad II · TCBM2SD

Mount the D80 in TCBM2SD on device 8 on a PAL Plus/4. [Download Laser Squad II (D80)](../laser_squad_ii.d80?raw=true)

```basic
LOAD"LASER SQUAD II",8
RUN
```

The boot opens the original scenario menu after initializing the unpacked game from the 1992 disk. All five scenarios are on the D80. The disk startup screens are skipped.

## Keyboard deployment

Choose **2 (Keyboard)**. Use **Q/A** for up/down, **O/P** for left/right and **Space** for fire.

In *The Assassins*, the blue **D** squares near the starting cursor belong to the opposing side. As Player 1, hold **O** to move about 16 squares left to the red **D** squares. Press **Space** on a free red **D** to place the soldier. The next name appears automatically. Repeat for the rest of the squad. Press **Space** at each "PRESS FIRE TO CONTINUE" prompt to start turn 1.

## Disk access

Mission and save-slot reads use TCBMFAST on TCBM2SD and Pi1551.
Save Game loads a small writer from file S. It writes the position and
directory via U0, keeping the disk mounted. Slots 1–7 use PRG names I–O.
Choosing an occupied slot replaces that save. Keep the disk layout intact.
Disk validation can free the blocks reserved for unused slots.

In patched VICE with both drive backends, slot 1 loaded after a cold start.
Saving to slot 7 from the options menu and reloading it returned to turn 1.

## Source and credits

Original and trained versions: [Laser Squad II](https://plus4world.powweb.com/software/Laser_Squad_II).

TCBM2SD patch by Maciej 'YTM/Elysium' Witkowiak.

The earlier patch notes reported a 6502 compatibility problem. The D80 release
targets a PAL Plus/4 with its 7501/8501 CPU. The old loader addresses and build
instructions refer to the earlier implementation.

## Building

Use Python 3, ACME, Exomizer and VICE's `c1541`. The builder verifies the SHA-256 of the original D64. `startup.bin.exo` holds the initialized original engine before a scenario is selected. It stores `$0000–$00ff`, `$0300–$fcff` and `$ff40–$ffff` in order.

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.
