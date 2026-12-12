
This folder contains disk images of games fixed for TCBM2SD

Subfolders contain original images and patches

## Choosing a loader

- **TCBM** (`-tcbm`) uses the standard TCBM protocol. It works with TCBM2SD/[Pi1551](https://github.com/ytmytm/Pi1551) and also with YAPE using 1551 emulation.
- **TCBMFAST** (`-tcbmfast`) uses additional TCBM2SD/[Pi1551](https://github.com/ytmytm/Pi1551) fastloader commands. It requires TCBM2SD/[Pi1551](https://github.com/ytmytm/Pi1551) support. For YAPE, choose the TCBM version.

The image format also needs to be supported by the device or emulator.
Some releases use D80, D81 or D82 as data containers for their custom loaders.
The loader still communicates through TCBM, including when the container uses
the D81 format.

## Downloads

| Game | TCBM2SD / [Pi1551](https://github.com/ytmytm/Pi1551) + YAPE | TCBM2SD / [Pi1551](https://github.com/ytmytm/Pi1551) only | Plus/4 World | Notes |
| --- | --- | --- | --- | --- |
| [Alpharay](alpharay/) | [D81](alpharay-tcbm.d81?raw=true) | — | [Page](https://plus4world.powweb.com/software/Alpharay) | |
| [Bard's Tale I](bards_tale_tcbm/) | — | [D80 (ZIP)](Bards_Tale_I-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Bards_Tale) | **D80 — no disk swapping required.** Both sides in one image. **Walkthrough tested end to end, including the ending.** [Test scope](bards_tale_tcbm/#gameplay-replays). Both downloads fix the riddle stairs and the three-shape gate in Mangar's Tower. **Original loader with tower fixes** — [D64 + G64 (ZIP)](Bards_Tale_I-fixed-g64.zip?raw=true). [Fix details](bards_tale_tcbm/#disk-io). |
| [Bard's Tale II](bards_tale_tcbm/) | — | [D82 (ZIP)](Bards_Tale_II-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Bards_Tale_II) | **D82 — no disk swapping required.** All four disks in one image. **Walkthrough tested end to end, including the ending.** [Test scope](bards_tale_tcbm/#gameplay-replays). Both downloads restore Dark Domain events on disk 3 and fix a combat crash on disk 4. **Original loader with disk repairs** — [4 D64s (ZIP)](Bards_Tale_II-fixed-d64.zip?raw=true). [Repair details](bards_tale_tcbm/#disk-io). |
| [Bard's Tale III](bards_tale_iii_d82/) | — | [D82](bards_tale_iii.d82?raw=true), [4 D64s (ZIP)](Bards_Tale_III-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Bards_Tale_III) | **D82 — no disk swapping required.** All four disks in one image, with an optional codewheel trainer. **Walkthrough tested end to end, including the ending.** [Test scope](bards_tale_iii_d82/#full-d82-campaign-verification). [D64 details](bards_tale_iii/). |
| [Battle Chess](battle_chess/) | — | [D80](battle_chess.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Battle_Chess_1551) | **D80 — no disk swapping required.** Both sides in one image, sector fastloader and saves. |
| [Dragon Wars](dragon_wars_d82/) | — | [D82](dragon_wars.d82?raw=true), [5 D64s (ZIP)](Dragon_Wars-tcbmfast.zip?raw=true) | [Page](https://plus4world.powweb.com/software/Dragon_Wars) | **D82 — no disk swapping required.** All five sides in one image, with an in-game paragraph reader. **Walkthrough tested end to end, including the ending.** [Test scope](dragon_wars_d82/src/README.md#campaign-replay). The Plus/4 ending fix is included in all three downloads. **Original 1551 with ending fix** — [5 D64s (ZIP)](dragon%20wars%20fixed%20ending%20%281551%29.zip?raw=true), using the original 1551 loader. [D64 and ending-fix details](dragon_wars/#plus4-ending-fix). |
| [Ghosts 'n Goblins Arcade](ghosts_n_goblins/) | [D64](ghosts_n_goblins-tcbm.d64?raw=true) | — | [Page](https://plus4world.powweb.com/software/Ghosts_N_Goblins_Arcade_Version) | |
| [Giana Sisters](giana_sisters/) | [D64](giana_sisters-tcbm.d64?raw=true) | [D64](giana_sisters-tcbmfast.d64?raw=true) | [Page](https://plus4world.powweb.com/software/Giana_Sisters) | |
| [Gnome Ranger](gnome_ranger/) | — | [D80](gnome_ranger.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Gnome_Ranger) | **D80 — no disk swapping required.** Both sides, all three parts and pictures in one image, with fast loading and native disk saves. |
| [Grand Prix Circuit](grand_prix_circuit/) | — | [D80](grand_prix_circuit.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Grand_Prix_Circuit) | Hold **I** to start the engine, press **Shift+3** for first gear, then hold **3** to accelerate. |
| [Ingrid's Back](ingrids_back/) | — | [D80](ingrids_back.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Ingrids_Back) | **D80 — no disk swapping required.** Both sides, all three parts and pictures in one image, with fast loading and native disk saves. |
| [Laser Squad II](laser_squad_ii/) | — | [D80](laser_squad_ii.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Laser_Squad_II) | Five scenarios, fast loading and standard TCBM saves. |
| [Lemmings](lemmings/) | [D64](lemmings-tcbm.d64?raw=true) | [D64](lemmings-tcbmfast.d64?raw=true) | [Page](https://plus4world.powweb.com/software/Lemmings) | |
| [Lykia and Lykia Prologue](lykia/sd2iec-ted/) | [D81 images (ZIP)](lykia-ted-tcbm.zip?raw=true) | — | [Lykia](https://plus4world.powweb.com/software/Lykia), [Prologue](https://plus4world.powweb.com/software/Lykia_Prologue_-_Nathans_Journey) | TED sound version. |
| [Myth V6.4/C](myth/) | — | [D80](myth.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Myth) | Patch of the preview. Original second-world bugs remain. |
| [Pets Rescue](petsrescue/) | [D81](petsrescue-tcbm.d81?raw=true) | — | [Page](https://plus4world.powweb.com/software/Pets_Rescue) | |
| [Prince of Persia](prince_of_persia/) | [D81](prince-tcbm.d81?raw=true) | [D81](prince-tcbmfast.d81?raw=true) | [Page](https://plus4world.powweb.com/software/Prince_of_Persia) | |
| [Spy Collection](spy_collection/) | — | [D80](spy_collection.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Spy_Collection) | Spy vs Spy, Arctic Antics and The Island Caper. In Spy vs Spy settings, press **F2** for keyboard controls (Q/A, Z/X, Space). |
| [Tass Times in Tonetown](tass_times_in_tonetown/) | — | [D80](tass_times_in_tonetown.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Tass_Times_In_Tonetown) | **D80 — no disk swapping required.** Both sides in one image, with fast loading and saving. |
| [The Goonies](goonies/) | — | [D80](goonies.d80?raw=true) | [Page](https://plus4world.powweb.com/software/Goonies) | Original intro and rooms. |
| [The Lands of Zador](lands_of_zador/) | — | [D80](lands_of_zador.d80?raw=true) | [Page](https://plus4world.powweb.com/software/The_Lands_Of_Zador) | Original intro and levels. Fixed an intermittent black screen after the intro. |
| [Turbo Outrun](turbo_outrun/) | [D64](turbo_outrun-tcbm.d64?raw=true) | [D64](turbo_outrun-tcbmfast.d64?raw=true) | [Page](https://plus4world.powweb.com/software/Turbo_Outrun) | |

## Games already compatible with TCBM2SD

- Adventures In Time https://plus4world.powweb.com/software/Adventures_In_Time
- Dizzy V https://plus4world.powweb.com/software/Dizzy_V_-_Spellbound_Dizzy
- Laser Squad https://plus4world.powweb.com/software/Laser_Squad
- Summer Events https://plus4world.powweb.com/software/Summer_Events
- Winter Events https://plus4world.powweb.com/software/Winter_Events

---

all patches by Maciej 'YTM/Elysium' Witkowiak
