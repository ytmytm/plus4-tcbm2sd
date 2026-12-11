# Bard's Tale III for Plus/4 and TCBM2SD

Mount [bards_tale_iii.d82](../bards_tale_iii.d82?raw=true) on TCBM2SD device 8
and start it from BASIC.

```basic
LOAD"BARDS TALE III",8,1
RUN
```

The image contains the Boot, Character, Dungeon A and Dungeon B disks. The game
selects the requested disk automatically. Character and game writes go to the
mounted image through TCBM2SD. Use the original D64 set for the title screen's
U/Utility backup and transfer tools, which expect separate disks.

Run `make -C bards_tale_iii_d82/src` from the games directory to build the
image. The builder keeps the original sector numbers and adds 0, 39, 74 or 109
to the track number, depending on the selected disk. It reserves all 2732
original sectors in the D82 BAM and compares their contents after adding the
boot program. The loader applies that offset to U0 reads and writes.

Run `make -C bards_tale_iii_d82/src test` to run the sector test and the replay
against disposable images using the same `build/vice-browser/xplus4` backend as
Dragon Wars D82. The sector test checks KERNAL LOAD, the original intro,
restoring the supplied party from Character into Dungeon B, and U0 writes
to the Character disk. Run `tests/test_vice.py` with `--pi1551 /path/to/pi1551`
to select another Pi1551 checkout.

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

A full campaign needs a separate start at the Refugee Camp. The first
chapter can check the route through Skara Brae to the Review Board and the
Mad God's Temple. The later chapters can verify spell and item acquisition,
map transitions and boss outcomes before carrying the same party into the
next chapter.
