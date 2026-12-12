# Grand Prix Circuit · TCBM2SD

Mount the D80 in TCBM2SD on device 8 on a PAL Plus/4. [Download Grand Prix Circuit (D80)](../grand_prix_circuit.d80?raw=true)

```basic
LOAD"GRAND PRIX",8
RUN
```

The boot opens the original car selection screen. It skips the disk release's introductory loaders. The game reads the original sequential files by name through TCBMFAST.

YaPe with a 1551 was used to trace the original boot. VICE with the TCBM2SD backend verified loading from the D80 and reaching the Canada circuit in Practice mode. The game loaded the circuit program as `K,S`.

## Building

Use Python 3, ACME, Exomizer and VICE's `c1541`.

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

The build verifies the SHA-256 of Ceekay's 1551 image. `startup.bin.exo` contains the game's initialized RAM at the first car selection keyboard poll. It stores `$0000–$00ff`, `$0300–$fcff` and `$ff40–$ffff` in order. The build unpacks it with Exomizer and installs the loader at `$064a` and in the copy the game uses to reinstall its disk routines.
