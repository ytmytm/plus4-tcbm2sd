#!/usr/bin/env python3
"""Append the patch credit as zero-block DEL entries on a Boot D64 or D82."""

import sys
from pathlib import Path

RULE = b"-" * 16
CREDIT = (RULE, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", RULE)
# Image size, directory track, sectors before the directory track.
LAYOUTS = {174848: (18, 17 * 21), 1066496: (39, 38 * 29)}


def add_credit(path):
    image = bytearray(path.read_bytes())
    directory_track, first_block = LAYOUTS[len(image)]
    track, sector = directory_track, 1
    while track:
        assert track == directory_track
        start = (first_block + sector) * 256
        track, sector = image[start:start + 2]

    slots = [entry for entry in range(start + 2, start + 256, 32)
             if image[entry:entry + 30] == bytes(30)]
    if directory_track == 18 and len(slots) == len(CREDIT) - 1:
        # Boot D64 already ends in a graphical rule. Use that line for the frame.
        rule = slots[0] - 32
        assert image[rule] == 0xc0
        assert image[rule + 3:rule + 19] == b"\xc0" * 15 + b"\xa0"
        image[rule + 3:rule + 19] = RULE
        credit = CREDIT[1:]
    else:
        credit = CREDIT
    assert len(slots) >= len(credit), "The last directory sector needs room for the framed credit"
    for entry, line in zip(slots, credit):
        image[entry] = 0x80  # Closed DEL, with no data blocks.
        image[entry + 3:entry + 19] = line.center(16, b" ")
    path.write_bytes(image)


if __name__ == "__main__":
    add_credit(Path(sys.argv[1]))
