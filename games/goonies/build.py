#!/usr/bin/env python3
"""Build a TCBM2SD D80 from Csory's 1551 release of The Goonies."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "81265edeaf43e26705f21c18cfce82aec5eaf184c5c7473a07fdc0eb5cee70ec"


def build(source, output, work):
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the Csory 1551 disk image {source}")

    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]

    subprocess.run(["acme", ROOT / "boot.asm"], cwd=work, check=True)
    subprocess.run(
        ["acme", "-f", "plain", "-o", "levels.bin", ROOT / "levels.asm"],
        cwd=work, check=True,
    )
    module = work / "ld.prg"
    module.write_bytes(b"\x00\xd1" + (work / "levels.bin").read_bytes())

    target = work / "goonies.d80"
    subprocess.run(["c1541", "-format", "the goonies,g0", "d80", target], check=True)
    subprocess.run(["c1541", target, "-write", "goonies.prg", "goonies"], cwd=work, check=True)
    image = bytearray(target.read_bytes())
    directory = offset(39, 1, sectors_d80)
    assert image[directory:directory + 3] == b"\x00\xff\x82"
    border = b"-" * 16
    for i, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", border), 1):
        entry = directory + i * 32 + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    target.write_bytes(image)

    command = ["c1541", target, "-write", module, "ld"]
    index = read_sector(18, 16)
    for position in range(0, len(index), 4):
        name_bytes = index[position:position + 2]
        if name_bytes == b"\x00\x00":
            break
        name = name_bytes.decode("ascii").lower()
        track, sector = index[position + 2:position + 4]
        contents = bytearray()
        while track:
            block = read_sector(track, sector)
            track, sector = block[:2]
            # Csory's loader copies all 254 bytes, including the last sector.
            contents.extend(block[2:])
        if name == "go":
            # The outer unpacker enters the inner unpacker through a hook.
            entry = 0x7bc7 - 0x0fff
            assert contents[entry:entry + 3] == bytes.fromhex("4c 0d 10")
            contents[entry + 1:entry + 3] = b"\x00\x07"
        asset = work / f"{name}.prg"
        asset.write_bytes(b"\x00\x10" + contents)
        command.extend(("-write", str(asset), name))
    subprocess.run(command, cwd=work, check=True)
    output.write_bytes(target.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent / "goonies.d80")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.source, args.output, Path(directory))
