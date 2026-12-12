#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d80, add_d80_credit

SOURCE_SHA256 = '2250594d9e5d8713b081f10ca5e3bd9c321bcf9ba6817d0657006eee069de9a1'

source = ROOT / 'myth_working.d64'


def prepare():
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f'Unexpected Myth working V6.4/C disk: {source}')
    ram = bytearray((work / 'startup.bin').read_bytes())
    assert len(ram) == 65536
    driver = (work / 'myth-load.bin').read_bytes()
    for address in (0x0578, 0x1081):
        ram[address:address + len(driver)] = driver
    for name, contents in (
        ('myth-zp.bin', ram[:256]), ('myth-low.bin', ram[0x300:0x1000]),
        ('myth-high.bin', ram[0xff40:]),
        ('myth-core.prg', b'\x00\x10' + ram[0x1000:0xfd00]),
    ):
        (work / name).write_bytes(contents)


def credit():
    target = work / "myth.d80"
    image = bytearray(target.read_bytes())
    add_d80_credit(image)
    target.write_bytes(image)


if __name__ == "__main__":
    actions = {'prepare': prepare, 'credit': credit}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
