# Myth V6.4/C — TCBM2SD patch in progress

This targets the working V6.4/C preview, preserving the limitations of that
original release. The filename loader at `$0578` uses TCBMFAST. The initial
program is rebuilt from its initialized state before the first external LOAD;
the bootstrap is packed using Exomizer and loads the original core from `CORE`.
Both the active driver and its original installation source are replaced.

```sh
python3 games/myth/build.py myth_working.d64
```

Requires `acme`, `exomizer` and `c1541`; the original disk hash is checked.
`startup.bin.exo` is an Exomizer raw compressed 64 KiB RAM capture at the first
`$FFD5` call from `$16AC`, with registers A=0, X=$8E, Y=$16, SP=$F6, P=$26.
The bootstrap restores the zero page, pending stack and TED setup before LOAD.
The provisional D80 has cold booted to the first world in VICE with TCBM2SD.

The final Exomizer compressed bootstrap has also cold booted to the first world.
The second world file was fetched byte for byte through TCBMFAST. This preview's
second world hangs after loading in the original too: see the linked source's
“Working And Broken Versions” section. Fixing those original engine/music bugs
is outside this loader patch.

Release checks still pending: normal world transition and restart/death paths,
and original behavior in YaPe. No final image is published yet.

Original: <https://plus4world.powweb.com/software/Myth>
