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

The Plus/4 version still had the C64 ending. I converted all 11 pictures to TED colours and replaced the VIC
drawing routines and SID/IRQ setup with a TED bitmap routine and a Plus/4
keyboard interrupt. The animation and The End are there. No sound.

[Dragon_Wars-tcbmfast.zip](../Dragon_Wars-tcbmfast.zip?raw=true) contains
`dragon_wars-tcbmfast.d64` and the original disks 2–5. Use NEXT/PREV as before.
I also put the fix in the [D82 version](../dragon_wars.d82?raw=true).

For the original 1551 loader, download
[dragon wars fixed ending (1551).zip](../dragon%20wars%20fixed%20ending%20%281551%29.zip?raw=true).
It contains `dragon_wars_1-fixed-ending.d64` and the original disks 2-5.
I changed only the ending on disk 1. The directory, BAM and loader are intact.

An optional [IPS binary patch](ending-plus4.ips?raw=true) contains the changed
bytes and their positions. Apply it to a copy of the original boot D64.

Build both versions from this directory with

```sh
make -C src
```

For just the 1551 disk and IPS patch use Python 3 and ACME.

```sh
python3 patch_ending.py src/dragon_wars_1.d64 src/dragon_wars_1-fixed-ending.d64 --ips ending-plus4.ips
```

The patcher reuses the [TED ending assembly](../dragon_wars_d82/src/ending.asm)
and [picture converter](../dragon_wars_d82/src/ending.py) from the D82 version.

I tested the original 1551 loader in YaPe 1.3.0 with full drive CPU emulation.
I continued from a save at the pit and checked all four scenes and The End.
The VICE builds I tried stopped before the intro.
See [walkthrough tests](tests/README.md) and [1551 notes](tests/README.md#original-1551-loader).
