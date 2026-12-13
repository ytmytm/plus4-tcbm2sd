# Spy Collection · TCBM2SD

[Download Spy Collection (D80)](../spy_collection.d80?raw=true). Mount the image on device 8 on a PAL Plus/4 and run

```basic
LOAD"SPY COLLECTION",8
RUN
```

Use the cursor keys and Space or joystick 2 to select Spy vs Spy, Arctic Antics or The Island Caper. The boot opens the original selector directly and skips the Bag loading animations. It reads linked sectors through TCBM2SD's U0 block command over standard TCBM.

## Spy vs Spy controls

The cursor keys work in the collection selector. The first game's settings
screen starts in joystick mode. When the underline blinks under **1**,
press and release **F2**. There is no on-screen confirmation. Press **X**
to select two players, then **A** to move down to the difficulty setting.

| Action | Keys |
| --- | --- |
| Move up / down | Q / A |
| Change a setting left / right | Z / X |
| Start the game | Space |
| Switch back to joysticks | F1 |

These are the original controls. In VICE with Parobek 2.0, pressing
**F2**, **X**, **A**, **X** in sequence selected [two players and
difficulty level 2](tests/settings.png). Space started the game.

## Building

Use Python 3, ACME, Exomizer and VICE's `c1541`.

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

The build verifies the original Bag 1541/1551 D64 by SHA-256. It preserves all original sector addresses and bytes on tracks 1–35. The selector stream starts at track 40, sector 0. Pi1551 mounts the D80 in TCBM2SD DOS mode.

`selector.bin.exo` contains the original selector's RAM ranges `$0400–$05ff`, `$0800–$f3ff`, `$f900–$fcff` and `$ff40–$ffff` in that order. The capture was taken at `$4bbe` after the original unpacker finished and before the selector read its game index at sector 18/8. The build unpacks the capture with Exomizer on the host. The boot redirects the sector reader at `$fb81` to the TCBM code at `$0600`, keeping the game reader's original buffer at `$f900`.

Arctic Antics reads additional overlays after unpacking. The build uses
`arctic-native.prg.exo`, a capture of `$1000–$e4ff` at the unpacker's
final jump from `$0176` to `$c022`. It installs the same U0 reader as
the selector in the game's relocated disk code at `$fc30`. The patched
Exomizer stream starts at track 50, sector 0. The game still loads the
original index at 18/8 and checks the overlays itself.

## Verification

Run the integration test with the Pi1551 TCBM2SD build of VICE.

```sh
python3 -B tests/test_vice.py --vice /path/to/xplus4 --pi1551 /path/to/Pi1541
```

The test boots through KERNAL and drives the original selector with keyboard input. It verifies the original payloads of Spy vs Spy and The Island Caper and waits for their settings screens. For Arctic Antics it checks the unpacked program and disk index, selects Start with joystick 1 and waits for the gameplay loop. All three checks also verify that the image is unchanged.
