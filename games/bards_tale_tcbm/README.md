# The Bard's Tale I and II for Plus/4 and TCBM2SD

[Download the tested Bard I D80 package](../Bards_Tale_I-tcbmfast.zip?raw=true)
and [Bard II D82 package](../Bards_Tale_II-tcbmfast.zip?raw=true).

Each game has one writable disk image. The Bard's Tale uses D80 and The
Destiny Knight uses D82. Mount the image on TCBM2SD device 8, then run:

```basic
LOAD"BARDS TALE",8,1
RUN
```

For The Destiny Knight, enter `LOAD"BARDS TALE II",8,1` instead. Space
leaves the introductory sequence. Press S at Utilities to start the game.
Use the guild's usual character and party commands to save to the mounted image.
Both directories show the credit `PATCHED FOR TCBM2SD BY YTM/ELYSIUM 2026`
between two rows of hyphens. The five zero-block DEL entries follow the
game file.

## Build

Run from this directory with Python 3, ACME, Exomizer and VICE's `c1541`.
Exomizer packs the BASIC launcher for Plus/4. The inputs are the original
Plus/4 releases. For I, use the boot D64 and the protected
character G64 from the 2025 recovery. For II, pass the four D64s in order.

```sh
python3 build.py 1 /path/to/bards_tale_a.d64 /path/to/bards_tale_b.g64 \
    -o bardstale1-tcbmfast.d80

python3 build.py 2 /path/to/"Bard's Tale II - disk "{1,2,3,4}.d64 \
    -o bardstale2-tcbmfast.d82
```

To recover all damaged Dark Domain events in II, add
`--c64-dungeon-side1 "/path/to/Bard's Tale II (Dungeon Disk side 1).d64"`.

The Make Disk path in I is disabled because it writes an entire floppy.
The combined image already contains the writable character disk.

## Disk I/O

Both games use the TCBM2SD `U0` sector protocol on `$FEF0`–`$FEF3`,
as in the [Dragon Wars D82 loader](../dragon_wars_d82/src/README.md).
The original application track and sector addresses stay intact. The packed
sides add track offsets 0 and 39 in I, and 0, 39, 77 and 112 in II.
The image builder allocates the reserved sectors in the BAM before
adding the BASIC launcher. It checks every packed sector afterward.

I loads its boot and intro through a linked-sector loader at `$FB00`.
The game then replaces that code while initializing its upper-memory
overlays. The runtime patch uses the 1541 loader's two overlay tables
on the boot side at track 17, sectors 0 and 1. It reads the requested
overlay from the character side and preserves the redirection from
`$F800` to `$0400` during page copies. Party writes use the original
character sector locations.

The seven-word riddle on Mangar's Tower level 3 also needs a conversion
fix. Its stair activation writes to `$FAC9` in the distributed game,
although the Plus/4 map attribute is at `$06C9`. The builder fixes that
operand. Answering the riddle now reveals the stairs at N9 E3; this was
checked by walking there and receiving the native stair prompt in VICE.
The geometric gate on level 5 has the same conversion problem: its check
for the three silver shapes writes to `$F954` instead of `$0554`. That
operand is corrected too, so the party can pass north from N15 E10.

