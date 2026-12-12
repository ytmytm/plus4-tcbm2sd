#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d80

HASHES = ('36030bb32ff05ac450e438f2dad83b1eeb1fa0c7ba201a84e678cdec74d263a0', '0d0efa4c98f9fd1444699a53696a7fcee96709865d342a55ecc298bda218826a')

sources = [ROOT / name for name in ('ingrids_back_1.d64', 'ingrids_back_2.d64')]


def prepare():
    for path, digest in zip(sources, HASHES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected source disk: {path}")
    driver = (work / "named-load.bin").read_bytes()
    for name in ("loader", "intro"):
        raw = work / f"{name}-native.prg"
        data = bytearray(raw.read_bytes())
        address = 0x7572 if name == "loader" else 0x5572
        start = address - int.from_bytes(data[:2], "little") + 2
        assert data[start:start + 6] == bytes.fromhex("8593a9008590")
        data[start:start + len(driver)] = driver
        if name == "loader":
            start = 0x742f - 0x6000 + 2
            data[start:start + 3] = bytes((0x4c, 0x3a, 0x74))
            start = data.index(bytes.fromhex("4c1010"), 0x1402, 0x1502)
            data[start + 1] = 0x0d  # Modern Exomizer SYS entry.
        patched = work / f"{name}-patched.prg"
        patched.write_bytes(data)
    files = []
    names = {"loader", "intro"}
    for index in range(2):
        for path in sorted((work / str(index)).iterdir()):
            if path.name in ("loader", "intro"):
                continue
            if path.name in names:
                raise ValueError(f"Duplicate filename: {path.name}")
            names.add(path.name)
            files.append((str(path.relative_to(work)), path.name))
    (work / "files.txt").write_text("".join(f"{path}\t{name}\n" for path, name in files))


def finish():
    image_path = work / "game.d80"
    image = bytearray(image_path.read_bytes())
    track, sector = 39, 1
    while True:
        last = offset(track, sector, sectors_d80)
        track, sector = image[last:last + 2]
        if not track:
            break
    bam = offset(38, 0, sectors_d80) + 6 + 38 * 5
    available = int.from_bytes(image[bam + 1:bam + 5], "little")
    free = [s for s in range(1, 29) if available & (1 << s)][:3]
    assert len(free) == 3
    # Leave sixteen empty slots ahead of DEL art for ordinary KERNAL saves.
    for sector in free:
        image[last:last + 2] = bytes((39, sector))
        last = offset(39, sector, sectors_d80)
        image[last:last + 256] = bytes(256)
        available &= ~(1 << sector)
    image[last:last + 2] = bytes((0, 255))
    image[bam] -= 3
    image[bam + 1:bam + 5] = available.to_bytes(4, "little")
    border = b"-" * 16
    for index, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY",
                                  b"YTM/ELYSIUM 2026", border)):
        entry = last + 32 * index + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    image_path.write_bytes(image)


if __name__ == "__main__":
    actions = {'prepare': prepare, 'finish': finish}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
