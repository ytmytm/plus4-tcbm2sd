# The Lands of Zador · TCBM2SD

Mount the D80 on TCBM2SD or Pi1551 as device 8 on a PAL Plus/4. [Download The Lands of Zador (D80)](../lands_of_zador.d80?raw=true)

```basic
LOAD"ZADOR",8
RUN
```

The game selects TCBMFAST automatically. Press Return or joystick fire to advance from the title, select a new game and choose the difficulty. Once the password appears on the welcome screen and all eight dots turn green, press and release Fire on joystick 1 to enter the level. The original password system remains available.

With Parobek Fastload enabled, mount the D80, enter `/*` and then `RUN`. The updated boot code keeps the temporary loader at `$0800–$09FF` so KERNAL interrupts cannot overwrite it at `$07F6` and `$07FC–$07FD`. This fixes an intermittent black screen after the intro.

Patched VICE with the Pi1551 backend loaded the first world with the stock KERNAL, the Parobek cartridge and the Parobek KERNAL. The fast reads included `SP`, `SS`, `LS`, `CORE`, `SF`, `S1` and `W1`.

## Building

Use Python 3, ACME, Exomizer and VICE's `c1541`. The builder verifies the SHA-256 of the official D64 and checks the original Exomizer SFX before adding the loader. [Original disk and source](https://github.com/kosmonautdnb/TheLandsOfZador)

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.
