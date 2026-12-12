# Myth V6.4/C for TCBM2SD

[Download the D80 image](../myth.d80?raw=true).

This patches the working V6.4/C **preview**. The first world, Pandemon, starts
through TCBMFAST. **The original second world hangs after loading.** The preview
also has graphics and boundary bugs; this patch preserves those original engine
limitations. See [Plus/4 World's description](https://plus4world.com/software/Myth)
for the source version and its known problems.

Use a PAL Plus/4 with 64 KB RAM and TCBM2SD, device 8:

```basic
LOAD"*",8
RUN
```

Press Space to start the loaded world. The D80 directory contains framed,
centered DEL credits. The source preview has no working persistent high score
file, as documented by Plus/4 World.

## Build

Requires `acme`, `exomizer` and `c1541`:

```sh
make
```

Run this from this directory. The source D64 images are included in the
repository. Make runs the build tools. `build.py` handles binary patches and
image layout. `make clean` removes the intermediate `build/` directory.

The original disk hash is checked. `startup.bin.exo` is an Exomizer raw compressed
64 KiB RAM capture at the first `$FFD5` call from `$16AC`, with A=0, X=$8E, Y=$16,
SP=$F6, P=$26. The bootstrap restores the zero page, pending stack and TED setup,
then resumes LOAD. It is packed with Exomizer and reads the native core from
`CORE`. The active filename loader at `$0578` and its installation source at
`$1081` are both replaced with TCBMFAST.

## Verification

The original loader was inspected in YaPe with 1551 CPU emulation. The final
compressed bootstrap cold boots to the first world in VICE with the TCBM2SD
backend. The original next-world path at `$1600` fetched file `1.` through the
patched loader; its complete payload matched the original. The second world's
original engine failure remains. [Test results and screenshots](tests/).
