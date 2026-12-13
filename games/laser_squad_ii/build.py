#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from d80_save import reserve
from battle_chess.build import offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "b1d56bea2dffe5fbf354ab78639cfe50de0ec6cecf87d1dbd0d73b6714a6a7c3"

MISSIONS = (("1", 19, 0), ("2", 23, 1), ("3", 17, 0), ("5", 10, 1), ("6", 27, 2))

source = ROOT / 'laser_squad_ii.d64'


def prepare():
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the original Laser Squad II disk {source}")
    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]
    capture = (work / "startup.bin").read_bytes()
    assert len(capture) == 0xfbc0
    startup = bytearray(0xfd00)
    startup[0x0300:] = capture[0x100:-0xc0]
    loader = (work / "load.bin").read_bytes()
    startup[0x0700:0x0700 + len(loader)] = loader
    assert startup[0x0625:0x0628] == b"\x20\xd5\xff"
    startup[0x0625:0x0628] = b"\x20\x00\x07"
    assert startup[0x046d:0x046f] == b"\xa9\x10"
    # Load S through the existing ROM wrapper instead of calling KERNAL SAVE.
    assert startup[0x0480:0x0483] == bytes.fromhex("202d06")
    startup[0x0465] = 1  # Secondary address 1, use the PRG load address.
    startup[0x046a:0x046d] = bytes.fromhex("7c a0 04")
    startup[0x046e] = 1
    # LDA #0, JSR $0621, BCS $0483, JMP $2000, then the filename S.
    startup[0x0472:0x047d] = bytes.fromhex("a900 202106 b00a 4c0020 53")
    (work / "startup-zp.bin").write_bytes(capture[:0x100])
    (work / "startup-low.bin").write_bytes(startup[0x0300:0x1000])
    (work / "startup-core.bin").write_bytes(b"\x00\x10" + startup[0x1000:])
    (work / "startup-high.bin").write_bytes(capture[-0xc0:])
    (work / "cpu-state.asm").write_bytes((ROOT / "cpu-state.asm").read_bytes())
    for name, track, sector in MISSIONS:
        contents = bytearray()
        while track:
            block = read_sector(track, sector)
            track, sector = block[:2]
            contents.extend(block[2:] if track else block[2:sector + 1])
        path = work / f"{name}.prg"
        path.write_bytes(contents)


def finish():
    target = work / "laser-squad-ii.d80"
    image = bytearray(target.read_bytes())
    directory = offset(39, 1, sectors_d80)
    second = directory + 256
    third = second + 256
    assert image[directory:directory + 2] == b"\x00\xff"
    entries = [
        bytes(image[directory + slot * 32 + 2:directory + slot * 32 + 32])
        for slot in range(8)
        if image[directory + slot * 32 + 2] == 0x82
    ]
    assert len(entries) == 8
    image[directory + 32:third + 256] = bytes(third + 256 - directory - 32)
    image[directory:directory + 2] = bytes((39, 2))
    image[second:second + 2] = bytes((39, 3))
    image[third:third + 2] = b"\x00\xff"
    for index, entry in enumerate(entries[1:]):
        start = second + index * 32 + 2
        image[start:start + 30] = entry
    for slot in range(7):
        reserve(image, directory + 34 + slot * 32, slot, 80)
    bam = offset(38, 0, sectors_d80) + 6 + 38 * 5
    extra_directory_sectors = (1 << 2) | (1 << 3)
    assert image[bam + 1] & extra_directory_sectors == extra_directory_sectors
    image[bam] -= 2
    image[bam + 1] &= ~extra_directory_sectors
    border = b"-" * 16
    for i, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", border)):
        entry = third + i * 32 + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    target.write_bytes(image)


if __name__ == "__main__":
    actions = {'prepare': prepare, 'finish': finish}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
