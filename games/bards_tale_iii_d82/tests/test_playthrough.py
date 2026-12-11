#!/usr/bin/env python3
"""Replay the route from the supplied Hiroshima save to Rome in VICE."""

import json

from vice_fixture import boot_and_restore, hit, run_test

WORLD_INPUT = 0x9b2b
MAP_ENTRY = 0x9b00
PASSAGE = 0x7e05
MENU_INPUT = 0x8b76
HIROSHIMA = 0x4a
ROME = 0x4c
# The destinations are the native continuations after a roll with no encounter.
RANDOM_ENCOUNTERS = {0x9be6: 0x9bff, 0x9c06: 0x9c18, 0x9dbf: 0x9dc9}

# Native zero-based (north, east, facing) after each key.
ROUTE = (
    ("J", (7, 11, 0)),
    ("J", (7, 11, 3)),
    ("I", (7, 10, 3)),
    ("I", (7, 9, 3)),
    ("J", (7, 9, 2)),
    ("I", (6, 9, 2)),
    ("I", (5, 9, 2)),
    ("K", (4, 9, 2)),
    ("J", (4, 9, 1)),
    ("I", (4, 10, 1)),
    ("L", (4, 10, 2)),
    ("I", (3, 10, 2)),
)


def advance(session, checkpoint):
    entry = None
    while (stop := hit(session, entry, checkpoint, *RANDOM_ENCOUNTERS)) != checkpoint:
        # Keep the navigation fixture independent of randomly rolled
        # battles. Map scripts and their transitions still execute.
        entry = RANDOM_ENCOUNTERS[stop]


def verify_move(session, moves, key, region, position):
    actual_region = session.memory(0x03, 1)[0]
    actual_position = tuple(session.memory(0x09, 3))
    observed = dict(key=key, region=actual_region, position=actual_position)
    moves.write(json.dumps(observed) + "\n")
    moves.flush()
    assert (actual_region, actual_position) == (region, position), observed


def replay(session, work, disk, boot_end):
    """Check every move and cross the passage from Hiroshima into Rome."""
    before = disk.read_bytes()
    boot_and_restore(session, work, boot_end)
    hit(session, None, WORLD_INPUT)
    session.command(f'screenshot "{work / "hiroshima.png"}" 2')
    assert session.memory(0x03, 1) == bytes([HIROSHIMA])

    with (work / "moves.jsonl").open("w") as moves:
        for index, (key, position) in enumerate(ROUTE):
            # Supply one key through the game's pending-key byte, as with the
            # Dragon Wars replay. The native movement and map scripts run.
            session.command(f"> $b5 {ord(key) | 0x80:02x}")
            advance(session, PASSAGE if index == len(ROUTE) - 1 else WORLD_INPUT)
            verify_move(session, moves, key, HIROSHIMA, position)
        hit(session, None, MENU_INPUT)
        # This poll also runs while the prompt is drawing. Let the native
        # menu finish before supplying the same key code as the TED scanner.
        session.command("step 5000")
        session.command(f'screenshot "{work / "passage.png"}" 2')
        session.command("> $b5 f9")  # Y accepts the passage in the native menu.
        # The arrival tile offers its own passage before the world input loop.
        advance(session, MAP_ENTRY)
        verify_move(session, moves, "Y", ROME, (6, 2, 2))
    assert session.memory(0x1040, 5) == bytes.fromhex("d2 ef ed e5 ff")  # Rome
    session.command("step 5000")
    session.command(f'screenshot "{work / "rome.png"}" 2')
    assert disk.read_bytes() == before
    print("PASS: verified all moves from Hiroshima through the passage into Rome", flush=True)


if __name__ == "__main__":
    run_test(replay, "hiroshima")
