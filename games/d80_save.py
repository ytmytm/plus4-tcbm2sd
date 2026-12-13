"""Reserve consecutive sectors for the U0 save writer on 29-sector tracks."""
from battle_chess.build import offset, sectors_d80


def reserve(image, entry, slot, blocks):
    bam = offset(38, 0, sectors_d80) + 6
    for i in range(slot * blocks, (slot + 1) * blocks):
        track, sector = divmod(i, 29)
        assert track < 37
        pos = bam + track * 5
        byte = pos + 1 + sector // 8
        mask = 1 << (sector % 8)
        assert image[byte] & mask
        image[byte] &= ~mask
        image[pos] -= 1
    # Keep the entry hidden until the writer has transferred the entire PRG.
    track, sector = divmod(slot * blocks, 29)
    assert image[entry] == 0
    image[entry + 1:entry + 3] = bytes((track + 1, sector))
    image[entry + 22:entry + 26] = b'U0SV'
    image[entry + 28] = blocks
