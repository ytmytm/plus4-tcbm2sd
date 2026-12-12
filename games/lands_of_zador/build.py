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

SOURCE_SHA256 = "074263e74879398b57305d68055e579f8f6dc12bad2730cc93f951b479395ea8"


source = ROOT / 'zador.d64'


def prepare():
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the original Zador disk image {source}")
    decoded = (work / "boot-decoded.prg").read_bytes()
    assert decoded[:5] == bytes.fromhex("0d 10 4c 07 60")
    boot = bytearray((work / "boot").read_bytes())
    for address, original, patched in (
        (0x100d, b"\xa0\x39\x78", b"\x4c\x03\x46"),
        (0x45c1, b"\x4c\x0d\x10", b"\x4c\x00\x07"),
    ):
        index = address - 0x1001 + 2
        assert boot[index:index + 3] == original
        boot[index:index + 3] = patched
    (work / "zador.prg").write_bytes(boot + (work / "boot-hook.bin").read_bytes())


def credit():
    target = work / "zador.d80"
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
