Bard's Tale III patched for TCBM2SD and Pi1551 (D82)

by Maciej 'YTM/Elysium' Witkowiak

# Source

[Csory's Plus/4 version](../bards_tale_iii/). I put Boot, Character,
Dungeon A and Dungeon B on one disk.

I used the Character disks from [Bard's Tale Online](https://bardstaleonline.com/bt3/downloads).
I kept the C64 source as [`bt3-c64.d64`](../bards_tale_tcbm/character-disks/bt3-c64.d64)
and the Apple II copy I compared it with as [`bt3-apple2.dsk`](../bards_tale_tcbm/character-disks/bt3-apple2.dsk).
The DSK in the archive is two bytes short (143358 bytes). I left it as
downloaded. All seven records are complete.

# Notes

Mount [bards_tale_iii.d82](../bards_tale_iii.d82?raw=true) on TCBM2SD device 8
and start it from BASIC.

```basic
LOAD"BARDS TALE III",8,1
RUN
```

The Plus/4 disk I found had a saved game in Hiroshima. I kept it on
the D82 and reconstructed the starting state using the C64 character
disk. I checked the starting party against the Apple II version.

At `RESET CHARACTER DISK (Y/N)?` press **N** to keep your saves.
**Y erases the saved game, roster and stored items.** Copy the D82
first if you want a backup. After a reset you start at the Refugee Camp
with an empty storage room and just the six original characters on the
roster. Press A and select `*Interplayers` to add the whole party.

At `DO YOU WANT TO USE CODEWHEEL (Y/N)?` press Y to play as usual or N
to have the game answer its own questions. This lasts until you restart.

The game switches sides automatically and saves to the D82. I disabled
U (Utilities) on this image. You can still use it on the separate D64s.

All six C64 characters and the `*Interplayers` party entry match the
Apple II records byte for byte. The DOS party has the same
six names in the same order.

To check `src/roster.bin`, take 128 bytes at each offset in order.

| Character disk | Ironpants, Greenbolt, Gwendolyn, Shadow, Morganna, Runeflinger, *Interplayers |
| --- | --- |
| C64 D64 | $23D00, $23680, $23D80, $23600, $24100, $24180, $23A00 |
| Apple II DSK | $22000, $22E80, $22080, $22E00, $22D00, $22D80, $22C00 |

The reset writes and reads back 26 sectors on tracks 67 and 68.
Blocks $10B-$10D hold the saved game, $10E-$10F the storage room and
$110-$117 the 32 roster slots.

I used to clear just the item numbers and charges in storage (67/14
and 68/0). This left the other two sectors of those blocks untouched.
I now restore 67/3 and 67/7 from the C64 Character disk at $22300
and $22700. They match the Apple II disk at $21300 and $21100.

The VICE test flips every bit in all 26 sectors, answers Y and compares
the whole disk with the expected image before the title screen.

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
same VICE backend and FFmpeg. The test boots a fresh copy of the D82, resets
the Character disk, assembles the party in the Refugee Camp and follows the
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

I booted a copy of the D82, answered Y to reset and N for the codewheel.
I added the six members of `*Interplayers` one at a time, with Shadow
third and Gwendolyn fourth. I bought a wineskin at the Scrapwood Tavern.

I played through all six worlds, freed all six statues in Malefia and
defeated Tarjan. I recorded 9457 keys and 7051 frames through the last
page of the epilogue. I didn't reload any snapshots on the way.

I used xplus4 with the TCBM2SD test backend. I boosted the party's stats
and combat magic in RAM, revived fallen characters, sped up the text and
skipped random encounters. I got the items and travel spells in the game.

I checked the storage room separately. It was empty after the reset.
When I returned from Tarmitia the elder said he'd put the prizes there.
The game wrote ten items at the end of track 67 sector 14 and their
charges on track 68 sector 0. I took five items from storage. I already
had Werra's shield. These were the only two sectors that changed after
the reset. I reset the finished disk again and compared it with the
one I started with. They matched byte for byte.

I replayed the epilogue from a snapshot taken just after the victory.
The final bitmap and colour data matched the first run. When I tried
replaying the battle itself from an earlier snapshot, the recorded keys
went out of sync with the combat menus.

To check the recording I kept locally, run

```sh
python3 bards_tale_iii_d82/tests/verify_campaign_recording.py \
    /path/to/campaign-recording bards_tale_iii.d82 --finished
```

The script checks the image, the keys against the VICE monitor log,
the order of the quests, the six statue messages and the epilogue.
The earlier recording at `e641c35` started with items in storage.
I kept support for checking that recording against its original D82.

The D64 release passed a separate boot, save and restore check.
