#!/usr/bin/env python3
"""Package Bard I with the original loader and both Mangar's Tower fixes."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build import D64, fix_mangar, offset
from g64 import GCR, recover_side

ENCODE = {value: bits for bits, value in GCR.items()}


def write_gcr_byte(image, bit, value):
    for i, digit in enumerate(ENCODE[value >> 4] + ENCODE[value & 15]):
        pos, shift = divmod(bit + i, 8)
        mask = 0x80 >> shift
        if digit == "1":
            image[pos] |= mask
        else:
            image[pos] &= ~mask


def repair(image):
    locations = {}
    original = recover_side(image, D64, locations)
    corrected = bytearray(original)
    fix_mangar(corrected)
    result = bytearray(image)
    for track, sector, index in ((14, 14, 0x63), (15, 3, 0x2a)):
        start = offset(D64, track, sector)
        block = locations[track, sector]
        # The 2025 G64 has both blocks wholly inside their respective tracks.
        # Byte 0 is the data mark, bytes 1..256 the payload, byte 257 the XOR.
        write_gcr_byte(result, block + 10 * (1 + index), corrected[start + index])
        checksum = 0
        for value in corrected[start:start + 256]:
            checksum ^= value
        write_gcr_byte(result, block + 10 * 257, checksum)
    if recover_side(result, D64) != corrected:
        raise ValueError("Unexpected sector changes in repaired G64")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = {name: (args.source_directory / name).read_bytes()
             for name in ("bards_tale_a.d64", "bards_tale_b.g64")}
    if [sha256(data).hexdigest() for data in files.values()] != [
        "8fd4f5e3940182bb5b6be4f0f8321a777e9dfb0c1d24a36d14e89dca11791feb",
        "edad311e91764788cc21efd7418979b2dc84d9fc4390d7d306d0bc3a78992093",
    ]:
        parser.error("Expected the two images from the 2025 bards_tale(fixed).zip")
    files["bards_tale_b.g64"] = repair(files["bards_tale_b.g64"])
    files["SHA256SUMS.txt"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items()).encode()
    files["REPAIR.txt"] = b"""The Bard's Tale I for Commodore Plus/4 - Mangar's Tower fixes
YTM/Elysium 2026

Boot side A (D64) unchanged. Use a writable copy of side B (G64) for
characters. Keep the G64 format to preserve the protected sector headers.
The original loader and Make Disk utility are intact.

Changes to the 2025 recovery, bards_tale_b.g64 (source SHA-256)
edad311e91764788cc21efd7418979b2dc84d9fc4390d7d306d0bc3a78992093

Level 3, sector 14/14 +$63: STA $FAC9 -> STA $06C9.
The correct seven-word answer reveals the stairs at N9 E3.
Level 5, sector 15/3 +$2A: STA $F954 -> STA $0554.
The three silver shapes open the gate north of N15 E10.

Only these two operand bytes and their GCR checksums changed.
All 683 sectors verified. Both events were played through on the TCBM2SD
edition. The original-loader edition has not had a full playthrough.
"""
    with ZipFile(args.output, "x") as archive:
        for name, data in files.items():
            entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)


if __name__ == "__main__":
    main()
