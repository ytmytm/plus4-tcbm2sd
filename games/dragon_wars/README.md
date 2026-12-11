
# Dragon Wars

Origin: https://plus4world.powweb.com/software/Dragon_Wars

## disasm

Loader / intro disassembly effort

## repack

Title picture, music, utilities ('U' on title screen), loader all packaged into a single file for LOAD & RUN.

Like *Bard's Tale III* this game also uses ProDOS loader (inherited from Apple 2) with
disks and linear block numbers translated into 1541's track and sectors.

Unlike *Bard's Tale III* there was no effort to implement interleave, so loader is painfully slow (also on C64).

## src

Game patched for TCBM2SD fastloader. Use TCBM2SD buttons NEXT/PREV to switch among disk images.

Utilities will start but will not work - maybe that will be patched in the future too (but it has very little use).


## Plus/4 ending fix

The original Plus/4 port retained the C64 victory program. The correction
replaces its VIC drawing and SID/IRQ setup with a TED bitmap renderer and
native Plus/4 keyboard interrupt. It converts the eleven picture arrays to TED
colors and retains the original epilogue sequence, animation and final
"The End" screen. The epilogue is silent.

The TCBM2SD version includes this correction in its standard output:
[Dragon_Wars-tcbmfast.zip](../Dragon_Wars-tcbmfast.zip?raw=true) contains
`dragon_wars-tcbmfast.d64` and the original disks 2-5. Switch images with
NEXT/PREV as before. The [single D82 edition](../dragon_wars.d82?raw=true)
also includes the corrected ending.

For the original 1551 loader, download
[dragon wars fixed ending (1551).zip](../dragon%20wars%20fixed%20ending%20%281551%29.zip?raw=true).
It contains `dragon_wars_1-fixed-ending.d64` and the original disks 2-5.
Only the victory resource is changed; the DOS directory, BAM and boot loader
are preserved.

An optional [IPS binary patch](ending-plus4.ips?raw=true) contains the changed
bytes and their positions. Apply it to a copy of the original boot D64.

Build the standard TCBM2SD archive and the separate original-loader correction
from this directory:

```sh
make -C src
```

The ending correction is part of the normal D64 build. To regenerate only the
original-loader image and optional IPS patch (Python 3 and ACME required):

```sh
python3 patch_ending.py src/dragon_wars_1.d64 src/dragon_wars_1-fixed-ending.d64 --ips ending-plus4.ips
```

The patcher reuses the [TED ending assembly](../dragon_wars_d82/src/ending.asm)
and [picture converter](../dragon_wars_d82/src/ending.py) from the D82 version.

Automated walkthrough and epilogue checks are documented in
[tests/README.md](tests/README.md).

The corrected ending with the original 1551 loader was verified in YAPE 1.3.0
using full 1551 CPU emulation, from a native save immediately before the final
action through all four epilogue scenes and The End. The tested VICE builds
failed before the intro; see the [test notes](tests/README.md#original-1551-loader).
