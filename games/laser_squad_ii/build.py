#!/usr/bin/env python3
"""Build a TCBM2SD D80 from the original Laser Squad II D64."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "b1d56bea2dffe5fbf354ab78639cfe50de0ec6cecf87d1dbd0d73b6714a6a7c3"
MISSIONS = (("1", 19, 0), ("2", 23, 1), ("3", 17, 0), ("5", 10, 1), ("6", 27, 2))


def build(source, output, work):
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the original Laser Squad II disk {source}")

    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]

    subprocess.run(
        ["exomizer", "raw", "-d", "-q", "-o", "startup.bin", ROOT / "startup.bin.exo"],
        cwd=work, check=True,
    )
    capture = (work / "startup.bin").read_bytes()
    assert len(capture) == 0xfbc0
    startup = bytearray(0xfd00)
    startup[0x0300:] = capture[0x100:-0xc0]
    subprocess.run(["acme", ROOT / "load.asm"], cwd=work, check=True)
    loader = (work / "load.bin").read_bytes()
    startup[0x0700:0x0700 + len(loader)] = loader
    assert startup[0x0625:0x0628] == b"\x20\xd5\xff"
    startup[0x0625:0x0628] = b"\x20\x00\x07"
    # LOAD selects saves by their one-character slot name on TCBM2SD.
    assert startup[0x046d:0x046f] == b"\xa9\x10"
    startup[0x046e] = 1
    (work / "startup-zp.bin").write_bytes(capture[:0x100])
    (work / "startup-low.bin").write_bytes(startup[0x0300:0x1000])
    (work / "startup-core.bin").write_bytes(b"\x00\x10" + startup[0x1000:])
    (work / "startup-high.bin").write_bytes(capture[-0xc0:])
    (work / "cpu-state.asm").write_bytes((ROOT / "cpu-state.asm").read_bytes())
    subprocess.run(["acme", ROOT / "boot.asm"], cwd=work, check=True)

    target = work / "laser-squad-ii.d80"
    subprocess.run(["c1541", "-format", "laser squad ii,ls", "d80", target], check=True)
    subprocess.run(["c1541", target, "-write", "laser-squad.prg", "laser squad ii"], cwd=work, check=True)
    command = ["c1541", target, "-write", "startup-core.bin", "b"]
    for name, track, sector in MISSIONS:
        contents = bytearray()
        while track:
            block = read_sector(track, sector)
            track, sector = block[:2]
            contents.extend(block[2:] if track else block[2:sector + 1])
        path = work / f"{name}.prg"
        path.write_bytes(contents)
        command.extend(("-write", str(path), name))
    subprocess.run(command, cwd=work, check=True)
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
    assert len(entries) == 7

    # Seven free directory slots before the credits accommodate all seven saves.
    image[directory + 32:third + 256] = bytes(third + 256 - directory - 32)
    image[directory:directory + 2] = bytes((39, 2))
    image[second:second + 2] = bytes((39, 3))
    image[third:third + 2] = b"\x00\xff"
    for index, entry in enumerate(entries[1:]):
        start = second + index * 32 + 2
        image[start:start + 30] = entry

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
    output.write_bytes(image)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent / "laser_squad_ii.d80")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.source, args.output, Path(directory))