The protected G64 contains odd sectors with custom GCR headers on
tracks 3 through 29, except track 18. The builder decodes those headers
and verifies the data checksums for all 683 sectors. The ordinary D64
copies of that side are missing data. See the [Plus/4 World recovery
thread](https://plus4world.powweb.com/forum/24753).

[Bards_Tale_I-fixed-g64.zip](../Bards_Tale_I-fixed-g64.zip?raw=true) contains
the original boot D64 and a corrected character G64. Both Mangar's Tower
fixes above are included. Only the two operand bytes and their GCR checksums
changed. The original loader, protected headers and Make Disk utility are
intact. Use a writable copy of side B. Both corrected sectors match the
completed D80 campaign image. The original-loader edition has not had a
full playthrough. To rebuild from the extracted 2025 `bards_tale(fixed).zip`:

```sh
python3 repair_g64.py /path/to/plus4-disks Bards_Tale_I-fixed-g64.zip
```

II keeps the `$0200` to `$FB00` loader ABI throughout. The original
disk-ID check selects the embedded character or dungeon side before
reading the ID sector. Requests that skip the disk-ID check, including the
combat overlay, use the selected side. Some dungeon overlays finish with
a track byte of `$28` or higher. The linked-sector reader preserves that
end-of-stream convention.

The distributed Plus/4 disk 3 repeats the same unrelated block in nine
sectors on track 23. The Dark Domain level 3 riddle starts at 22/18 and
links to 23/0 on both platforms. C64 sector 23/0 ends the stream with a
52-byte payload. Plus/4 sector 23/4 preserves that payload. The builder
restores the original link and payload, and the VICE regression checks all
52 bytes through the loader. [C64 reference disk set](https://bardstale.brotherhood.de/talefiles/2/files/index.html)

The archived Plus/4 G64 also has repeated sector headers and missing
sector numbers on track 23. Two physical blocks have sector ID 13 and
the exact payload repeated across the damaged D64. The archive identifies
this G64 as an attempt to recover the protected disks. [Plus/4 archive](https://www.zimmers.net/anonftp/pub/cbm/plus4/Games/misc/b/Bards_Tale_II_d64.zip)

For the other damaged Dark Domain events, pass the C64 **Dungeon Disk
side 1** D64 using `--c64-dungeon-side1`. The builder verifies the reference
track and restores the exact sectors, including the Dark Lord and the
continuation of the princess encounter. The source images are read only.

[Bards_Tale_II-fixed-d64.zip](../Bards_Tale_II-fixed-d64.zip?raw=true) contains
the four Plus/4 D64 images with nine sectors recovered on disk 3 and
the combat sector repaired on disk 4. Sector 3/9 on disk 4 has 134 corrupt
bytes in the shared combat dispatcher ($9964–$99E9). Its intact copies
on disks 2 and 3 are identical. The builder restores that sector too;
the original data crashes at $99CD when selecting Defend in Oscon’s Fortress.
It includes the repair description, source hashes and output SHA-256 sums.
The TCBM2SD development campaign reached its native ending. Original-loader
gameplay on the repaired D64s still requires verification.
To reproduce the archive, run the following command from this directory.

```sh
python3 repair_d64.py /path/to/plus4-disks \
    "/path/to/Bard's Tale II (Dungeon Disk side 1).d64" /path/to/output.zip
```

## VICE regression test

Build both images, then run `python3 test_vice.py /path/to/Pi1551-project`.
The argument is the directory containing `tools/vice_session.py` and the
TCBM2SD-enabled `build/vice-browser/xplus4`. The test mounts a disposable
copy through the emulated DOS, uses KERNAL LOAD and BASIC RUN, and exits
each intro using the keyboard matrix. It checks I's recovered character-side data and
the two distinct dungeon overlays in II. It also checks that writes
change only the targeted character bytes.

Both guilds were also tested through the keyboard using Disk Options
and Save Party. On the disposable images, saving `*TEST` changed
one sector on the embedded character side of each game.

## Gameplay replays

Run the current gameplay routes with the same VICE backend as the sector tests:

```sh
python3 replay.py /path/to/Pi1551-project 1
python3 replay.py /path/to/Pi1551-project 2 --screenshots /tmp/bt2-replay
```

The runner mounts a disposable copy of the image, starts the original
game and injects keys into its pending-key byte after the keyboard scan.
The checkpoints verify coordinates and can also check facing, area,
dungeon level, loaded overlays and text decoded from the game’s bitmap. Both routes use the parties already on the images. The
Bard’s Tale I plays the Samurai battle through the original combat menu,
orders wine at the Scarlet Bard, and crosses the Cellars to the Sewers.
The Bard’s Tale II prepares a level-64 party, answers both Magic Mouths on
Dark Domain level 3 and descends to level 4. Both replays use the game's
Run command for incidental encounters. Both routes are partial campaigns.

Two additional replays cover the routes to Catacombs level 3 in I and
The Tombs level 2 in II. They start with the on-disk parties and prepare
them at level 64 with maximum attributes, 999 hit points and advanced
spells in the test session. They use the original spells, doors and
quest prompts. These replays end before the final bosses.

```sh
python3 replay.py /path/to/Pi1551-project 1 --route routes/campaign1.json
python3 replay.py /path/to/Pi1551-project 2 --route routes/campaign2.json
```

A full route for I is available as `routes/full1.json`. It collects the Eye,
Crystal Sword, three silver shapes and Onyx Key, solves both tower riddles,
defeats Mangar, checks Kylearan’s native quest-complete message and receives
the reward. Every section has been played on the final D80 from a fresh
boot, including a complete replay with chapter corrections and resumes.
These runs are not claimed as uninterrupted single-pass replays. The Plus/4 ending leaves the party in Mangar’s Tower
at N19 E10 after Kylear vanishes.

The full-route fixture refreshes hit points, spell points and player conditions
before combat rounds. In II it also gives player characters 32 melee
attacks, a maximum positive hit/damage bonus and replenished Bard song uses. Busy waits are
shortened in test RAM. Friendly quest NPC hit points are refreshed while their
existing quest conditions, including the Old Warrior’s poison, are preserved.
Combat damage and harmful effects on party targets are blocked in test RAM.
During encounters with a hostile Doppelganger, native party damage is restored
so the illusion can be killed; the fixture still heals the real characters
between rounds.
Damage to monsters and all quest awards run through the game. Doppelgangers
are excluded from the stat refresh. Inventory and map changes come from the game. The runner handles hostile
Doppelgangers through native party attacks and ends possession encounters after
curing player conditions. II’s test spellcasters have all five schools at level 7 and use the native
Dreamspell. The runner selects the game’s fastest text mode for the test session.

```sh
python3 replay.py /path/to/Pi1551-project 1 --route routes/full1.json
```

`routes/full2.json` records II’s seven-fragment campaign, including the native
Narn transformation, the battle against Lagoth Zanta and 60 Balder Guards,
the King’s quest-complete ending and return to the Guild. A development run
has reached that ending; its source-disk repairs and driver corrections
required checkpoint/chapter resumes. See `tests/evidence/bardstale2-discovery-run.json`.
The separate replay from a fresh boot of the final D82 has also completed
all seven quests, Narn, Zanta, the King's quest-complete ending and return
to the Guild. The winning party was saved and reloaded through the native
Guild UI; only the embedded character side changed. See
[`bardstale2-final-image-run.json`](tests/evidence/bardstale2-final-image-run.json)
for the captured endings, input log and checkpoint log. This run used driver
chapter corrections and native recovery after an early defeat; no emulator
snapshot was loaded or quest item directly awarded. A redundant final combat
check acknowledged the first King page before its assertion; the native
thanks and quest-complete pages were verified and captured. The route now
omits that duplicate check.

```sh
python3 replay.py /path/to/Pi1551-project 2 --route routes/full2.json
```

`routes/princess2.json` covers II’s complete optional Dark Domain quest:
MANGAR and PASS, the Winged Creature, both chasms, Watchwood Melody,
the Dark Lord, and the Princess’s return through the dungeon entrance.
The final D82 produced the native Royal Magician quest-complete message;
see `tests/evidence/bardstale2-princess-run.json`. Chapter corrections and
a return-path checkpoint reload were used during this verification.

```sh
python3 replay.py /path/to/Pi1551-project 2 --route routes/princess2.json
```

To play an onward segment and record it to a new route file:

```sh
python3 replay.py /path/to/Pi1551-project 2 \
    --route routes/bardstale2.json --record /tmp/bt2-extended.json \
    --screenshots /tmp/bt2-extended
```

In record mode, enter batches of keys and name each checkpoint. Use
`=` for Return, `_` for Escape, `+` and `-` for the spell offset
controls, and `/512` to let 512 keyboard scans elapse while the game
prints a message. `/text` prints the current
screen text to the terminal. Press Ctrl+D at the key prompt to save the replay. Omit `--route` to record from startup.

Route references are the [Skara Brae map](https://bardstaleonline.com/bt1/maps/skara-brae)
and the [original C64 walkthrough](https://gamefaqs.gamespot.com/c64/564329-the-bards-tale-tales-of-the-unknown-volume-i/faqs/1557)
for I, and the [Tangramayne map](https://bardstaleonline.com/bt2/maps/tangramayne)
the [Dark Domain map](https://bardstaleonline.com/bt2/maps/dark-domain_1)
and [Destiny Knight walkthrough](https://bardstale.brotherhood.de/talefiles/2/docs/BT2-Walkthrough.pdf)
for II. The [C64 command summary](https://www.lemon64.com/doc/bards-tale-2/78)
gives the portal controls, which also work in the Plus/4 port.
