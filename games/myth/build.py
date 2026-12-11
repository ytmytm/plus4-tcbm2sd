#!/usr/bin/env python3
"""Build the working V6.4/C Myth preview for TCBM2SD (work in progress)."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d80, add_d80_credit

SOURCE_SHA256 = '2250594d9e5d8713b081f10ca5e3bd9c321bcf9ba6817d0657006eee069de9a1'


def build(source, output, work):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f'Unexpected Myth working V6.4/C disk: {source}')
    subprocess.run(['exomizer', 'raw', '-d', '-q', '-o', work / 'startup.bin',
                    ROOT / 'startup.bin.exo'], check=True)
    ram = bytearray((work / 'startup.bin').read_bytes())
    assert len(ram) == 65536
    subprocess.run(['acme', ROOT / 'load.asm'], cwd=work, check=True)
    driver = (work / 'myth-load.bin').read_bytes()
    for address in (0x0578, 0x1081):
        ram[address:address + len(driver)] = driver
    for name, contents in (
        ('myth-zp.bin', ram[:256]), ('myth-low.bin', ram[0x300:0x1000]),
        ('myth-high.bin', ram[0xff40:]),
        ('myth-core.prg', b'\x00\x10' + ram[0x1000:0xfd00]),
    ):
        (work / name).write_bytes(contents)
    subprocess.run(['acme', ROOT / 'boot.asm'], cwd=work, check=True)
    subprocess.run(['exomizer', 'sfx', '0x100d', '-t4', '-q', '-o',
                    work / 'myth.prg', work / 'myth-start.prg'], check=True)
    target = work / 'myth.d80'
    subprocess.run(['c1541', '-format', 'myth,my', 'd80', target], check=True)
    subprocess.run(['c1541', target, '-write', work / 'myth.prg', 'myth'], check=True)
    image = bytearray(target.read_bytes())
    add_d80_credit(image)
    target.write_bytes(image)
    subprocess.run(['c1541', target, '-write', work / 'myth-core.prg', 'core'], check=True)
    extracted = work / 'original'
    extracted.mkdir()
    subprocess.run(['c1541', source.resolve(), '-extract'], cwd=extracted, check=True)
    for name in ('0.', '1.', '2', 'gameinit', 'b0-c0'):
        subprocess.run(['c1541', target, '-write', extracted / name, name], check=True)
    output.write_bytes(target.read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT.parent / 'myth.d80')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.source, args.output, Path(directory))
