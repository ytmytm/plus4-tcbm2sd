#!/usr/bin/env python3
"""Replay the opening of Bard's Tale III from the Refugee Camp in VICE."""

import hashlib
import json
import subprocess

from vice_fixture import boot, hit, run_test
from test_playthrough import WORLD_INPUT, advance

MAP_ENTRY = 0x9b00
OUTDOOR_INPUT = 0x9b53
MENU_INPUT = 0x8b76
WILDERNESS = 0x1d
SKARA_BRAE = 0x1e
CATACOMBS = 0x4f
TUNNELS = 0x50
STAIRS_PROMPT = 0x7e10
KEY_CODES = {"Return": 0x8d, "Down": 0x95, "Left arrow": 0x9b, "Space": 0xa0}

# Position after processing each key, in (north, east, facing) order.
TO_SKARA_BRAE = (
    ("I", (10, 15, 2)), ("L", (10, 15, 3)), ("I", (10, 14, 3)),
    ("I", (10, 13, 3)), ("L", (10, 13, 0)), ("I", (11, 13, 0)),
    ("J", (11, 13, 3)), ("I", (11, 12, 3)), ("I", (11, 11, 3)),
    ("I", (11, 10, 3)), ("I", (11, 9, 3)), ("I", (11, 8, 3)),
    ("L", (11, 8, 0)), ("I", (12, 8, 0)), ("I", (13, 8, 0)),
    ("I", (14, 8, 0)), ("I", (15, 8, 0)), ("L", (15, 8, 1)),
    ("I", (15, 9, 1)),
)

TO_REVIEW_BOARD = (
    ("I", (10, 1, 1)), ("I", (10, 2, 1)), ("J", (10, 2, 0)),
    ("I", (11, 2, 0)), ("I", (12, 2, 0)), ("L", (12, 2, 1)),
    ("I", (12, 3, 1)), ("I", (12, 4, 1)), ("L", (12, 4, 2)),
    ("I", (11, 4, 2)), ("J", (11, 4, 1)), ("I", (11, 5, 1)),
    ("L", (11, 5, 2)), ("I", (10, 5, 2)), ("J", (10, 5, 1)),
    ("I", (10, 6, 1)), ("I", (10, 7, 1)), ("J", (10, 7, 0)),
    ("I", (11, 7, 0)), ("I", (12, 7, 0)), ("I", (13, 7, 0)),
    ("I", (14, 7, 0)), ("L", (14, 7, 1)), ("I", (14, 8, 1)),
    ("I", (14, 9, 1)), ("I", (14, 10, 1)), ("I", (14, 11, 1)),
    ("I", (14, 12, 1)), ("L", (14, 12, 2)), ("I", (13, 12, 2)),
    ("J", (13, 12, 1)), ("I", (13, 13, 1)), ("I", (13, 14, 1)),
    ("J", (13, 14, 0)), ("I", (14, 14, 0)), ("L", (14, 14, 1)),
    ("K", (14, 15, 1)),
)

TO_TEMPLE = (
    ("J", (14, 14, 2)), ("I", (13, 14, 2)), ("L", (13, 14, 3)),
    ("I", (13, 13, 3)), ("I", (13, 12, 3)), ("L", (13, 12, 0)),
    ("I", (14, 12, 0)), ("J", (14, 12, 3)), ("I", (14, 11, 3)),
    ("I", (14, 10, 3)), ("J", (14, 10, 2)), ("I", (13, 10, 2)),
    ("I", (12, 10, 2)), ("J", (12, 10, 1)), ("K", (12, 11, 1)),
)

CATACOMBS_DESCENT = (
    ("I", (0, 1, 1)), ("I", (0, 2, 1)), ("I", (0, 3, 1)),
    ("I", (0, 4, 1)), ("I", (0, 5, 1)), ("I", (0, 6, 1)),
    ("J", (0, 6, 0)), ("I", (1, 6, 0)), ("K", (2, 6, 0)),
    ("I", (3, 6, 0)), ("L", (3, 6, 1)), ("I", (3, 7, 1)),
    ("K", (3, 8, 1)), ("I", (3, 9, 1)), ("I", (3, 10, 1)),
    ("I", (3, 11, 1)), ("J", (3, 11, 0)), ("I", (4, 11, 0)),
    ("I", (5, 11, 0)), ("I", (6, 11, 0)), ("J", (6, 11, 3)),
    ("I", (6, 10, 3)), ("L", (6, 10, 0)), ("K", (7, 10, 0)),
    ("K", (8, 10, 0)), ("J", (8, 10, 3)), ("I", (8, 9, 3)),
    ("I", (8, 8, 3)), ("L", (8, 8, 0)), ("I", (9, 8, 0)),
    ("I", (10, 8, 0)), ("I", (11, 8, 0)), ("J", (11, 8, 3)),
    ("I", (11, 7, 3)), ("L", (11, 7, 0)), ("K", (12, 7, 0)),
    ("J", (12, 7, 3)), ("K", (12, 6, 3)), ("K", (12, 5, 3)),
    ("K", (12, 4, 3)), ("K", (12, 3, 3)), ("K", (12, 2, 3)),
)

