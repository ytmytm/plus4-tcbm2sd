#!/usr/bin/env python3
"""Verify the D82 through the same Pi1551 TCBM2SD backend as Dragon Wars."""

import re

from vice_fixture import boot, boot_and_restore, hit, read_trainer_symbols, reset_image, run_test
from build_d82 import TRACK_OFFSETS, d64_sectors, offset, source_disk


def verify(session, work, disk, boot_end):
    """Verify native disk selection and TCBM2SD reads and writes."""
    boot_and_restore(session, work, boot_end)
    trainer = read_trainer_symbols()
    enabled = session.memory(trainer["CodewheelEnabled"], 1)[0]

    def poke(address, values):
        session.command(f"> ${address:04x} " + bytes(values).hex(" "))

    def call(code, *failures):
        end = 0x300 + len(code)
        poke(0x300, bytes(code) + bytes([0x4c, end & 255, end >> 8]))
        assert hit(session, 0x300, end, *failures) == end

    def sector(track, index, data=None):
        poke(0xc99a, (track, index))
        poke(0x42, (2 if data is not None else 1,))
        poke(0x44, (0, 0x58))
        if data is not None:
            path = work / "sector.prg"
            path.write_bytes(b"\x00\x58" + data)
            session.command(f'load "{path}" 0')
        # SEI and enable RAM before calling the native T/S entry under BASIC ROM.
        call((0x78, 0x8d, 0x3f, 0xff, 0x20, 0x9c, 0xc9))
        if (track, index) == (9, 14):
            registers = session.command("r")
            row = re.search(r"^\.;[0-9a-f]{4}\s+.*", registers, re.M | re.I)[0]
            assert int(row.split()[3], 16) == 0, "Sector read must preserve Y"
        assert session.memory(0xc99a, 2) == bytes([track, index])
        return session.memory(0x5800, 256)

    for side in range(4):
        # Use the native disk request, including the ID check and file table load.
        call((0x78, 0xa9, side ^ 255, 0x20, 0xb9, 0x67), 0x67fb)
        original = source_disk(side).read_bytes()
        for track, index in ((1, 0), (1, 11), (3, 5), (9, 14), (18, 2), (35, 16)):
            start = (sum(d64_sectors(t) for t in range(1, track)) + index) * 256
            expected = bytearray(original[start:start + 256])
            if not enabled and (side, track, index) == (1, 9, 14):
                assert expected[0x51:0x54] == bytes.fromhex("203e06")
                assert expected[0xe3:0xe6] == bytes.fromhex("201a73")
                expected[0xe4:0xe6] = trainer["AnswerCodewheel"].to_bytes(2, "little")
            assert sector(track, index) == expected, (side, track, index)
    print("PASS: native disk selection and exact U0 reads on all four disks", flush=True)

    call((0x78, 0xa9, 1 ^ 255, 0x20, 0xb9, 0x67), 0x67fb)
    before = disk.read_bytes()
    track, index = 3, 5
    start = offset(TRACK_OFFSETS[1] + track, index)
    original = sector(track, index)
    for tail in range(0x81, 0x85):
        updated = bytes(value ^ 0x5a for value in original[:-1]) + bytes([tail])
        sector(track, index, updated)
        assert sector(track, index) == updated
        assert disk.read_bytes() == before[:start] + updated + before[start + 256:]
    sector(track, index, original)
    assert disk.read_bytes() == before
    print("PASS: U0 writes affect exactly one sector on Character disk", flush=True)


def verify_reset(session, work, disk, boot_end):
    """Make every byte in the 13 writable Character blocks differ from a fresh start."""
    expected = reset_image(disk.read_bytes())
    dirty = bytearray(expected)
    for track, sectors in ((67, (9, 2, 13, 6, 17, 10, 3, 14, 7)), (68, range(18))):
        for sector in sectors:
            if track == 68 and sector == 7:
                continue  # First sector of the next block ($118).
            start = offset(track, sector)
            dirty[start:start + 256] = bytes(b ^ 0xff for b in expected[start:start + 256])
    disk.write_bytes(dirty)
    boot(session, work, boot_end, reset=True)
    assert disk.read_bytes() == expected
    print("PASS: reset restored all 26 Character sectors and left the rest of the D82 intact")


if __name__ == "__main__":
    run_test(verify_reset, "reset")
    run_test(verify, "sectors")
