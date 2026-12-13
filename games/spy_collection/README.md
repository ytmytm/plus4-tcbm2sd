Spy Collection patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

Bag's 1541/1551 version from https://plus4world.powweb.com/software/Spy_Collection

# Notes

[Download Spy Collection (D80)](../spy_collection.d80?raw=true)

PAL Plus/4, device 8.

```basic
LOAD"SPY COLLECTION",8
RUN
```

Use the cursor keys and Space or joystick 2 to select Spy vs Spy,
Arctic Antics or The Island Caper. I skipped the Bag loading animations.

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

I tried F2, X, A, X in VICE with Parobek 2.0. This gave me
[two players and difficulty level 2](tests/settings.png). Space starts the game.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64 and builds `../spy_collection.d80`.

I kept tracks 1–35 as on the D64. The selector starts at 40/0.
On Pi1551 use TCBM2SD DOS mode.

`selector.bin.exo` contains `$0400–$05ff`, `$0800–$f3ff`, `$f900–$fcff`
and `$ff40–$ffff`. I saved these at `$4bbe` after unpacking, just before
the selector reads sector 18/8. I redirected the sector read at `$fb81`
to my U0 routine at `$0600` and kept the buffer at `$f900`.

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

The test selects each game from the keyboard and checks the loaded data
and the disk image. It waits for the settings screens in Spy vs Spy and
The Island Caper. In Arctic Antics it checks the index, selects Start
with joystick 1 and waits for the first round.
