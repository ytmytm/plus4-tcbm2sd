Laser Squad II patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

[Original and trained versions](https://plus4world.powweb.com/software/Laser_Squad_II). I used the 1992 disk.

# Notes

[Download Laser Squad II (D80)](../laser_squad_ii.d80?raw=true)

PAL Plus/4, device 8.

```basic
LOAD"LASER SQUAD II",8
RUN
```

I skipped the disk intros so the game starts at the scenario menu.
All five scenarios are on the D80. Use a 7501/8501. I had problems with
a 6502 in the earlier version.

## Keyboard deployment

Choose **2 (Keyboard)**. Use **Q/A** for up/down, **O/P** for left/right and **Space** for fire.

In *The Assassins*, the blue **D** squares near the starting cursor belong to the opposing side. As Player 1, hold **O** to move about 16 squares left to the red **D** squares. Press **Space** on a free red **D** to place the soldier. The next name appears automatically. Repeat for the rest of the squad. Press **Space** at each "PRESS FIRE TO CONTINUE" prompt to start turn 1.

## Disk access

Mission and save-slot reads use TCBMFAST on TCBM2SD and Pi1551.
Save Game loads a small writer from file S. It writes the position and
directory via U0, keeping the disk mounted. Slots 1–7 use PRG names I–O.
Choosing an occupied slot replaces that save. Keep the disk layout intact.
Disk validation can free the blocks reserved for unused slots.

In VICE with both drives I loaded slot 1 after a cold start, saved
to slot 7 from the menu and loaded it again. I was back in turn 1.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64 and builds `../laser_squad_ii.d80`.

`startup.bin.exo` contains RAM just before selecting a scenario,
`$0000–$00ff`, `$0300–$fcff` and `$ff40–$ffff` in that order.
