# Grand Prix Circuit · TCBM2SD

Mount the D80 in TCBM2SD on device 8 on a PAL Plus/4. [Download Grand Prix Circuit (D80)](../grand_prix_circuit.d80?raw=true)

```basic
LOAD"GRAND PRIX",8
RUN
```

The boot opens the original car selection screen. It skips the disk release's introductory loaders. The game reads the original sequential files by name through TCBMFAST.

The driver name starts empty and Practice defaults to five laps. The boot
initializes the settings at `$FF40–$FF7F` and redirects the KERNAL IRQ vector
at `$0314` to a temporary handler. This prevents a freeze at `LOADING` if
an interrupt fires after the car menu reuses `$0340` and before the race
loader installs its own handler there.

## Verification

YaPe with a 1551 was used to trace the original boot. In VICE with the
TCBM2SD backend, the regression test starts from a cold boot, selects
McLaren and Practice, enters a driver name, replaces the lap count with
`5` and presses Shift. The test checks that the game loads `K,S` and
reaches the cockpit on [Canada](tests/canada.png) and [Brazil](tests/brazil.png).

## Building

Use Python 3, ACME, Exomizer and VICE's `c1541`.

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

The build verifies the SHA-256 of Ceekay's 1551 image. `startup.bin.exo` contains the game's initialized RAM at the first car selection keyboard poll. It stores `$0000–$00ff`, `$0300–$fcff` and `$ff40–$ffff` in order. The build unpacks it with Exomizer and installs the loader at `$064a` and in the copy the game uses to reinstall its disk routines.
