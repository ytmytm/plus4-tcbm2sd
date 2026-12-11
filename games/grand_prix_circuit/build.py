#!/usr/bin/env python3
"""Build a TCBM2SD Grand Prix Circuit D80 from Ceekay's 1551 D64."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "fa7247718d3fd8c65ddd855fa4e86d2a9a0c528842576780c863044bf119866c"


def build(source, output, work):
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the Ceekay 1551 disk image {source}")

    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]

    startup_file = work / "startup.bin"
    subprocess.run(
        ["exomizer", "raw", "-d", "-q", "-o", startup_file, ROOT / "startup.bin.exo"],
        check=True,
    )
    capture = startup_file.read_bytes()
    if len(capture) != 0xfbc0:
        raise ValueError("Unexpected length for the initialized game")
    startup = bytearray(0xfd00)
    startup[0x0300:] = capture[0x100:-0xc0]
    subprocess.run(["acme", ROOT / "load.asm"], cwd=work, check=True)
    loader = (work / "load.bin").read_bytes()
    # The race startup copies its disk driver from $f600 into page $06.
    for address in (0x064a, 0xf64a):
        startup[address:address + len(loader)] = loader
    (work / "startup-zp.bin").write_bytes(capture[:0x100])
    (work / "startup-low.bin").write_bytes(startup[0x0300:0x1000])
    (work / "startup-core.bin").write_bytes(b"\x00\x10" + startup[0x1000:])
    (work / "startup-high.bin").write_bytes(capture[-0xc0:])

    target = work / "grand-prix.d80"
    subprocess.run(["c1541", "-format", "grand prix,gp", "d80", target], check=True)
    subprocess.run(["acme", ROOT / "boot.asm"], cwd=work, check=True)
    subprocess.run(["c1541", target, "-write", "grand-prix.prg", "grand prix"], cwd=work, check=True)

    image = bytearray(target.read_bytes())
    directory = offset(39, 1, sectors_d80)
    assert image[directory:directory + 3] == b"\x00\xff\x82"
    border = b"-" * 16
    for i, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", border), 1):
        entry = directory + i * 32 + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    target.write_bytes(image)

    command = ["c1541", target, "-write", "startup-core.bin", "b,s"]
    track, sector = 18, 1
    while track:
        directory_block = read_sector(track, sector)
        for i in range(2, 256, 32):
            if directory_block[i] & 7 != 1:
                continue
            name = chr(directory_block[i + 3])
            assert directory_block[i + 4:i + 19] == b"\xa0" * 15
            file_track, file_sector = directory_block[i + 1:i + 3]
            contents = bytearray()
            while file_track:
                block = read_sector(file_track, file_sector)
                file_track, file_sector = block[:2]
                contents.extend(block[2:] if file_track else block[2:file_sector + 1])
            assert name != "B"  # Reserved for the unpacked startup data.
            path = work / name.lower()
            path.write_bytes(contents)
            command.extend(("-write", str(path), f"{name.lower()},s"))
        track, sector = directory_block[:2]
    subprocess.run(command, cwd=work, check=True)
    output.write_bytes(target.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent / "grand_prix_circuit.d80")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.source, args.output, Path(directory))
