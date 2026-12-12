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

SOURCE_SHA256 = "fa7247718d3fd8c65ddd855fa4e86d2a9a0c528842576780c863044bf119866c"

source = ROOT / 'grand_prix_circuit_1551.d64'


def prepare():
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the Ceekay 1551 disk image {source}")
    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]
    startup_file = work / "startup.bin"
    capture = startup_file.read_bytes()
    if len(capture) != 0xfbc0:
        raise ValueError("Unexpected length for the initialized game")
    startup = bytearray(0xfd00)
    startup[0x0300:] = capture[0x100:-0xc0]
    loader = (work / "load.bin").read_bytes()
    assert startup[0x314:0x316] == b"\x40\x03"
    startup[0x314:0x316] = loader[:2]
    loader = loader[2:]
    # The race startup copies its disk driver from $f600 into page $06.
    for address in (0x064a, 0xf64a):
        startup[address:address + len(loader)] = loader
    (work / "startup-zp.bin").write_bytes(capture[:0x100])
    (work / "startup-low.bin").write_bytes(startup[0x0300:0x1000])
    (work / "startup-core.bin").write_bytes(b"\x00\x10" + startup[0x1000:])
    # The capture contains power-on RAM in the $ff40-$ff7f settings block.
    # Start with five practice laps and an empty driver name at $ff60.
    high = bytearray(capture[-0xc0:])
    high[:0x40] = bytes(0x40)
    high[1] = 5
    (work / "startup-high.bin").write_bytes(high)
    files = [("startup-core.bin", "b,s")]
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
            files.append((path.name, f"{name.lower()},s"))
        track, sector = directory_block[:2]
    (work / "files.txt").write_text("".join(f"{path}\t{name}\n" for path, name in files))


def credit():
    target = work / "grand-prix.d80"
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
