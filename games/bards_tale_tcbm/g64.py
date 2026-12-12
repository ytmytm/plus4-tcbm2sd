"""Recover the sector payloads from the protected Bard's Tale I side B."""
import re
from functools import reduce
from operator import xor

GCR = {f"{code:05b}": nibble for nibble, code in enumerate(
    (10, 11, 18, 19, 14, 15, 22, 23, 9, 25, 26, 27, 13, 29, 30, 21)
)}


def decode(bits, size):
    try:
        return bytes(
            (GCR[bits[i:i + 5]] << 4) | GCR[bits[i + 5:i + 10]]
            for i in range(0, size * 10, 10)
        )
    except KeyError:
        return b""


def sector_number(header, track, sectors):
    if len(header) != 8:
        return None
    mark, checksum, sector, header_track, id2, id1 = header[:6]
    if (mark == 8 and header_track == track and 0 <= sector < sectors
            and checksum == sector ^ track ^ id2 ^ id1):
        return sector
    if 3 <= track < 30 and track != 18:
        # The original drive code compares a custom four-byte GCR header
        # on odd sectors. The final header byte contains sector XOR $1f.
        sector = header_track ^ 0x1f
        if sector < sectors and sector & 1 and header[:4] == bytes((
            sector ^ 0x19, 0x19, header_track ^ track ^ 0x50, header_track,
        )):
            return sector
    return None


def recover_side(image, geometry, data_bits=None):
    if image[:9] != b"GCR-1541\0" or image[9] < 2 * len(geometry) - 1:
        raise ValueError("Expected the protected Bard's Tale I side B G64")
    result = bytearray()
    for track, sectors in enumerate(geometry, start=1):
        entry = 12 + 8 * (track - 1)
        offset = int.from_bytes(image[entry:entry + 4], "little")
        length = int.from_bytes(image[offset:offset + 2], "little")
        bits = "".join(f"{byte:08b}" for byte in image[offset + 2:offset + 2 + length])
        # Include the sync and block spanning the physical track boundary.
        wrapped = bits + bits
        blocks = [m.end() for m in re.finditer(r"1{10,}(?=0)", wrapped)]
        found = {}
        for index, start in enumerate(blocks):
            if start >= len(bits):
                break
            header = decode(wrapped[start:start + 80], 8)
            sector = sector_number(header, track, sectors)
            if sector is None:
                continue
            next_start = blocks[index + 1]
            data = decode(wrapped[next_start:next_start + 2580], 258)
            if len(data) != 258 or data[0] != 7 or reduce(xor, data[1:258]):
                raise ValueError(f"Bad GCR data block at {track}/{sector}")
            if sector in found and found[sector] != data[1:257]:
                raise ValueError(f"Conflicting GCR data blocks at {track}/{sector}")
            if data_bits is not None:
                data_bits[track, sector] = (offset + 2) * 8 + next_start % len(bits)
            found[sector] = data[1:257]
        missing = sorted(set(range(sectors)) - found.keys())
        if missing:
            raise ValueError(f"Missing GCR sectors on track {track}: {missing}")
        for sector in range(sectors):
            result.extend(found[sector])
    return bytes(result)