TO_CHAOS_CLUE = (
    ("L", (0, 0, 0)), ("K", (1, 0, 0)), ("I", (2, 0, 0)),
    ("J", (2, 0, 3)), ("I", (2, 21, 3)), ("J", (2, 21, 2)),
    ("I", (1, 21, 2)), ("I", (0, 21, 2)), ("L", (0, 21, 3)),
    ("K", (0, 20, 3)),
)


class Recording:
    def __init__(self, session, work, trace):
        self.session = session
        self.work = work
        self.trace = trace
        self.frame = 0
        self.keys = []
        (work / "frames").mkdir()

    def key(self, key, *, menu=False):
        self.keys.append(key)
        code = KEY_CODES[key] if key in KEY_CODES else ord(key.lower() if menu else key.upper()) | 0x80
        self.session.command(f"> $b5 {code:02x}")

    def capture(self, label, expected=None, **details):
        ram = self.session.memory(0x03, 10)
        state = (ram[0], *ram[6:9])
        if expected is not None:
            assert state == expected, (label, self.keys, state, expected)
        frame = f"{self.frame:04d}.png"
        self.session.command(f'screenshot "{self.work / "frames" / frame}" 2')
        record = dict(label=label, keys=self.keys, region=state[0],
                      position=state[1:], frame=frame, **details)
        self.trace.write(json.dumps(record) + "\n")
        self.trace.flush()
        self.frame += 1
        self.keys = []


def outdoors(session, target=OUTDOOR_INPUT):
    entry = None
    while hit(session, entry, target, 0x9b39) != target:
        # Keep the route independent of random wilderness and city battles.
        entry = 0x9b40


def menu_key(session, recording, key, steps="12000"):
    recording.key(key, menu=True)
    session.command(f"step {steps}")


def form_party(session, recording):
    for index in range(6):
        menu_key(session, recording, "A")
        for _ in range(index):
            menu_key(session, recording, "Down", "5000")
        menu_key(session, recording, "Return")
        session.command("step 12000")
        recording.capture(f"member-{index + 1}", (WILDERNESS, 12, 15, 0))

    party = session.memory(0x3e00, 0x200) + session.memory(0xbf00, 0x100)
    names = [bytes(v & 0x7f for v in party[i:i + 16].split(b"\xff", 1)[0]).decode("ascii")
             for i in range(0, len(party), 0x80)]
    assert [name.casefold() for name in names] == [
        "magicus", "warrior", "shadow", "cugel", "morganna", "runeflinger",
    ], names
    return names


def walk(session, recording, region, route):
    for key, position in route:
        recording.key(key)
        outdoors(session)
        recording.capture("walk", (region, *position))


def opening(session, recording):
    walk(session, recording, WILDERNESS, TO_SKARA_BRAE)
    recording.key("K")
    outdoors(session)
    recording.capture("skara-brae", (SKARA_BRAE, 10, 0, 1))
    walk(session, recording, SKARA_BRAE, TO_REVIEW_BOARD[:-1])
    key, position = TO_REVIEW_BOARD[-1]
    recording.key(key)
    hit(session, None, 0xa800)
    session.command("step 15000")
    recording.capture("review-board", (SKARA_BRAE, *position))


