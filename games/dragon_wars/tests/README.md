# D64 ending regression

Run these commands from `games/dragon_wars/`.

I played all nine chapters on the D82. On D64 I checked the `namtar-ending`
chapter and all five ending screens with TCBM2SD. With the original loader
in YaPe I started from a save at the pit.

The runner supports the recorded route and bitmap checks from the D82 tests.
By default it loads the standard `src/dragon_wars-tcbmfast.d64` through KERNAL, continues a prepared
party in Purgatory, and plays all nine chapters on five separate D64s. When the
game asks for another side, the adapter selects that image and the runner
acknowledges the native prompt. Paragraph-reader navigation is omitted because
the original D64 game displays references to the printed paragraphs.

Build the test emulator from Pi1551/Pi1541 and an existing GTK VICE build.

```sh
python3 tests/build_emulator.py --pi1551 /path/to/Pi1551/Pi1541 --vice-build /path/to/vice/build-gtk
```

The source repositories and their executables remain unchanged. The test-only
adapter patch adds an image-selection file and activates the existing CBM
filesystem for D64s. It uses the Pi1551 U0 code. Hardware timing is outside the scope of this test. The monitor helper sends register
queries separately when interrupting emulation.

Use the same routes and starting party as for the D82.

```sh
python3 tests/test_d64_campaign.py --routes /path/to/loader/playthrough --start-save /path/to/start-save.bin
```

The save takes 65 sectors (16640 bytes) from block `$CD` on side 0.
My starting save has SHA-256
`eb42b6a2dc1aafd6475b8addeb4810d99f8cc06eac9c1e0aa07e69453f5157ed`.
The script copies it to a spare boot image before starting VICE. It sends
keystrokes to the game and swaps disks in the emulator. Reports, per-key logs and captures are in `tests/build/campaign/`.
The final checks compare four TED epilogue scenes and "The End" against the
bitmap hashes already verified by the D82 campaign.

For just the ending use a save from the start of `namtar-ending` in Magan
Underworld at Y=15, X=8, facing south.

```sh
python3 tests/test_d64_campaign.py --routes /path/to/loader/playthrough --start-save /path/to/ending-save.bin --chapters namtar-ending
```

My save has SHA-256
`1d7b5d15856156e4f18e830da4b10cfc2d357ea17595e03b6db539e7e7bb0794`.
It was exported with the native Save command from a prior D82 campaign
checkpoint. The D64 regression boots fresh and uses Continue, importing only
the native save data. Its reports are in `tests/build/campaign-namtar-ending/`.
Working files are kept in `/tmp` during replay and copied to the report directory
when the emulator closes.

The runner also checks that the victory program selects the full 25-row TED
bitmap display. Captures wait for a complete rendered frame before stopping
again at the keyboard input routine.

## Original 1551 loader

For stock VICE with 1551 CPU emulation and DOS ROM use

```sh
python3 tests/test_d64_campaign.py --native-1551 --vice /path/to/xplus4 --routes /path/to/loader/playthrough --start-save /path/to/ending-save.bin --chapters namtar-ending
```

This selects `src/dragon_wars_1-fixed-ending.d64`, disables virtual-drive traps,
and changes disks through the emulator's image attachment command. It does
not replace the game's original 1551 loader. Reports are written to
`tests/build/1551-campaign-namtar-ending/`.

I got to The End in **YaPe 1.3.0** with full 1551 CPU emulation. VICE 3.8 detects 1551 and uploads the drive
program but stalls in the original host send-byte routine at `$560B/$560E`.
The drive waits at `$04E9/$04FD/$0500`. The tested VICE 3.10 build also fails
before reaching the intro.

## YAPE on Windows

The Windows YAPE build can be started directly from WSL. Use a separate
working directory with a copy of the executable and `yape.ini`, standard
Plus/4 BASIC/KERNAL and 1551 DOS ROMs, and disposable copies of all five D64s.
Set `Ram mask=ffff`, `256KB RAM=0`, `Drive8Enabled=3` (1551 CPU), all other
drives off, and empty C1-C3 cartridge slots. Disable the first-PRG fast-load
shortcut (`FastLoadFirsPrgFromD64=0`). Preserve the original emulator settings.

Attach disk 1 with `/DISK8:...` and use `/LOAD:boot.txt` to type
`LOAD"DRAGON WARS",8,1` followed by Return. A breakpoint at `$1827` confirms
the original 1551 branch. After that, `$8026` identifies the loaded intro.
Leave the intro with a normal Space keypress. The campaign input checkpoint
is `$4D41`, just before the game reads its pending key at `$DA`. Disk changes
use YAPE's Attach disk image dialog without changing the loader code.

The native 1551 routine begins with `8D E0 FE` (`STA $FEE0`), first at `$5600`
and then at `$FF20` after the game's own relocation. A prepared native save and the final portion of the `namtar-ending` route
exercise the original-loader ending.
Local Windows UI automation and its logs are kept in the ignored
`tests/build/yape-1551-ending/` directory.

In YaPe I started with a save at
Y=19, X=20, Magan Underworld, facing south, with the Dead Body in Muskels'
inventory. Its SHA-256 is
`da46fbce052694b68c2efc5d2b2ccf453c94b5165d765a26f67946640567dcc4`.
I used Save in the D82 game and copied just the 65 save sectors to a copy
of `dragon_wars_1-fixed-ending.d64`.

I booted with the original 1551 loader, pressed Space at the intro and
selected Continue. I followed rows 165–171 (Use, Muskels, Item, Dead Body
and the epilogue prompts), switching between disks 4 and 1 in YaPe. All four epilogue bitmap hashes and The End
match the expected hashes in `test_campaign.py`.
