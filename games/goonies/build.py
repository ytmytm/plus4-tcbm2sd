#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "81265edeaf43e26705f21c18cfce82aec5eaf184c5c7473a07fdc0eb5cee70ec"

source = ROOT / 'goonies_1551.d64'


def prepare():
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the Csory 1551 disk image {source}")
    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]
    module = work / "ld.prg"
    module.write_bytes(b"\x00\xd1" + (work / "levels.bin").read_bytes())
    files = [("ld.prg", "ld")]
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
        files.append((asset.name, name))
    (work / "files.txt").write_text("".join(f"{path}\t{name}\n" for path, name in files))


def credit():
    target = work / "goonies.d80"
    image = bytearray(target.read_bytes())
    directory = offset(39, 1, sectors_d80)
    assert image[directory:directory + 3] == b"\x00\xff\x82"
    border = b"-" * 16
    for i, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", border), 1):
        entry = directory + i * 32 + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    target.write_bytes(image)


if __name__ == "__main__":
    actions = {'prepare': prepare, 'credit': credit}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
