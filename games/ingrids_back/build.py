#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from level9_directory import finish

HASHES = ('36030bb32ff05ac450e438f2dad83b1eeb1fa0c7ba201a84e678cdec74d263a0', '0d0efa4c98f9fd1444699a53696a7fcee96709865d342a55ecc298bda218826a')

sources = [ROOT / name for name in ('ingrids_back_1.d64', 'ingrids_back_2.d64')]


def unpack(name, base, marker, size):
    # The original depacker at $100d reads the RLE stream starting at $1093.
    packed = iter((work / "0" / name).read_bytes()[0x94:])
    data = bytearray(base.to_bytes(2, "little"))
    for value in packed:
        if value == marker:
            count = next(packed)
            if count:
                data.extend(bytes([next(packed)]) * count)
                continue
        data.append(value)
    assert len(data) == size + 2
    return data


def prepare():
    for path, digest in zip(sources, HASHES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected source disk: {path}")
    driver = (work / "named-load.bin").read_bytes()
    for name, base, marker, size, address in (
        ("loader", 0x5000, 0xdd, 0x27cf, 0x7572),
        ("intro", 0x1000, 0xb3, 0xc000, 0x5572),
    ):
        data = unpack(name, base, marker, size)
        start = address - base + 2
        assert data[start:start + 6] == bytes.fromhex("8593a9008590")
        data[start:start + len(driver)] = driver
        if name == "loader":
            # Skip both fades and the old 1551 question. Install our vector directly.
            start = 0x7429 - base + 2
            assert data[start:start + 3] == bytes.fromhex("200073")
            data[start:start + 3] = bytes.fromhex("4c3a74")
            start = 0x7444 - base + 2
            assert data[start:start + 3] == bytes.fromhex("201d73")
            data[start:start + 3] = bytes.fromhex("4c4774")
            start = data.index(bytes.fromhex("4c1010"), 0x2402, 0x2502)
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


if __name__ == "__main__":
    actions = {'prepare': prepare, 'finish': lambda: finish(work / 'game.d80')}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
