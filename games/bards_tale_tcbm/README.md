The Bard's Tale I and II patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Notes

[The Bard's Tale (D80)](../bards_tale_i.d80?raw=true) and
[The Destiny Knight (D82)](../bards_tale_ii.d82?raw=true)
each fit on one disk. Mount a writable copy as device 8.
See the release notes for [I](release-i.txt) and [II](release-ii.txt).

```basic
LOAD"BARDS TALE",8,1
RUN
```

For The Destiny Knight, enter `LOAD"BARDS TALE II",8,1` instead. Space
leaves the introductory sequence. Press S at Utilities to start the game.
Use the guild's usual character and party commands to save to the mounted image.

The Plus/4 disks I found had already been played. I kept the saves and
used the [C64 and Apple II character disks](character-disks/) to reconstruct
the starting state of both games.

Both games ask `RESET CHARACTER DISK (Y/N)?` before the intro.
Press **N** to keep your saves. **Y erases your saves** and restores
the six starting characters, `*ATEAM` and Garth's original stock.
In II it also clears the bank accounts.

After a reset press A at the Guild, type `*ATEAM` and press Return.
Press E to leave. The old party on the supplied Plus/4 disk in II is
called `*A TEAM` (with a space).

I took the disk utilities out of the menu. To keep a backup, copy the
D80 or D82 before you reset it.

# Source

For the first game I used the boot D64 and the protected character G64. For the sequel I used
the four Plus/4 D64s and recovered damaged sectors from the C64 Dungeon
Disk side 1. See `sources.sha256` for the build inputs.

I kept the character disks I used for the resets and comparisons in
[`character-disks/`](character-disks/). To check the local copies run
`(cd character-disks && sha256sum -c SHA256SUMS)`. The build uses the
extracted party records. It doesn't need the C64 or Apple II emulators.
For III see [The Thief of Fate](../bards_tale_iii_d82/#source).

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE) and `sha256sum`.

## Makefile

`make` writes `bards_tale_i.d80` and `bards_tale_ii.d82` to `games/`.
The two ZIPs contain the fixes for the original loaders.
`make clean` removes the local build files.

## Disk I/O

Both games use the TCBM2SD `U0` sector protocol on `$FEF0`–`$FEF3`,
as in the [Dragon Wars D82 loader](../dragon_wars_d82/src/README.md).
The original application track and sector addresses stay intact. The packed
sides add track offsets 0 and 39 in I, and 0, 39, 77 and 112 in II.
The image builder allocates the reserved sectors in the BAM before
adding the BASIC launcher. It checks every packed sector afterward.

### The Bard's Tale

The first game loads its boot and intro through a linked-sector loader at `$FB00`.
The game then replaces that code while initializing its upper-memory
overlays. The runtime patch uses the 1541 loader's two overlay tables
on the boot side at track 17, sectors 0 and 1. It reads the requested
overlay from the character side and preserves the redirection from
`$F800` to `$0400` during page copies. Party writes use the original
character sector locations.

The Plus/4 character disk I got had already been played. Make Disk
copies all 683 sectors, including the saves. The [C64 instructions](https://www.mocagh.org/ea/bt1uk-alt2-manual.pdf#page=2)
assume you still have the original with `*ATEAM` on it.

For the reset I used [`bt1-c64-a2.d64`](character-disks/bt1-c64-a2.d64) from [TOSEC](https://bardstale.poverellomedia.com/thebardstale-files.html),
`Bards Tale 1 (1985)(Electronic Arts)(Side B)(Character Disk)[a2].d64`.
Its SHA256 is `2a2fe14203c1ce8fefdb0774ad995f93b724ec3536acbd3a6d0d9f2d42b1f23e`.
Skip the two-byte load address in each PRG. The first 896 bytes of
`NM00` are `ateam.bin`. The rest of `NM00` and all of `NM01` are zero.
`NM0A` contains Garth's stock. To check the party against the disk, run

```sh
tmp=$(mktemp -d)
c1541 character-disks/bt1-c64-a2.d64 -read nm00 "$tmp/nm00"
cmp -n 896 -i 2:0 "$tmp/nm00" ateam.bin
rm "$tmp/nm00"
rmdir "$tmp"
```

I compared the six characters, the party entry and the shop with the
[Apple II release by 4am and san inc](https://mirrors.apple2.org.za/ftp.apple.asimov.net/images/games/rpg/bards_tale/bards_tale_I/)
([`bt1-apple2-4am.dsk`](character-disks/bt1-apple2-4am.dsk)).
They match byte for byte. On the character DSK take 256 bytes each
from `$0F00`, `$0E00`, `$0D00` and 128 bytes from `$0C00`. The shop is at
`$2F00`. Brian has 30/30 HP on both disks.

The write tables at `$7C37` in the Plus/4 game give three areas on side B.
The first two cover track 1, sectors 0–15 (32 slots of 128 bytes).
The third is track 9, sector 2 (Garth's stock). On the D80 these are
tracks 40 and 48. I clear the unused slots and keep unlimited stock
(`$FF`) for items 1–22. All other counters start at zero. The launcher
reads back and checks each sector. I also killed the Samurai, saved at
the Guild and loaded the party after a cold start. The Samurai was back.

I had to fix two addresses in Mangar's Tower.

- Level 3. Solving the seven-word riddle wrote to `$FAC9` instead of `$06C9`.
  I checked in VICE that the stairs now come up at N9 E3.
- Level 5. The check for the three silver shapes wrote to `$F954` instead of
  `$0554`. You can now go north from N15 E10.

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
completed D80 campaign image. I haven't played through the original-loader version. The source disks come
from the 2025 `bards_tale(fixed).zip`. To build just this ZIP run

```sh
make ../Bards_Tale_I-fixed-g64.zip
```

### The Destiny Knight

I left the Plus/4 saves on the D82. For the reset I used the
[Apple II Character disk](https://mirrors.apple2.org.za/ftp.apple.asimov.net/images/games/rpg/bards_tale/bards_tale_II/).
I saved `bards_tale_ii_character.dsk` as [`bt2-apple2.dsk`](character-disks/bt2-apple2.dsk).
The six characters and `*ATEAM` match side B of the 4am and san inc
release ([`bt2-apple2-4am.dsk`](character-disks/bt2-apple2-4am.dsk)). To check `ateam2.bin`, take
256 bytes each at `$0F00`, `$0E00`, `$0D00` and 128 bytes at `$0C00`.
The party includes Samson. The DOS release has Sir Grady in his place.

I clear the remaining slots on track 2, sectors 1–15 and the bank
accounts in sector 18. The shop
sector (2/19) on my Plus/4 disk even had part of a character record in
it. I used the stock from the [C64 version](https://bardstaleonline.com/bt2/downloads).
On `Bard's Tale II (Character Disk).d64` ([`bt2-c64.d64`](character-disks/bt2-c64.d64))
check the 256 bytes at `$2800`.
Items 1–22 are always available. The rest start at zero.

The second game keeps the same loader entry points at `$0200` and `$FB00`. The original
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

For the other damaged Dark Domain events, the Makefile uses the included
C64 **Dungeon Disk side 1** D64. The builder verifies the reference track and
restores the exact sectors, including the Dark Lord and the continuation of
the princess encounter. The source images are read only.

[Bards_Tale_II-fixed-d64.zip](../Bards_Tale_II-fixed-d64.zip?raw=true) contains
the four Plus/4 D64 images with nine sectors recovered on disk 3 and
the combat sector repaired on disk 4. Sector 3/9 on disk 4 has 134 corrupt
bytes in the shared combat dispatcher (`$9964–$99E9`). Its intact copies
on disks 2 and 3 are identical. I used one of those copies to fix the crash at `$99CD` when you select
Defend in Oscon’s Fortress.
The ZIP includes notes on the repairs and SHA-256 sums for the sources and
patched disks. I played through the D82. I haven't checked gameplay with
the original loader on the repaired D64s.

To build just this ZIP run

```sh
make ../Bards_Tale_II-fixed-d64.zip
```

## VICE regression test

Build both images, then run `python3 test_vice.py /path/to/Pi1551-project`.
The argument is the directory containing `tools/vice_session.py` and the
TCBM2SD-enabled `build/vice-browser/xplus4`. The test mounts a disposable
copy through the emulated DOS, uses KERNAL LOAD and BASIC RUN, and exits
each intro using the keyboard matrix. It checks I's recovered character-side data and
the two distinct dungeon overlays in II. It also checks that writes
change only the targeted character bytes.

I tried Disk Options and Save Party from the keyboard in both guilds.
Saving `*TEST` changed one sector on each character disk.

## Gameplay replays

Use the same VICE as for the sector tests.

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

### Full games

For `routes/full1.json` I started from a cold boot, answered Y and loaded
`*ATEAM`. The replay checks the whole D80 before the intro. I collected
the Eye, Crystal Sword, three silver shapes and Onyx Key, solved the tower riddles and
defeated Mangar. After Kylearan gives you the reward and disappears,
you're still in Mangar's Tower at N19 E10.

I made combat easier in the test runs. The script tops up hit points and
spell points, clears harmful conditions, shortens delays and selects the
fastest text speed. It keeps friendly quest characters alive but leaves
quest conditions like the Old Warrior's poisoning alone. It blocks damage
to the party except when fighting a hostile Doppelganger. Then it allows
party attacks and heals only the real characters between rounds. It clears
possession to end those encounters.

In the sequel I also gave the party 32 melee attacks, the maximum hit and damage
bonus and extra Bard songs. The spellcasters have all five schools at level
7 and use Dreamspell. The game handles monster damage, quest rewards,
inventory and map changes.

```sh
python3 replay.py /path/to/Pi1551-project 1 --route routes/full1.json
```

I ran `routes/full2.json` from a cold boot, answered Y and loaded
`*ATEAM`. All 342 checkpoints passed in one run. I collected the seven
fragments, took them to Narn and defeated Lagoth Zanta. The last three
screens show the King's thanks, "Congratulations, your quest is over"
and the Guild in Tangramayne.

The [earlier run](tests/evidence/bardstale2-final-image-run.json)
also covered saving and reloading the winning party. That was before
I added the reset.

```sh
python3 replay.py /path/to/Pi1551-project 2 --route routes/full2.json
```

I used `routes/princess2.json` for the optional Dark Domain quest in II. It covers
MANGAR and PASS, the Winged Creature, both chasms, Watchwood Melody,
the Dark Lord, and the Princess’s return through the dungeon entrance.
I got the Royal Magician’s final message on the D82. I corrected chapters
and reloaded a checkpoint on the way back. See
`tests/evidence/bardstale2-princess-run.json`.

```sh
python3 replay.py /path/to/Pi1551-project 2 --route routes/princess2.json
```

To continue playing and record a new route use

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
for I, and the [Tangramayne map](https://bardstaleonline.com/bt2/maps/tangramayne),
the [Dark Domain map](https://bardstaleonline.com/bt2/maps/dark-domain_1)
and [Destiny Knight walkthrough](https://bardstale.brotherhood.de/talefiles/2/docs/BT2-Walkthrough.pdf)
for II. The [C64 command summary](https://www.lemon64.com/doc/bards-tale-2/78)
gives the portal controls, which also work in the Plus/4 port.
