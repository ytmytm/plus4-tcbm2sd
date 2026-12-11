# Tass Times in Tonetown — TCBM2SD patch in progress

Two original D64 sides are mapped to tracks 1–35 and 40–74 of a D80. Their sectors
must be reserved in the D80 BAM. The boot file uses its original mid-LOAD entry;
it is not a normal SYS program.

`io.asm` implements TCBMFAST sector reads and writes. The original host's single
sector callers and logical 512 byte adapter are redirected to `sector_io`.
The DOS track table at `$C7E0` and keyboard code at `$C660–$C6FF` must be preserved.
The new transfer code starts at `$C6B6`, preserving the keyboard routine's final
`JMP $559B` at `$C6B3`, and ends before `$C7E0`. The public sector entry remains
`$C79A`. Preserve the boot file length (3383 bytes).

Skip the old CPU 1551 server installation at boot file offset `$C87` by replacing
`20 A9 ED` with `38 EA EA`. Set `$C605` to zero initially. The `$B9D8` call, stored
at boot file offset `$BBD`, must call `switch_side` instead. This changes the
track offset to 39 after the executable files have loaded, replacing the data
disk swap. Other `JSR $C79A` sites use the preserved public trampoline.

The prototype has shown the animated intro and reached the main user interface
in VICE with TCBM2SD. The first room has loaded its picture and text; save/restore remain under test;
there is no released image yet. The builder is available as:

```sh
python3 games/tass_times_in_tonetown/build.py TassTimes-1.d64 TassTimes-2.d64
```

It requires `acme` and `c1541`. The initial routine must
clear decimal mode for track arithmetic, then restore the caller's flags.

Original source disk SHA-256:

```
118199ede1572bd5eefa9e3210434ee429a00844ae58d4b3c4dd39ed757dae37
a63b3763f5a4b41f6756188534727465284711ab50b7e70a3d8bc344869317c5
```

Original: <https://plus4world.powweb.com/software/Tass_Times_In_Tonetown>
