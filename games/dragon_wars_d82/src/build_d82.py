#!/usr/bin/env python3
"""Pack five native ProDOS sides and the intro executable into one D82."""
from pathlib import Path
import subprocess
from ending import apply_ending
from paragraphs import paragraph_data

ROOT = Path(__file__).resolve().parent


def d64_sectors(track):
    return 21 if track < 18 else 19 if track < 25 else 18 if track < 31 else 17


def d82_sectors(track):
    track = (track - 1) % 77 + 1
    return 29 if track < 40 else 27 if track < 54 else 25 if track < 65 else 23


def offset(track, sector, geometry=d82_sectors):
    assert 0 <= sector < geometry(track)
    return (sum(geometry(t) for t in range(1, track)) + sector) * 256


def native_sectors():
    # The original converter skips track 18, then uses it backwards at the end.
    return [(t, s) for t in range(1, 36) if t != 18
            for s in range(d64_sectors(t))] + [(18, s) for s in range(18, -1, -1)]


def payload_sectors(count=5 * 683):
    return [(t, s) for t in range(1, 155) if t not in (38, 39)
            for s in range(d82_sectors(t))][:count]


def bam_entry(track):
    group, index = divmod(track - 1, 50)
    return offset(38, group * 3) + 6 + index * 5


def native_side(side):
    disk = (ROOT / f'dragon_wars_{side + 1}.d64').read_bytes()
    assert len(disk) == 174848
    blocks = bytearray()
    for t, s in native_sectors():
        src = offset(t, s, d64_sectors)
        blocks.extend(disk[src:src+256])
    if side == 0:
        apply_ending(blocks, (ROOT / 'ending.bin').read_bytes())
    return blocks


def build():
    target = ROOT / 'dragon_wars.d82'
    subprocess.run(['c1541', '-format', 'dragon wars,dw', 'd82', str(target)], check=True)
    image = bytearray(target.read_bytes())
    destinations = payload_sectors()
    for side in range(5):
        source = native_side(side)
        for block in range(683):
            dst_track, dst_sector = destinations[side * 683 + block]
            src = block * 256
            dst = offset(dst_track, dst_sector)
            image[dst:dst + 256] = source[src:src + 256]
    paragraphs = paragraph_data(ROOT)
    count = len(paragraphs) // 256
    allocated = payload_sectors(5 * 683 + count)
    assert len(allocated) == 5 * 683 + count
    for page, ts in enumerate(allocated[5 * 683:]):
        dst = offset(*ts)
        image[dst:dst+256] = paragraphs[page*256:(page+1)*256]
    for dst_track, dst_sector in allocated:
        entry = bam_entry(dst_track)
        byte = entry + 1 + dst_sector // 8
        bit = 1 << (dst_sector % 8)
        assert image[byte] & bit, 'overlapping allocation'
        image[byte] &= ~bit
        image[entry] -= 1
    target.write_bytes(image)
    for program, name in [('startup.prg','dragon wars'),
                          ('dragon_wars-d82-exo.prg','game'), ('editor.prg','edit')]:
        subprocess.run(['c1541', '-attach', str(target), '-write',
                        str(ROOT / program), name], check=True)
    subprocess.run(['c1541', '-attach', str(target), '-list'], check=True)
    # Check every byte after DOS has allocated the executable.
    packed = target.read_bytes()
    assert len(packed) == 1066496
    for side in range(5):
        source = native_side(side)
        for block in range(683):
            src = block * 256
            dst = offset(*destinations[side * 683 + block])
            assert packed[dst:dst + 256] == source[src:src + 256]
    assert b''.join(packed[offset(*ts):offset(*ts)+256] for ts in allocated[3415:]) == paragraphs
    print('Verified all 3415 native sectors after adding the boot file.')


if __name__ == '__main__':
    build()
