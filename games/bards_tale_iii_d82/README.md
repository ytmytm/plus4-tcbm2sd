Bard's Tale III patched for TCBM2SD and Pi1551 (D82)

by Maciej 'YTM/Elysium' Witkowiak

# Source

[Csory's Plus/4 version](../bards_tale_iii/). I put Boot, Character,
Dungeon A and Dungeon B on one disk.

# Notes

Mount [bards_tale_iii.d82](../bards_tale_iii.d82?raw=true) on TCBM2SD device 8
and start it from BASIC.

```basic
LOAD"BARDS TALE III",8,1
RUN
```

At `DO YOU WANT TO USE CODEWHEEL (Y/N)?` press Y to play as usual or N
to have the game answer its own questions. This lasts until you restart.

The game switches sides automatically and saves to the D82. For the U/Utility
backup and transfer options you'll still need the separate D64s.

## Makefile

From `games/` run `make -C bards_tale_iii_d82/src`.

I kept the sector numbers and added 0, 39, 74 or 109 to the track number
for U0 reads and writes. The build reserves all 2732 sectors in the BAM
and checks them after writing the Exomizer packed boot file and DEL entries.

The D64s use the same source. The codewheel option is for D82 only.
I compared the D64 boot program byte for byte with the previous version.

## Tests

`make -C bards_tale_iii_d82/src test` runs the sector test and replay on
copies of the disk. Use the same `build/vice-browser/xplus4` as for Dragon
Wars D82. For another Pi1551 checkout pass `--pi1551 /path/to/pi1551` to
`tests/test_vice.py`.

I checked KERNAL LOAD, the intro, restoring the supplied party in Dungeon B
and saving to Character. The test tries both answers to the codewheel
question, checks that other keys are ignored and that the patch leaves
the loader's Y register alone. It reads all four sides. With N selected
I also used the EVIL spell to get to Malefia without the codewheel.

## Walkthrough and replay

The Plus/4 guide covers the controls, quest order and puzzles through Malefia.
Use Hutchison's maps to plan tile routes in Skara Brae, the starting wilderness
and Tarmitia. [Plus/4 World walkthrough](https://plus4world.powweb.com/software/Bards_Tale_III),
[Richard J. Hutchison's maps](https://bardstaleonline.com/bt3/walkthrough/hutchison-solution-and-maps).

Run the first replay from the games directory after building the image.

```sh
python3 bards_tale_iii_d82/tests/test_playthrough.py
```

The replay uses the supplied save on Character, which starts in Hiroshima.
It checks each turn and step and follows the passage to Rome. Monitor
checkpoints skip random encounters in this navigation test. VICE writes the
move log, screenshots and monitor transcript under `tests/build/hiroshima-*/`.
Pass `--pi1551 /path/to/pi1551` to use another build of the same backend.

## Recorded campaign opening

Run `make -C bards_tale_iii_d82/src campaign` from the games directory with the
same VICE backend and FFmpeg. The test boots a fresh copy of the D82, declines
the supplied save, assembles the party in the Refugee Camp and follows the
walkthrough through the Wilderness, Skara Brae and the Review Board to the
Mad God's Temple. The party gives the priest the walkthrough password, descends
from the Catacombs into the Tunnels and reaches the clue for the next dungeon.
The test checks the region, coordinates and facing after each move and verifies
that the game selects Dungeon A on the D82.

Each run writes `recording.jsonl` with the keys and map state, VICE screenshots,
the monitor transcript and `playthrough.mp4` under `tests/build/campaign-*/`.
The MP4 uses the recorded screenshots as frames.
The test bypasses random encounters through VICE monitor checkpoints while
running the original game menus, movement and map scripts.

## Full D82 campaign verification

I played through the D82 before adding the trainer, at commit `e641c35`, with SHA-256
`536425cd8e79a3001ea2e7f4577060999a755ed3b817f4fd11782f42934c9976`.
I started a new party in the Refugee Camp and played through the main
quests, freed all six statues in Malefia and got to Tarjan's epilogue.
I used VICE with TCBM2SD and automatic disk changes. Twice I had to
restart VICE and continue with the same party from a checkpoint.

For this run I raised the party's stats and combat magic, topped up spell
points and skipped random encounters. I left the quest items, puzzles,
travel spells and scripted fights to the game.

I kept the recordings locally in `tests/build/verified-full-campaign/`. There is an
accelerated MP4, the ending images and a recording archive with key logs,
monitor commands, emulator snapshots and instructions for independent
checkpoint replays. The VICE screenshots clip the lower part of the picture.
The archive includes the full ending bitmap and frames with the scrolling
speech rendered from VICE RAM. YAPE 1.3.0 also displayed the same bitmap
with the lower part visible.

Run this from `games/` to check the extracted recording against the D82.

```sh
python3 bards_tale_iii_d82/tests/verify_campaign_recording.py \
    /path/to/campaign-recording /path/to/e641c35-bards_tale_iii.d82 --finished
```

The script checks the order of events and the disk image. Withdrawing five
relics from storage changed five bytes in the Character disk's storage
sector. A separate replay reproduced the whole resulting D82 byte for byte.
Separate checkpoint replays also covered the Gelidia lenses, the Tarmitia
battlefields, the Malefia entrance through Hawkslayer's Strifespear and the
epilogue after defeating Tarjan.

The D64 release passed a separate boot, save and restore check.
