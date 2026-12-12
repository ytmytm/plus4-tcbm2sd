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

HASHES = ('c80c838704ecacdccc2c2317662e58c15606e27239f65f7db6ad642682bfa010', 'ae4cede342043156b3d7becfe60235a00f0005fc019d5dd99b04934baeaa05f8')

sources = [ROOT / name for name in ('gnome_ranger_1.d64', 'gnome_ranger_2.d64')]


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
            start = 0x740f - 0x6000 + 2
            data[start:start + 3] = bytes((0x4c, 0x1b, 0x74))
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


if __name__ == "__main__":
    actions = {'prepare': prepare, 'finish': lambda: finish(work / 'game.d80')}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
