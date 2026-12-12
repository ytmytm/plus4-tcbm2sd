#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "fa7247718d3fd8c65ddd855fa4e86d2a9a0c528842576780c863044bf119866c"

source = ROOT / 'grand_prix_circuit_1551.d64'


def prepare():
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the Ceekay 1551 disk image {source}")
    def read_sector(track, sector):
        start = offset(track, sector, sectors_d64)
        return native[start:start + 256]
    startup_file = work / "startup.bin"
    capture = startup_file.read_bytes()
    if len(capture) != 0xfbc0:
        raise ValueError("Unexpected length for the initialized game")
    startup = bytearray(0xfd00)
    startup[0x0300:] = capture[0x100:-0xc0]
    loader = (work / "load.bin").read_bytes()
    assert startup[0x314:0x316] == b"\x40\x03"
    startup[0x314:0x316] = loader[:2]
    loader = loader[2:]
    # The race startup copies its disk driver from $f600 into page $06.
    for address in (0x064a, 0xf64a):
        startup[address:address + len(loader)] = loader
    (work / "startup-zp.bin").write_bytes(capture[:0x100])
    (work / "startup-low.bin").write_bytes(startup[0x0300:0x1000])
    (work / "startup-core.bin").write_bytes(b"\x00\x10" + startup[0x1000:])
    # The capture contains power-on RAM in the $ff40-$ff7f settings block.
    # Start with five practice laps and an empty driver name at $ff60.
    high = bytearray(capture[-0xc0:])
    high[:0x40] = bytes(0x40)
    high[1] = 5
    (work / "startup-high.bin").write_bytes(high)
    files = [("startup-core.bin", "b")]
    track, sector = 18, 1
    while track:
        directory_block = read_sector(track, sector)
        for i in range(2, 256, 32):
            if directory_block[i] & 7 != 1:
                continue
            name = chr(directory_block[i + 3])
            assert directory_block[i + 4:i + 19] == b"\xa0" * 15
            file_track, file_sector = directory_block[i + 1:i + 3]
            contents = bytearray()
            while file_track:
                block = read_sector(file_track, file_sector)
                file_track, file_sector = block[:2]
                contents.extend(block[2:] if file_track else block[2:file_sector + 1])
            assert name != "B"  # Reserved for the unpacked startup data.
            path = work / name.lower()
            if name == "K":
                # Literal operand of LDA #3 at $aa40 after unpacking. The race
                # loads tracks and results via ROM SETNAM, bypassing load.asm.
                assert contents[0x61f2:0x61f8] == bytes.fromhex("03 82 c8 08 20 bd")
                contents[0x61f2] = 1
            path.write_bytes(contents)
            if name != "I":  # Add results after locating its score sectors.
                files.append((path.name, name.lower()))
        track, sector = directory_block[:2]
    (work / "files.txt").write_text("".join(f"{path}\t{name}\n" for path, name in files))


def records():
    image = (work / "grand-prix.d80").read_bytes()
    locations = {}
    track, sector = 39, 1
    while track:
        start = offset(track, sector, sectors_d80)
        block = image[start:start + 256]
        track, sector = block[:2]
        for i in range(2, 256, 32):
            if block[i] == 0x82:
                locations[block[i + 3]] = block[i + 1:i + 3]
    slots = [locations[name] for name in b"ACQXVNDMR"]
    for t, s in slots:
        start = offset(t, s, sectors_d80)
        assert image[start:start + 4] == bytes.fromhex("00 fb 00 fa")
    (work / "records.bin").write_bytes(b"".join(map(bytes, zip(*slots))))


def results():
    # The race decrypts $c00c..$e90b. Only the header needs edits,
    # and the extension after the original stream is outside that range.
    data = bytearray((work / "i").read_bytes())
    assert len(data) == 0xe91d - 0xc020 + 2
    for value in (work / "results.bin").read_bytes():
        data.append(value)
        if value in (0xbf, 0xcf):  # Escape literal RLE markers.
            data.append(0)
    end = 0xc020 + len(data) - 2
    for address, old, new in ((0xc021, 0x1d, end & 255), (0xc025, 0xe9, end >> 8),
                              (0xc0fb, 0x00, 0xf5), (0xc0fc, 0xb0, 0xf9)):
        i = address - 0xc020 + 2
        y = address - 0xc00c
        assert data[i] == ((old + y) ^ (y + 1)) & 255
        data[i] = ((new + y) ^ (y + 1)) & 255
    (work / "i-patched").write_bytes(data)


def credit():
    target = work / "grand-prix.d80"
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
    actions = {'prepare': prepare, 'credit': credit, 'records': records, 'results': results}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