def temple(session, recording):
    hit(session, None, MENU_INPUT)
    session.command("step 8000")
    board = (SKARA_BRAE, 14, 15, 1)
    recording.capture("review-dialogue", board)
    for page in range(1, 10):
        menu_key(session, recording, "Space", "16000")
        recording.capture(f"review-page-{page}", board)
    recording.key("E", menu=True)
    outdoors(session)
    recording.capture("review-exit", (SKARA_BRAE, 14, 14, 3))

    walk(session, recording, SKARA_BRAE, TO_TEMPLE[:-1])
    key, position = TO_TEMPLE[-1]
    temple_position = (SKARA_BRAE, *position)
    recording.key(key)
    hit(session, None, MAP_ENTRY)
    hit(session, None, MENU_INPUT)
    session.command("step 10000")
    recording.capture("temple", temple_position)

    hit(session, None, MENU_INPUT)
    recording.key("Y", menu=True)
    hit(session, None, 0x7e08)  # Return from the priest's yes/no prompt.
    hit(session, None, 0x7333)  # Poll for the next character in the password.
    recording.capture("password-prompt", temple_position)
    for key in "TARJAN":
        recording.key(key, menu=True)
        hit(session, None, 0x7333)
    assert session.memory(0x0200, 6) == bytes(c | 0x80 for c in b"TARJAN")
    recording.capture("password-typed", temple_position)
    recording.key("Return", menu=True)
    hit(session, None, 0x735f)
    hit(session, None, MENU_INPUT)
    session.command("step 8000")
    recording.capture("password-accepted", temple_position)

    hit(session, None, MENU_INPUT)
    recording.key("Space", menu=True)
    hit(session, None, MAP_ENTRY)
    assert bytes(c & 0x7f for c in session.memory(0x1040, 9)).lower() == b"catacombs"
    assert session.memory(0x6ad8, 1) == b"\x02"  # Dungeon A on the same D82.
    hit(session, None, MENU_INPUT)
    session.command("step 8000")
    recording.capture("catacombs", (CATACOMBS, 0, 0, 1), disk_side="Dungeon A")


def catacombs(session, recording):
    hit(session, None, MENU_INPUT)
    recording.key("N", menu=True)
    advance(session, WORLD_INPUT)
    recording.capture("catacombs-ready", (CATACOMBS, 0, 0, 1))

    for key, position in CATACOMBS_DESCENT[:-1]:
        recording.key(key)
        advance(session, WORLD_INPUT)
        recording.capture("catacombs-step", (CATACOMBS, *position))
    key, position = CATACOMBS_DESCENT[-1]
    recording.key(key)
    advance(session, STAIRS_PROMPT)
    hit(session, None, MENU_INPUT)
    session.command("step 8000")
    recording.capture("stairs-down", (CATACOMBS, *position))
    hit(session, None, MENU_INPUT)
    recording.key("Y", menu=True)
    hit(session, None, MAP_ENTRY)
    assert session.memory(0x0d, 1) == b"\x01"
    assert session.memory(0x6ad8, 1) == b"\x02"
    recording.capture("tunnels", (TUNNELS, 0, 0, 3))

    hit(session, None, STAIRS_PROMPT)
    hit(session, None, MENU_INPUT)
    session.command("step 8000")
    hit(session, None, MENU_INPUT)
    recording.key("N", menu=True)
    advance(session, WORLD_INPUT)
    recording.capture("tunnels-ready", (TUNNELS, 0, 0, 3))
    for key, position in TO_CHAOS_CLUE:
        recording.key(key)
        advance(session, WORLD_INPUT)
        recording.capture("tunnels-step", (TUNNELS, *position))
    session.command("step 5000")
    recording.capture("chaos-clue", (TUNNELS, 0, 20, 3))


def encode_movie(work):
    records = [json.loads(line) for line in (work / "recording.jsonl").read_text().splitlines()]
    timeline = work / "frames.ffconcat"
    with timeline.open("w") as playlist:
        playlist.write("ffconcat version 1.0\n")
        for record in records:
            duration = 0.33 if record["label"] == "walk" or record["label"].endswith("-step") else 2
            playlist.write(f"file frames/{record['frame']}\nduration {duration}\n")
        playlist.write(f"file frames/{records[-1]['frame']}\n")
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "concat",
                    "-i", str(timeline), "-vf", "scale=iw*2:ih*2:flags=neighbor,fps=12",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(work / "playthrough.mp4")],
                   check=True)


def campaign(session, work, disk, boot_end):
    """Record the original opening on a disposable disk."""
    clean_disk = disk.read_bytes()
    boot(session, work, boot_end)
    hit(session, None, MENU_INPUT)
    session.command("step 5000")

    with (work / "recording.jsonl").open("w") as trace:
        recording = Recording(session, work, trace)
        recording.capture("restore-prompt", image_sha256=hashlib.sha256(clean_disk).hexdigest())
        recording.key("N", menu=True)
        hit(session, None, MAP_ENTRY)
        hit(session, None, MENU_INPUT)
        session.command("step 12000")
        recording.capture("refugee-camp", (WILDERNESS, 12, 15, 0))
        names = form_party(session, recording)
        menu_key(session, recording, "Left arrow")
        recording.key("E", menu=True)
        outdoors(session)
        recording.capture("wilderness", (WILDERNESS, 11, 15, 2), party=names)
        opening(session, recording)
        temple(session, recording)
        catacombs(session, recording)

    assert disk.read_bytes() == clean_disk
    encode_movie(work)
    print("PASS: verified the recorded opening from a cold boot", flush=True)


if __name__ == "__main__":
    run_test(campaign, "campaign")
