# The Lands of Zador · TCBM2SD

Mount the D80 in TCBM2SD on device 8 on a PAL Plus/4. [Download The Lands of Zador (D80)](../lands_of_zador.d80?raw=true)

```basic
LOAD"ZADOR",8
RUN
```

The game selects TCBMFAST automatically. Press Return or joystick fire to advance from the title, select a new game and choose the difficulty. The original password system remains available.

VICE with the TCBM2SD backend verified the intro, new game and first world. The fast reads included `SP`, `SS`, `LS`, `CORE`, `SF`, `S1` and `W1`.

## Building

Use Python 3, ACME, Exomizer and VICE's `c1541`. The builder verifies the SHA-256 of the official D64 and checks the original Exomizer SFX before adding the loader. [Original disk and source](https://github.com/kosmonautdnb/TheLandsOfZador)

```sh
python3 -B build.py /path/to/Disc/Disc1/d64/zador.d64
```
