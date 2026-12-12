"""D80 directory layout shared by Gnome Ranger and Ingrid's Back."""
from battle_chess.build import offset, sectors_d80


def finish(image_path):
    image = bytearray(image_path.read_bytes())
    directory = []
    track, sector = 39, 1
    while track:
        start = offset(track, sector, sectors_d80)
        directory.append(start)
        track, sector = image[start:start + 2]

    entries = [image[pos:pos + 30] for start in directory
               for pos in range(start + 2, start + 256, 32) if image[pos]]
    assert len(entries) == 34 and all(entry[0] == 0x82 for entry in entries)
    bam = offset(38, 0, sectors_d80) + 6 + 38 * 5
    available = int.from_bytes(image[bam + 1:bam + 5], "little")
    free = [s for s in range(1, 29) if available & (1 << s)][:3]
    assert len(directory) == 5 and len(free) == 3
    for sector in free:
        last = directory[-1]
        image[last:last + 2] = bytes((39, sector))
        directory.append(offset(39, sector, sectors_d80))
        available &= ~(1 << sector)
    image[bam] -= len(free)
    image[bam + 1:bam + 5] = available.to_bytes(4, "little")

    # Keep slots 1 and 8 occupied around six save slots in each sector.
    # A Pi1551 save in slot 1 can clear the link to the next sector.
    # TCBM2SD loses alignment when skipping an empty slot 8.
    programs = iter(entries[24:])
    for start in directory[3:-1]:
        image[start + 2:start + 32] = next(programs)
        image[start + 32:start + 226] = bytes(194)
        image[start + 226:start + 256] = next(programs)

    last = directory[-1]
    image[last:last + 256] = bytes((0, 255)) + bytes(254)
    image[last + 2:last + 32] = next(programs)
    image[last + 34:last + 64] = next(programs)
    border = b"-" * 16
    for index, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY",
                                  b"YTM/ELYSIUM 2026", border), 2):
        entry = last + 32 * index + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    image_path.write_bytes(image)
