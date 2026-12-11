
This folder contains disk images of games fixed for TCBM2SD

Subfolders contain original images and patches

## Choosing a loader

- **TCBM** (`-tcbm`) uses the standard TCBM protocol. It works with TCBM2SD/Pi1551 and also with YAPE using 1551 emulation.
- **TCBMFAST** (`-tcbmfast`) uses additional TCBM2SD/Pi1551 fastloader commands. It requires TCBM2SD/Pi1551 support. For YAPE, choose the TCBM version.

The image format also needs to be supported by the device or emulator.
Some releases use D80, D81 or D82 as data containers for their custom loaders.
The loader still communicates through TCBM, including when the container uses
the D81 format.

## Downloads

### TCBM and TCBMFAST editions

| Game | TCBM | TCBMFAST | Details |
| --- | --- | --- | --- |
| Alpharay | [D81](alpharay-tcbm.d81?raw=true) | — | [Notes](alpharay/) |
| Ghosts 'n Goblins Arcade | [D64](ghosts_n_goblins-tcbm.d64?raw=true) | — | [Notes](ghosts_n_goblins/) |
| Giana Sisters | [D64](giana_sisters-tcbm.d64?raw=true) | [D64](giana_sisters-tcbmfast.d64?raw=true) | [Notes](giana_sisters/) |
| Lemmings | [D64](lemmings-tcbm.d64?raw=true) | [D64](lemmings-tcbmfast.d64?raw=true) | [Notes](lemmings/) |
| Lykia and Lykia Prologue | [ZIP with D81 images](lykia-ted-tcbm.zip?raw=true) | — | [Notes](lykia/sd2iec-ted/) |
| Pets Rescue | [D81](petsrescue-tcbm.d81?raw=true) | — | [Notes](petsrescue/) |
| Prince of Persia | [D81](prince-tcbm.d81?raw=true) | [D81](prince-tcbmfast.d81?raw=true) | [Notes](prince_of_persia/) |
| Turbo Outrun | [D64](turbo_outrun-tcbm.d64?raw=true) | [D64](turbo_outrun-tcbmfast.d64?raw=true) | [Notes](turbo_outrun/) |

### TCBM2SD/Pi1551 releases

- [Download Battle Chess (D80)](battle_chess.d80?raw=true) - both sides in one image, TCBM2SD sector fastloader and saves. [Details](battle_chess/)
- [Download Spy Collection (D80)](spy_collection.d80?raw=true) - Spy vs Spy, Arctic Antics and The Island Caper on one image with the original selector and TCBM2SD sector loading. [Details](spy_collection/)
- [Download Grand Prix Circuit (D80)](grand_prix_circuit.d80?raw=true) - original car and circuit menus with TCBMFAST. [Details](grand_prix_circuit/)
- [Download The Lands of Zador (D80)](lands_of_zador.d80?raw=true) - original intro and levels with TCBMFAST. [Details](lands_of_zador/)
- [Download Laser Squad II (D80)](laser_squad_ii.d80?raw=true) - five scenarios with TCBMFAST and standard TCBM saves. [Details](laser_squad_ii/)
- [Download The Goonies (D80)](goonies.d80?raw=true) - original intro and rooms with TCBMFAST. [Details](goonies/)
- [Download Myth V6.4/C (D80)](myth.d80?raw=true) - TCBMFAST patch of the preview; original second-world bugs remain. [Details](myth/)
- [Download Tass Times in Tonetown (D80)](tass_times_in_tonetown.d80?raw=true) - both sides, automatic disk selection, TCBMFAST loading and saving. [Details](tass_times_in_tonetown/)
- [Download Ingrid's Back (D80)](ingrids_back.d80?raw=true) - all three parts and pictures, TCBMFAST loading and native disk saves. [Details](ingrids_back/)
- [Download Gnome Ranger (D80)](gnome_ranger.d80?raw=true) - all three parts and pictures, TCBMFAST loading and native disk saves. [Details](gnome_ranger/)
- [Download Dragon Wars (D82)](dragon_wars.d82?raw=true) - all five sides and an in-game paragraph reader, Plus/4 64 KB + TCBM2SD. [Details](dragon_wars_d82/)
- [Download Bard's Tale III (D82)](bards_tale_iii.d82?raw=true) - all four disks on one image with automatic disk selection and TCBM2SD fast loading and saving on Plus/4. [Startup and tests](bards_tale_iii_d82/)
- [Download Bard's Tale III (4 D64s, TCBMFAST)](Bards_Tale_III-tcbmfast.zip?raw=true) - Boot, Character, Dungeon A and Dungeon B as separate images. [Details](bards_tale_iii/)
- [Download Dragon Wars (5 D64s, TCBM2SD)](Dragon_Wars-tcbmfast.zip?raw=true) - sector fastloader and corrected Plus/4 ending. [Details](dragon_wars/)
- Original Dragon Wars Plus/4 correction: [Dragon Wars fixed ending (1551), 5 D64s](dragon%20wars%20fixed%20ending%20%281551%29.zip?raw=true). [Details](dragon_wars/#plus4-ending-fix)

## Preparing new patches

Use D80 containers, or D82 when the data needs more space, for TCBM2SD releases.

Use Exomizer for compression. Consider repacking old packers' output with Exomizer when it frees RAM for the loader or simplifies startup.

Show `PATCHED FOR TCBM2SD BY YTM/ELYSIUM 2026` during decompression or in the disk directory. For directory art, center the credit in the 16-character filename fields and add a line of hyphens above and below. Use zero-block `DEL` entries throughout.

## Games already compatible with TCBM2SD

- Adventures In Time https://plus4world.powweb.com/software/Adventures_In_Time
- Dizzy V https://plus4world.powweb.com/software/Dizzy_V_-_Spellbound_Dizzy
- Laser Squad https://plus4world.powweb.com/software/Laser_Squad
- Summer Events https://plus4world.powweb.com/software/Summer_Events
- Winter Events https://plus4world.powweb.com/software/Winter_Events
