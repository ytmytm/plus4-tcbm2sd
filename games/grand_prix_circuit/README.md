Grand Prix Circuit patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

Ceekay's 1551 version from https://plus4world.powweb.com/software/Grand_Prix_Circuit

# Notes

[Download Grand Prix Circuit (D80)](../grand_prix_circuit.d80?raw=true)

PAL Plus/4, device 8. Leave the D80 writable for lap records.

```basic
LOAD"GRAND PRIX",8
RUN
```

## Driving

Hold **I** for a few seconds until the engine starts. Press **Shift+3**
to engage first gear, then release Shift and keep holding **3** to accelerate.
Use **Z/X** to steer and **W** to brake. Press **Esc** to end Practice
and **Space** to advance through each results table, even when the first
table already says `LOADING`.

## Loader

I skipped the intro loaders so the game starts at the car selection screen. All files on this D80 are PRGs. Both TCBMFAST and the KERNAL request
game data by a single character. TCBM2SD treated the old `B,S` request as a
literal filename, which caused flashing stripes immediately after RUN.

The driver name starts empty and Practice defaults to five laps. The boot
initializes the settings at `$FF40–$FF7F` and redirects the KERNAL IRQ vector
at `$0314` to a temporary handler. This prevents a freeze at `LOADING` if
an interrupt fires after the car menu reuses `$0340` and before the race
loader installs its own handler there.

The results screen saves lap records directly to the original single-sector
files because Pi1551 rejects overwriting them with `@:name,S`. The build
records their sector addresses, so keep the files in their original positions
on the D80. The results loader also restores TCBMFAST and the temporary
IRQ handler when it reloads the car menu.

Use Pi1551 2.02 or later. Some 2.01 builds acknowledge the last byte before the SD card
finishes writing. The game now waits for the drive to clear its status
before requesting the car menu. This prevents a stall at `LOADING` with
music still playing after the results tables disappear.

## Tests

I traced the original boot in YaPe with a 1551. I checked all 32 PRGs
against the source files with the TCBM2SD image reader. In VICE I could
reproduce the old startup problem and get to the [car menu](tests/start.png)
with the new disk.

With Pi1551 I tried McLaren, Practice, a driver name, 5 laps and Shift.
The test checks that `K` loads and the cockpit comes up on
[Canada](tests/canada.png) and [Brazil](tests/brazil.png).

After Esc and both results tables I checked the record write and the
TCBMFAST load of `W`. Back in the [car menu](tests/return.png) I chose
McLaren again. The name and lap count were still there and I could
[start another race in Brazil](tests/restart.png).

To reproduce the hang on the previous D80 I used Pi1551 `4daf535`,
80 ms SD sync delay and 35 µs idle polling delay. Start at the Canada
Practice Esc handler and press Space at both tables. On `4daf535` and
`dbbe46e` check for a write to 46/11, a load of `W` and the keyboard
loop at `$2C26`.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64 and builds `../grand_prix_circuit.d80`.

`startup.bin.exo` contains the game's initialized RAM at the first car selection keyboard poll. It stores `$0000–$00ff`, `$0300–$fcff` and `$ff40–$ffff` in order. The build unpacks it with Exomizer and installs the loader at `$064a` and in the copy the game uses to reinstall its disk routines.
