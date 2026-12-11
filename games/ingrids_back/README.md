# Ingrid's Back — TCBM2SD patch in progress

The two original sides fit on one D80. Both copies of the filename loader (the
initial program and the copy installed by the intro) are replaced with TCBMFAST
at `$0572`. The old packed programs were unpacked and repacked using Exomizer.
The intro entry is adjusted from `$1010` to the new Exomizer entry `$100D`.

```sh
python3 games/ingrids_back/build.py Ingrid_a.d64 Ingrid_b.d64
```

Requires `acme`, `exomizer` and `c1541`; both original disk hashes are checked.
The compressed native programs cover `$6000–$77CF` (entry `$7400`) and
`$5000–$CFFF` (entry `$5000`). They were captured before executing their original
unpacked entry points. The initial prototype reached the three part menu and
loaded part 1 in VICE with the TCBM2SD backend.

Release checks still pending: original behavior in YaPe, the repacked cold boot,
all three parts and pictures, and native save and restore. The builder leaves
sixteen free directory entries before the framed, centered DEL credits.

Original: <https://plus4world.powweb.com/software/Ingrids_Back>
