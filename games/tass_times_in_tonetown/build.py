#!/usr/bin/env python3
"""Build Tass Times in Tonetown for TCBM2SD (save/restore validation pending)."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d64, sectors_d80, add_d80_credit

HASHES = (
    '118199ede1572bd5eefa9e3210434ee429a00844ae58d4b3c4dd39ed757dae37',
    'a63b3763f5a4b41f6756188534727465284711ab50b7e70a3d8bc344869317c5',
)


def build(sources, output, work):
    sides = [p.read_bytes() for p in sources]
    for path, data, digest in zip(sources, sides, HASHES):
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'Unexpected source image: {path}')

    def sector(track, number):
        start = offset(track, number, sectors_d64)
        return sides[0][start:start + 256]

    directory = sector(18, 1)
    track, number = directory[3:5]
    boot = bytearray()
    while track:
        data = sector(track, number)
        track, number = data[:2]
        boot.extend(data[2:] if track else data[2:number + 1])
    assert len(boot) == 3383 and boot[:2] == b'\x65\x02'
    subprocess.run(['acme', '-l', 'io.labels', ROOT / 'io.asm'], cwd=work, check=True)
    labels = {key: int(value, 16) for key, value in re.findall(
        r'^\s*(\w+)\s*=\s*\$([0-9a-f]+)',
        (work / 'io.labels').read_text(), re.M | re.I)}
    driver = (work / 'tass-io.bin').read_bytes()
    start = 0xc7 + 0xb6
    assert start + len(driver) <= 0xc7 + 0x1e0
    boot[start:start + len(driver)] = driver
    boot[0xc7 + 5] = 0
    assert boot[0xc87:0xc8a] == bytes.fromhex('20a9ed')
    boot[0xc87:0xc8a] = bytes.fromhex('38eaea')
    assert boot[0xbbd:0xbc0] == bytes.fromhex('209ac7')
    boot[0xbbe:0xbc0] = labels['switch_side'].to_bytes(2, 'little')
    assert len(boot) == 3383
    (work / 'tass.prg').write_bytes(boot)

    target = work / 'tass.d80'
    subprocess.run(['c1541', '-format', 'tass times,tt', 'd80', target], check=True)
    image = bytearray(target.read_bytes())
    for native, track_offset in zip(sides, (0, 39)):
        for track in range(1, 36):
            target_track = track + track_offset
            group, index = divmod(target_track - 1, 50)
            bam = offset(38, group * 3, sectors_d80) + 6 + 5 * index
            for number in range(sectors_d64(track)):
                dest = offset(target_track, number, sectors_d80)
                src = offset(track, number, sectors_d64)
                image[dest:dest + 256] = native[src:src + 256]
                image[bam] -= 1
                image[bam + 1 + number // 8] &= ~(1 << (number % 8))
    target.write_bytes(image)
    subprocess.run(['c1541', target, '-write', work / 'tass.prg', 'tass times'], check=True)
    final = bytearray(target.read_bytes())
    add_d80_credit(final)
    for track_offset in (0, 39):
        for track in range(1, 36):
            start = offset(track + track_offset, 0, sectors_d80)
            size = sectors_d64(track) * 256
            assert final[start:start + size] == image[start:start + size]
    output.write_bytes(final)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', type=Path, nargs=2)
    parser.add_argument('--output', type=Path, default=ROOT.parent / 'tass_times_in_tonetown.d80')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.sources, args.output, Path(directory))
