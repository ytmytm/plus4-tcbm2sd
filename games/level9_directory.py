"""D80 directory layout shared by Gnome Ranger and Ingrid's Back."""
from d80_save import reserve
from battle_chess.build import offset, sectors_d80


def patch_save(work):
    # level9_save.asm emits two GAMEA patches, the loader extension and
    # the part in GAMEC, in that order. GAMEA loads at $1001 with a PRG header.
    driver = (work / "save.bin").read_bytes()
    game = work / "0/gamea"
    code = bytearray(game.read_bytes())
    assert code[:2] == b"\x01\x10"
    # I0 ejects the image on TCBM2SD. Neither drive needs it before OPEN.
    assert code[0x3da:0x3dd] == bytes.fromhex("8a48a9")
    code[0x3da] = 0x60
    assert code[0x20d:0x210] == bytes.fromhex("207302")
    code[0x20d:0x210] = bytes.fromhex("4cda13")
    code[0x3db:0x3f4] = driver[:25]
    assert code[0x1e6:0x1ff] == bytes([0xea]) * 25
    code[0x1e6:0x1ff] = driver[25:50]
    game.write_bytes(code)
    helper = work / "0/gamec"
    data = helper.read_bytes()
    assert data[:2] == bytes.fromhex("e0f2") and len(data) == 1914
    assert data[0x699:0x772] == bytes([0x60]) * 217
    split = 50 + (0x07cf - 0x06a5)
    tail = driver[split:]
    helper.write_bytes(data[:0x699] + tail + data[0x699 + len(tail):])
    loader = (work / "named-load.bin").read_bytes()
    assert len(loader) == 0x06a5 - 0x0572
    return loader + driver[50:split]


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
    assert directory[3] == offset(39, 10, sectors_d80)
    for page, start in enumerate(directory[3:-1]):
        image[start + 2:start + 32] = next(programs)
        image[start + 32:start + 226] = bytes(194)
        image[start + 226:start + 256] = next(programs)
        for slot in range(6):
            reserve(image, start + 34 + slot * 32, page * 6 + slot, 9)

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
