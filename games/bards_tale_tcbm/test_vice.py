#!/usr/bin/env python3
"""Exercise both loaders against the Pi1551 TCBM2SD backend in xplus4."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from build import D80, offset

ROOT = Path(__file__).resolve().parent


def boot_game(session, image, game, work, reset_disk=False):
    name = "BARDS TALE" if game == 1 else "BARDS TALE II"
    source = (ROOT.parent / "dragon_wars_d82/tests/boot.asm").read_text()
    fixture = work / "boot.asm"
    fixture.write_text(source.replace("CD:GAME.D82", f"CD:{image.name}")
                              .replace('!text "GAME"', f'!text "{name}"'))
    prg = work / "boot.prg"
    label_file = work / "boot.labels"
    subprocess.run(["acme", "-f", "cbm", "-l", label_file, "-o", prg, fixture], check=True)
    from vice_session import read_symbols

    session.command("g")
    time.sleep(1)
    session.command("r")
    session.command(f'load "{prg}" 0')
    session.run_until(0x800, [read_symbols(label_file)["finished"]], 45)
    session.command("delete")
    assert session.memory(0x6f0, 1) == b"\xa5", "KERNAL LOAD failed"
    intro, ready = (0x482b, 0xae25) if game == 1 else (0x0d1e, 0x639f)
    # Return to the BASIC prompt after the machine-code LOAD fixture and
    # run the launcher through its BASIC SYS line and Exomizer depacker.
    session.run_until(0x8003, [0xd90a], 15)
    session.command("delete")
    session.command("> 0527 52 55 4e 0d")  # RUN and Return in the KERNAL keyboard buffer.
    session.command("> ef 04")
    ask = read_symbols(ROOT / f"build/{game}/reset.labels")["ask"]
    session.run_until(None, [ask], 60)
    session.command("delete")
    expected = bytearray(image.read_bytes())
    if reset_disk:
        if game == 1:
            roster = offset(D80, 40, 0)
            shop = offset(D80, 48, 2)
            party = (ROOT / "ateam.bin").read_bytes().ljust(4096, b"\0")
        else:
            roster = offset(D80, 41, 1)
            shop = offset(D80, 41, 19)
            expected[shop - 256:shop] = bytes(256)
            party = (ROOT / "ateam2.bin").read_bytes().ljust(15 * 256, b"\0")
        expected[roster:roster + len(party)] = party
        expected[shop:shop + 256] = bytes(1) + b"\xff" * 22 + bytes(233)
    key = "3 1" if reset_disk else "4 7"
    (work / "key.txt").write_text(f"2 {key}\n")
    session.run_until(None, [intro], 60)
    assert image.read_bytes() == expected, "Unexpected disk contents before the intro"
    session.command("delete")
    (work / "key.txt").write_text("1 7 4\n")
    session.run_until(None, [ready], 90)
    session.command("delete")


def run_test(session, image, game, work):
    boot_game(session, image, game, work)
    print(f"PASS {game}: KERNAL LOAD from the mounted image, intro and native character loading", flush=True)

    def call(code):
        # $0300 is scratch for these short monitor callers. Record status
        # and stop before stepping back into the original keyboard loop.
        address = 0x300
        finished = address + len(code) + 1
        payload = b"\x78" + code + b"\x4c" + finished.to_bytes(2, "little")
        put(address, payload)
        session.run_until(address, [finished], 20)
        session.command("delete")

    def put(address, data):
        target = work / "fixture.prg"
        target.write_bytes(address.to_bytes(2, "little") + data)
        session.command(f'load "{target}" 0')

    original = image.read_bytes()
    if game == 1:
        # Protected odd sector on the character side.
        physical = offset(D80, 42, 3)
        call(bytes.fromhex("a9 03 85 22 85 23 a9 00 85 0f a9 30 85 10 20 c1 b0"))
        assert session.memory(0x3000, 256) == original[physical:physical + 256]
        # The resident party writer writes the eight native character pages.
        physical = offset(D80, 40, 0)
        saved = original[physical:physical + 2048]
        changed = bytes([saved[0] ^ 0x5a]) + saved[1:]
        put(0xc000, changed)
        call(bytes.fromhex("a9 00 85 2d 20 b4 7b"))
    else:
        for logical_id, physical_track in ((0x81, 78), (0x82, 113), (3, 113), (0x80, 40)):
            call(bytes([0xa9, logical_id, 0x20, 0x9f, 0x63]))
            physical = offset(D80 * 2, physical_track, 20)
            assert session.memory(0xb500, 256) == original[physical:physical + 256]
            # The native battle request skips disk ID selection. Track 3,
            # sector 0 holds the combat code on the currently selected side.
            put(0x9000, bytes(252))
            call(bytes.fromhex("a9 00 85 e0 20 9e 62"))
            battle = offset(D80 * 2, physical_track + 2, 0)
            assert session.memory(0x9000, 252) == bytes(
                value ^ 0xea for value in original[battle + 4:battle + 256]
            ), f"Combat overlay did not use the selected side for disk ID ${logical_id:02x}"
            intact = offset(D80 * 2, 42, 9)
            assert session.memory(0x9964, 134) == bytes(
                value ^ 0xea for value in original[intact + 0x7a:intact + 256]
            ), f"Corrupt combat dispatcher for disk ID ${logical_id:02x}"
            assert session.memory(0x99cd, 2) == b"\xc9\x03", "Defend dispatcher is corrupt"
            if logical_id in (0x81, 0x82):
                # Both dungeon disks have an overlay at 9/0 with different data.
                call(bytes.fromhex("a9 e0 a2 00 a0 09 20 00 fb"))
                first = offset(D80 * 2, physical_track + 8, 0)
                assert session.memory(0xc400, 252) == bytes(
                    value ^ 0xea for value in original[first + 4:first + 256]
                )
            if logical_id == 0x81:
                # The Dark Domain riddle's answer spans two sectors.
                call(bytes.fromhex("a9 e0 a2 12 a0 16 20 00 fb"))
                donor = offset(D80 * 2, physical_track + 22, 4)
                expected = bytes(value ^ 0xea for value in original[donor + 2:donor + 54])
                assert session.memory(0xa2fb, 53) == b"\xcd" + expected
        physical = offset(D80 * 2, 41, 5)
        saved = original[physical:physical + 256]
        changed = bytes([saved[0] ^ 0x5a]) + saved[1:]
        put(0x3000, changed)
        call(bytes.fromhex("a9 00 a2 00 a0 30 20 00 fb a9 90 a2 05 a0 02 20 00 fb"))
    assert image.read_bytes() == original[:physical] + changed + original[physical + len(changed):]
    print(f"PASS {game}: mapped sector reads and writes restricted to character data", flush=True)


@contextmanager
def mounted_game(project, vice_data, image, work):
    project = project.resolve()
    sys.path.insert(0, str(project / "tools"))
    from vice_session import Session

    card = work / "card"
    card.mkdir()
    mounted = card / image.name.upper()
    shutil.copyfile(image, mounted)
    session = Session(project / "build/vice-browser/xplus4", vice_data,
                      vice_data / "DRIVES/dos1551-318008-01.bin", work,
                      env={"PI1551_TEST_ROOT": str(card),
                           "PI1551_TEST_KEY_FILE": str(work / "key.txt")})
    try:
        yield session, mounted
    except Exception:
        print((work / "vice.log").read_text(), file=sys.stderr)
        raise
    finally:
        session.close()


def check_menu(session, image, game, work):
    from replay import POLL, key_code

    boot_game(session, image, game, work, reset_disk=True)
    (work / "key.txt").unlink()
    original = image.read_bytes()
    session.run_until(None, [POLL[game]], 90)
    for key in "cmut":
        session.command(f"> 2a {key_code(key):02x}")
        session.run_until(None, [POLL[game]], 15)
    assert image.read_bytes() == original
    session.command("> 2a d3")  # S starts the game.
    session.run_until(None, [POLL[game]], 45)
    assert session.memory(0xe0, 1) == bytes([1 if game == 1 else 7])
    print(f"PASS {game}: reset, ignored disk commands and Guild", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vice_project", type=Path, help="directory with tools/vice_session.py and build/vice-browser/xplus4")
    parser.add_argument("--vice-data", type=Path, default=Path("/usr/local/share/vice"))
    args = parser.parse_args()
    for game, extension in ((1, "d80"), (2, "d82")):
        image = ROOT / f"bardstale{game}-tcbmfast.{extension}"
        with tempfile.TemporaryDirectory(prefix=f"bardstale{game}-vice-") as temp:
            work = Path(temp)
            with mounted_game(args.vice_project, args.vice_data, image, work) as (session, mounted):
                run_test(session, mounted, game, work)
        with tempfile.TemporaryDirectory(prefix=f"bardstale{game}-menu-") as temp:
            work = Path(temp)
            with mounted_game(args.vice_project, args.vice_data, image, work) as (session, mounted):
                check_menu(session, mounted, game, work)


if __name__ == "__main__":
    main()
