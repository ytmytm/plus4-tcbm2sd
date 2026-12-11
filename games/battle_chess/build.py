#!/usr/bin/env python3
"""Build a TCBM2SD D80 from the two Ceekay 1551 D64 sides."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
HASHES = (
    "39d46962ef089bdc204bee07a392adaffc1339eb6b4a2deaecd664868731489b",
    "5fa6b659e5225fbc8b0a215b253e610a380bd2b4e47afc973fb4058770cb4b0f",
)


def sectors_d64(track):
    return 21 if track < 18 else 19 if track < 25 else 18 if track < 31 else 17


def sectors_d80(track):
    return 29 if track < 40 else 27 if track < 54 else 25 if track < 65 else 23


def offset(track, sector, geometry):
    return (sum(geometry(t) for t in range(1, track)) + sector) * 256


def add_d80_credit(image):
    """Append closed, zero-block DEL entries after the single boot PRG."""
    directory = offset(39, 1, sectors_d80)
    assert image[directory:directory + 3] == b"\x00\xff\x82"
    border = b"-" * 16
    credit = (border, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", border)
    for index, name in enumerate(credit, 1):
        entry = directory + 32 * index + 2
        assert image[entry:entry + 30] == bytes(30)
        image[entry] = 0x80  # Closed DEL, with no data blocks.
        image[entry + 3:entry + 19] = name.center(16)


def run(*args, work):
    subprocess.run(args, cwd=work, check=True)


def build(sources, output, work):
    sides = [source.read_bytes() for source in sources]
    for source, data, expected in zip(sources, sides, HASHES):
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for the Ceekay 1551 disk image {source}")

    run("c1541", sources[0], "-read", "battle chess +4 ", "stage.prg", work=work)
    boot = bytearray((work / "stage.prg").read_bytes()[2 + 0xc5:])
    # Skip the floppy copy utility. Both game sides are already on the D80.
    assert boot[0x632:0x635] == b"\x20\x00\x64"
    boot[0x632:0x635] = b"\xea" * 3
    (work / "original-boot.bin").write_bytes(boot)
    run("acme", ROOT / "boot.asm", work=work)
    run("acme", ROOT / "side.asm", work=work)

    side_patch = (work / "side.bin").read_bytes()
    target = work / "battle-chess.d80"
    run("c1541", "-format", "battle chess,bc", "d80", target, work=work)
    image = bytearray(target.read_bytes())
    for native, track_offset in zip(sides, (0, 39)):
        for track in range(1, 36):
            dest_track = track + track_offset
            group, index = divmod(dest_track - 1, 50)
            bam = offset(38, group * 3, sectors_d80) + 6 + 5 * index
            for sector in range(sectors_d64(track)):
                dest = offset(dest_track, sector, sectors_d80)
                src = offset(track, sector, sectors_d64)
                image[dest:dest + 256] = native[src:src + 256]
                if (track_offset, track, sector) == (0, 4, 8):
                    # The game's raster IRQ writes to two bytes in the old drive
                    # code. Leave its TED clock change in place.
                    assert image[dest + 0x17:dest + 0x1d] == bytes.fromhex("8e4f238ea223")
                    image[dest + 0x17:dest + 0x1d] = b"\xea" * 6
                if (track_offset, track, sector) == (0, 5, 9):
                    assert image[dest + 0xa8:dest + 0xac] == b"\xa2\x31\xa9\x41"
                    image[dest + 0xa8:dest + 0xa8 + len(side_patch)] = side_patch
                image[bam] -= 1
                image[bam + 1 + sector // 8] &= ~(1 << (sector % 8))

    target.write_bytes(image)
    run("c1541", target, "-write", "battle-chess.prg", "battle chess", work=work)
    packed = bytearray(target.read_bytes())
    add_d80_credit(packed)
    for track_offset in (0, 39):
        for track in range(1, 36):
            length = sectors_d64(track) * 256
            start = offset(track + track_offset, 0, sectors_d80)
            assert packed[start:start + length] == image[start:start + length]
    output.write_bytes(packed)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(f"Usage: {Path(sys.argv[0]).name} SIDE_A.d64 SIDE_B.d64 OUTPUT.d80")
    with tempfile.TemporaryDirectory() as directory:
        sources = [Path(arg).resolve() for arg in sys.argv[1:3]]
        build(sources, Path(sys.argv[3]), Path(directory))
