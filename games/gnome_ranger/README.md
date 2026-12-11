# Gnome Ranger — TCBM2SD patch in progress

The two original sides fit on one D80. The resident filename loader at `$0572`
uses TCBMFAST. Both the initial loader and the replacement copy installed by the
intro are patched. Both programs are repacked with Exomizer; the jump from the
loader to the intro is adjusted from `$1010` to `$100D`.

Build with `acme`, `exomizer` and `c1541`:

```sh
python3 games/gnome_ranger/build.py gnome_ranger_a.d64 gnome_ranger_b.d64
```

The builder checks both source hashes. `loader-native.prg.exo` and
`intro-native.prg.exo` contain Exomizer raw compressed, unpacked original programs:
`$6000–$77CE` (entry `$7400`) and `$5000–$CFFF` (entry `$5000`). The original was
inspected in YaPe using its 1551 CPU emulation. The boot, engine and first part
have run in VICE with the TCBM2SD backend, and the original picture callback has
loaded and displayed picture `1` using TCBMFAST.

Release checks still pending: all three parts, further pictures, native save and
restore, and a cold boot of the final builder output. Sixteen free directory
slots precede the framed, centered DEL credits, allowing ordinary disk saves.

Original: <https://plus4world.powweb.com/software/Gnome_Ranger>
