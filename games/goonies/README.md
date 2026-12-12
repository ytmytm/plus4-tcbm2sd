# The Goonies · TCBM2SD

Mount the D80 in TCBM2SD on device 8 on a PAL Plus/4. [Download The Goonies (D80)](../goonies.d80?raw=true)

```basic
LOAD"GOONIES",8
RUN
```

Press Space at the crack intro, then use fire on joystick port 2 to start the game.

The original 1551 release stores its title, game and rooms in chains listed in a private sector table. The D80 gives each chain the two-character key the game already uses and reads it through TCBMFAST. The patch keeps the original title and unpackers.

YaPe with a 1551 confirmed how the original passes the first key and load address. VICE with the TCBM2SD backend verified the intro, the title and the first playable room. The trace recorded fast reads of `AA`, `GO`, `LD`, `TI` and `LH`.

## Building

Use Python 3, ACME and VICE's `c1541`. The builder verifies the SHA-256 of Csory's original 1551 image.

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.
