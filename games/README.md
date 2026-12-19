Games I patched for TCBM2SD and [Pi1551](https://github.com/ytmytm/Pi1551).
See the individual game directories for the original disks, patches and Makefiles.

## Choosing a loader

- `-tcbm` uses the standard TCBM protocol. This one also works in YaPe with 1551 emulation.
- `-tcbmfast` uses the extra fastloader commands in TCBM2SD and [Pi1551](https://github.com/ytmytm/Pi1551). It won't work in YaPe.

Check that your drive or emulator can mount the image. I use D80, D81 and D82
for the extra space. Even with a D81 the loader still talks TCBM.

## Downloads

| Game | TCBM2SD / [Pi1551](https://github.com/ytmytm/Pi1551) + YaPe | TCBM2SD / [Pi1551](https://github.com/ytmytm/Pi1551) only | Plus/4 World | Notes |
| --- | --- | --- | --- | --- |
| [Alpharay](alpharay/) | [D81](alpharay-tcbm.d81?raw=true) | — | [Page](https://plus4world.powweb.com/software/Alpharay) | |
| [Bard's Tale I](bards_tale_tcbm/) | — | [D80 (ZIP)](Bards_Tale_I-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Bards_Tale) | **D80 — no disk swapping required.** [Tested through the ending](bards_tale_tcbm/#gameplay-replays) with `*ATEAM`. You can [reset the character disk to its starting state](#starting-a-new-game-in-the-bards-tale). Both downloads fix the riddle stairs and the three-shape gate in Mangar's Tower. **Original loader with tower fixes** — [D64 + G64 (ZIP)](Bards_Tale_I-fixed-g64.zip?raw=true). [Fix details](bards_tale_tcbm/#disk-io). |
| [Bard's Tale II](bards_tale_tcbm/) | — | [D82 (ZIP)](Bards_Tale_II-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Bards_Tale_II) | **D82 — no disk swapping required.** [Tested through the ending](bards_tale_tcbm/#gameplay-replays) with `*ATEAM`. You can [reset the character disk to its starting state](#starting-a-new-game-in-the-bards-tale). Both downloads restore Dark Domain events on disk 3 and fix a combat crash on disk 4. **Original loader with disk repairs** — [4 D64s (ZIP)](Bards_Tale_II-fixed-d64.zip?raw=true). [Repair details](bards_tale_tcbm/#disk-io). |
| [Bard's Tale III](bards_tale_iii_d82/) | — | [D82](bards_tale_iii.d82?raw=true), [4 D64s (ZIP)](Bards_Tale_III-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Bards_Tale_III) | **D82 — no disk swapping required.** You can [reset the character disk to its starting state](#starting-a-new-game-in-the-bards-tale) and enable the optional codewheel trainer. [Tested through the ending](bards_tale_iii_d82/#full-d82-campaign-verification). [D64 details](bards_tale_iii/). |
| [Battle Chess](battle_chess/) | — | [D80](battle_chess.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Battle_Chess_1551) | **D80 — no disk swapping required.** Fast sector reads and writes. |
| [Dragon Wars](dragon_wars_d82/) | — | [D82](dragon_wars.d82?raw=true), [5 D64s (ZIP)](Dragon_Wars-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Dragon_Wars) | **D82 — no disk swapping required.** All 147 paragraphs in the game. [Tested through the ending](dragon_wars_d82/src/README.md#campaign-replay). All three versions have the Plus/4 ending fix. **Original 1551 with ending fix** — [5 D64s (ZIP)](dragon%20wars%20fixed%20ending%20%281551%29.zip?raw=true). [D64 and ending-fix details](dragon_wars/#plus4-ending-fix). |
| [Ghosts 'n Goblins Arcade](ghosts_n_goblins/) | [D64](ghosts_n_goblins-tcbm.d64?raw=true) | — | [Page](https://plus4world.powweb.com/software/Ghosts_N_Goblins_Arcade_Version) | |
| [Giana Sisters](giana_sisters/) | [D64](giana_sisters-tcbm.d64?raw=true) | [D64](giana_sisters-tcbmfast.d64?raw=true) | [Page](https://plus4world.powweb.com/software/Giana_Sisters) | |
| [Gnome Ranger](gnome_ranger/) | — | [D80](gnome_ranger.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Gnome_Ranger) | **D80 — no disk swapping required.** All three parts with pictures. 24 saves on disk. |
| [Grand Prix Circuit](grand_prix_circuit/) | — | [D80](grand_prix_circuit.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Grand_Prix_Circuit) | Hold **I** to start the engine, press **Shift+3** for first gear, then hold **3** to accelerate. |
| [Ingrid's Back](ingrids_back/) | — | [D80](ingrids_back.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Ingrids_Back) | **D80 — no disk swapping required.** All three parts with pictures. 24 saves on disk. |
| [Laser Squad II](laser_squad_ii/) | — | [D80](laser_squad_ii.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Laser_Squad_II) | Five scenarios, seven save slots. |
| [Lemmings](lemmings/) | [D64](lemmings-tcbm.d64?raw=true) | [D64](lemmings-tcbmfast.d64?raw=true) | [Page](https://plus4world.powweb.com/software/Lemmings) | |
| [Lykia and Lykia Prologue](lykia/sd2iec-ted/) | [D81 images (ZIP)](lykia-ted-tcbm.zip?raw=true) | — | [Lykia](https://plus4world.powweb.com/software/Lykia), [Prologue](https://plus4world.powweb.com/software/Lykia_Prologue_-_Nathans_Journey) | TED sound version. |
| [Myth V6.4/C](myth/) | — | [D80](myth.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Myth) | Preview. The original hangs after loading the second world. |
| [Pets Rescue](petsrescue/) | [D81](petsrescue-tcbm.d81?raw=true) | — | [Page](https://plus4world.powweb.com/software/Pets_Rescue) | |
| [Prince of Persia](prince_of_persia/) | [D81](prince-tcbm.d81?raw=true) | [D81](prince-tcbmfast.d81?raw=true) | [Page](https://plus4world.powweb.com/software/Prince_of_Persia) | |
| [Spy Collection](spy_collection/) | — | [D80](spy_collection.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Spy_Collection) | Spy vs Spy, Arctic Antics and The Island Caper. In Spy vs Spy settings, press **F2** for keyboard controls (Q/A, Z/X, Space). |
| [Tass Times in Tonetown](tass_times_in_tonetown/) | — | [D80](tass_times_in_tonetown.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Tass_Times_In_Tonetown) | **D80 — no disk swapping required.** Fast loading and saving. |
| [The Goonies](goonies/) | — | [D80](goonies.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Goonies) | Original intro and rooms. |
| [The Lands of Zador](lands_of_zador/) | — | [D80](lands_of_zador.d80?raw=true) | [Page](https://plus4world.powweb.com/software/The_Lands_Of_Zador) | Original intro and levels. Fixed an intermittent black screen after the intro. |
| [Turbo Outrun](turbo_outrun/) | [D64](turbo_outrun-tcbm.d64?raw=true) | [D64](turbo_outrun-tcbmfast.d64?raw=true) | [Page](https://plus4world.powweb.com/software/Turbo_Outrun) | |

## Starting a new game in The Bard's Tale

The Plus/4 disks I found had already been played. I kept those saves and
reconstructed the starting state for all three games from the [C64 and
Apple II character disks](bards_tale_tcbm/character-disks/).

On the D80 and D82 versions, answer **Y** to `RESET CHARACTER DISK (Y/N)?`
for a clean start with `*ATEAM` in [I and II](bards_tale_tcbm/#notes) or
`*Interplayers` in [III](bards_tale_iii_d82/#notes). **Y overwrites your
saves.** Press **N** to keep them.

## Games already compatible with TCBM2SD

- Adventures In Time https://plus4world.powweb.com/software/Adventures_In_Time
- Dizzy V https://plus4world.powweb.com/software/Dizzy_V_-_Spellbound_Dizzy
- Laser Squad https://plus4world.powweb.com/software/Laser_Squad
- Summer Events https://plus4world.powweb.com/software/Summer_Events
- Winter Events https://plus4world.powweb.com/software/Winter_Events

---

all patches by Maciej 'YTM/Elysium' Witkowiak
