#!/usr/bin/env python3
"""Verify Spy Collection through the production Pi1551 TCBM2SD backend in VICE."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
GAMES = (
    ("Spy vs Spy", 19, 0, 31071, "e0100ba00c20127636f419529ca2e3f546a38ebf7d3b8b02dffbd9814bbf1532"),
    ("Arctic Antics", 50, 0, 54528, "ce3df7e10c6ef6c9c793b1e5cd08936b8420240946ea6ff7b9351f02bb4d11f0"),
    ("The Island Caper", 25, 1, 34929, "007ca4539cc9e4a612dd5d1c82349f6dbf451f38ab8e4557d93b02fc5709f973"),
)



def check(args, work, choice):
    sys.path.insert(0, str(args.pi1551 / "tools"))
    from vice_session import Session

    card = work / "card"
    card.mkdir(parents=True)
    disk = card / "GAME.D80"
    shutil.copyfile(args.image, disk)
    before = disk.read_bytes()
    boot = work / "boot.prg"
    subprocess.run(
        ["acme", "-f", "cbm", "-o", boot, ROOT / "tests/boot.asm"], check=True,
    )
    keys = work / "key.txt"
    session = Session(
        args.vice, args.vice_data, args.vice_data / "DRIVES/dos1551-318008-01.bin", work,
        env={"PI1551_TEST_ROOT": str(card), "PI1551_TEST_KEY_FILE": str(keys)},
    )

    def reach(entry, address, timeout=120):
        session.run_until(entry, [address], timeout)
        session.command("delete")

    try:
        session.command('resset "SoundDeviceName" "dummy"')
        session.command('resset "Sound" "1"')
        session.command("g")
        time.sleep(0.5)
        session.command("r")
        session.command(f'load "{boot}" 0')
        reach(0x0800, 0x0838)
        assert session.memory(0x06f0, 1) == b"\xa5"
        reach(0x100d, 0x3100)
        name, track, sector, length, expected = GAMES[choice]
        for down in range(choice):
            keys.write_text(f"{down + 1} 5 0\n")
            reach(None, 0x317c)
            # The selector animates the cursor before it accepts Space.
            reach(None, 0x31a4)
            assert session.memory(0x1829, 1) == bytes([0x38 + 0x20 * down])
        keys.write_text(f"{choice + 1} 7 4\n")
        reach(None, 0x315d)
        assert session.memory(0x1829, 1) == bytes([0x18 + 0x20 * choice])
        keys.unlink(missing_ok=True)
        reach(None, 0xfb00)
        assert session.memory(0xfb00, 4) == bytes([0xa2, track, 0xa0, sector])
        reach(None, 0xdf72)
        if choice == 1:
            # Hash the unpacked program, independent of the Exomizer version.
            reach(None, 0x100d)
            reach(None, 0xc022)
            payload = session.memory(0x1000, length)
        else:
            payload = session.memory(0x1001, length)
        assert hashlib.sha256(payload).hexdigest() == expected
        if choice == 1:
            reach(None, 0xc04a)
            assert session.memory(0xf900, 13) == bytes.fromhex("42414700100113091903042100")
            # Select Start with joystick 1, then wait for the gameplay loop.
            reach(None, 0xc550)
            for event in (3, 4):
                keys.write_text(f"{event} 8 2\n")
                reach(None, 0xc5eb)
                keys.unlink(missing_ok=True)
                reach(None, 0xc550)
            assert session.memory(0x03ef, 1) == b"\x00"
            keys.write_text("5 8 16\n")
            reach(None, 0xc64a)
            keys.unlink(missing_ok=True)
            reach(None, 0x64cc)
        else:
            reach(None, 0x1021)
            reach(None, 0xa042 if choice == 0 else 0xa4a3)
        assert disk.read_bytes() == before
        print(f"PASS: {name} selected, payload verified and game initialized.", flush=True)
    finally:
        session.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pi1551", type=Path, required=True)
    parser.add_argument("--vice", type=Path, required=True)
    parser.add_argument("--vice-data", type=Path, default=Path("/usr/local/share/vice"))
    parser.add_argument("--image", type=Path, default=ROOT.parent / "spy_collection.d80")
    arguments = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        for choice in range(len(GAMES)):
            check(arguments, Path(directory) / str(choice), choice)
