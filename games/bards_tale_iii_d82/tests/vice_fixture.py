"""Boot the Plus/4 through the Pi1551 TCBM2SD test backend."""

import argparse
import re
import shutil
import subprocess
import sys
import threading
import time
from itertools import count
from pathlib import Path
from tempfile import mkdtemp

SRC = Path(__file__).resolve().parents[1] / "src"
GAMES = SRC.parents[1]
sys.path.insert(0, str(SRC))


def hit(session, entry, *checkpoints):
    reached = session.run_until(entry, checkpoints, 120)
    session.command("delete")
    return reached


def reset_image(original):
    from build_d82 import offset

    expected = bytearray(original)
    roster = (SRC / "roster.bin").read_bytes().ljust(4096, b"\0")
    for sector in (9, 2, 13, 6, 17, 10, 14):
        pos = offset(67, sector)
        expected[pos:pos + 256] = bytes(256)
    # The storage name and item flags match the Apple II Character disk.
    apple = (GAMES / "bards_tale_tcbm/character-disks/bt3-apple2.dsk").read_bytes()
    for sector, start in ((3, 0x21300), (7, 0x21100)):
        pos = offset(67, sector)
        expected[pos:pos + 256] = apple[start:start + 256]
    pos = offset(68, 0)
    expected[pos:pos + 256] = bytes(256)
    for index in range(16):
        pos = offset(68, (11 * (index + 1)) % 18)
        expected[pos:pos + 256] = roster[index * 256:(index + 1) * 256]
    return expected


def boot(session, work, boot_end, codewheel="Y", reset=False):
    # With sound emulation disabled VICE reads $FF from TED's volume register,
    # so the original intro fade cannot see that the volume has reached zero.
    session.command('resset "SoundDeviceName" "dummy"')
    session.command('resset "Sound" "1"')
    session.command("g")
    time.sleep(.5)
    session.command("r")
    session.command(f'load "{work / "boot.prg"}" 0')
    hit(session, 0x800, boot_end)
    assert session.memory(0x6f0, 1) == b"\xa5", "KERNAL LOAD failed"
    boot = (SRC / "bardstale3-d82-exo.prg").read_bytes()
    assert session.memory(0x1001, len(boot) - 2) == boot[2:]
    trainer = read_trainer_symbols()
    from vice_session import read_symbols
    ask = read_symbols(SRC / "reset.labels")["ask"]
    hit(session, 0x100d, ask)
    session.command("step 10000")  # Let TED draw the whole reset prompt.
    hit(session, None, ask)
    disk = work / "card" / "GAME.D82"
    expected = disk.read_bytes()
    session.command(f'screenshot "{work / "reset-choice.png"}" 2')
    (work / "key.txt").write_text("10 3 1\n" if reset else "10 4 7\n")
    hit(session, None, trainer["CodewheelKey"])
    assert disk.read_bytes() == (reset_image(expected) if reset else expected)
    session.command("step 10000")
    session.command(f'screenshot "{work / "codewheel-choice.png"}" 2')
    key_path = work / "key.txt"
    key_path.write_text("1 7 4\n")  # Space must leave the trainer waiting.
    session.command("step 10000")
    hit(session, None, trainer["CodewheelKey"])
    row, column = (3, 1) if codewheel == "Y" else (4, 7)
    key_path.write_text(f"2 {row} {column}\n")
    hit(session, None, 0x4059)
    key_path.unlink(missing_ok=True)
    assert session.memory(trainer["CodewheelEnabled"], 1) == bytes([codewheel == "Y"])
    print("PASS: KERNAL LOAD from D82 and original title screen", flush=True)

    key_path = work / "key.txt"
    next_key = work / "next-key.txt"
    key_sequence = count(1)

    def key_until(row, column, checkpoint):
        stop = threading.Event()

        def hold_key():
            while not stop.is_set():
                next_key.write_text(f"{next(key_sequence)} {row} {column}\n")
                next_key.replace(key_path)
                stop.wait(.07)

        keyboard = threading.Thread(target=hold_key)
        keyboard.start()
        try:
            hit(session, None, checkpoint)
        finally:
            stop.set()
            keyboard.join()
            key_path.unlink(missing_ok=True)

    if reset:
        key_until(3, 6, 0x4075)  # U must also enter the game on D82.
    else:
        key_until(7, 4, 0x4075)  # Space dismisses the splash.
    hit(session, None, 0x0663)
    assert hit(session, None, 0x67f8, 0x67fb) == 0x67f8
    assert session.memory(0x6ad8, 1) == b"\x01"
    return key_until


def read_trainer_symbols():
    return {name: int(address, 16) for name, address in re.findall(
        r"\.label (\w+)=\$([0-9a-f]+)",
        (SRC / "bardstale3-tcbmfast.sym").read_text())}


def boot_and_restore(session, work, boot_end):
    key_until = boot(session, work, boot_end)
    key_until(3, 1, 0x6620)  # Y restores the original party on Character.
    hit(session, None, 0x687a)  # Resources loaded and ready to enter the restored map.
    assert session.memory(0x09, 4) == bytes([7, 11, 1, 0])
    assert session.memory(0x6ad8, 1) == b"\x03"
    print("PASS: native restore from Character into Dungeon B without disk swaps", flush=True)


def run_test(verify, label):
    parser = argparse.ArgumentParser(description=verify.__doc__)
    parser.add_argument("--pi1551", type=Path,
                        default=GAMES / "dragon_wars_d82/tests/build/pi1551")
    parser.add_argument("--vice-data", type=Path, default=Path("/usr/local/share/vice"))
    args = parser.parse_args()
    pi1551 = args.pi1551.resolve()
    sys.path.insert(0, str(pi1551 / "tools"))
    from vice_session import Session, read_symbols

    data = args.vice_data.resolve()
    builds = Path(__file__).resolve().parent / "build"
    builds.mkdir(exist_ok=True)
    work = Path(mkdtemp(prefix=label + "-", dir=builds))
    print(f"VICE output in {work}", flush=True)
    card = work / "card"
    card.mkdir()
    disk = card / "GAME.D82"
    shutil.copyfile(SRC / "bards_tale_iii.d82", disk)
    boot = (GAMES / "dragon_wars_d82/tests/boot.asm").read_text()
    (work / "boot.asm").write_text(boot.replace('!text "GAME"', '!text "BARDS TALE III"'))
    subprocess.run(["acme", "-f", "cbm", "-l", "boot.labels", "-o", "boot.prg",
                    "boot.asm"], cwd=work, check=True)
    boot_end = read_symbols(work / "boot.labels")["finished"]
    session = Session(pi1551 / "build/vice-browser/xplus4", data,
                      data / "DRIVES/dos1551-318008-01.bin", work,
                      env=dict(PI1551_TEST_ROOT=str(card),
                               PI1551_TEST_KEY_FILE=str(work / "key.txt")))
    try:
        verify(session, work, disk, boot_end)
    finally:
        session.close()
