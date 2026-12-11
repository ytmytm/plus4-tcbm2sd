#!/usr/bin/env python3
"""Boot, save and reload Battle Chess with the TCBM2SD backend in xplus4."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build import offset, sectors_d80


def check(vice, image, vice_data, work):
    card = work / "card"
    card.mkdir()
    disk = card / "GAME.D80"
    shutil.copyfile(image, disk)
    before = disk.read_bytes()
    subprocess.run(
        ["acme", "-f", "cbm", "-o", "boot.prg", ROOT / "tests/boot.asm"],
        cwd=work, check=True,
    )
    monitor = work / "test.mon"
    # Inject fire after the game's own keyboard scan, before it reads $0713.
    # Invoke the original Save and Load menu handlers on the initial board.
    monitor.write_text("""logname "monitor.txt"
log on
step 10000
load "boot.prg" 0
break $0838
g $0800
m $06f0 $06f1
delete
break $7e4d
g $100d
> $0713 10
delete
break $0700
g
delete
break $7e4d
g
> $0713 10
delete
break $0783
g
m $244d $244d
screenshot "board.png" 2
delete
> $0b80 20 41 97 4c 83 0b
break $9846
g $0b80
> $0713 10
delete
break $0b83
g
delete
bank ram
bsave "saved.bin" 0 $f000 $f0ff
bank default
> $0200 a9 00 8d 46 f0 8d 47 f0 20 49 97 4c 0b 02
break $9846
g $0200
> $0713 10
delete
break $975e
g
bank ram
bsave "loaded.bin" 0 $f000 $f0ff
quit
""", encoding="ascii")
    log = work / "vice.log"
    with log.open("w") as stream:
        result = subprocess.run(
            [vice, "-default", "-directory", vice_data, "-console", "+sound",
             "-warp", "+trapdevice8", "-drive8type", "1551", "-drive8truedrive",
             "-initbreak", "ready", "-moncommands", monitor, "-limitcycles", "35000000"],
            cwd=work, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
            env=dict(os.environ, PI1551_TEST_ROOT=str(card)), timeout=90,
        )
    trace = (work / "monitor.txt").read_text(errors="replace")
    assert result.returncode == 0, log.read_text(errors="replace")[-4000:]
    assert ">C:06f0  a5" in trace, trace
    assert trace.count("(Stop on  exec 7e4d)") == 2, trace
    assert "(Stop on  exec 0783)" in trace and ">C:244d  27" in trace, trace
    assert "(Stop on  exec 0b83)" in trace and "(Stop on  exec 975e)" in trace, trace
    payload = (work / "saved.bin").read_bytes()
    assert payload[0x46:0x48] == b"\xa9\xa9"
    assert (work / "loaded.bin").read_bytes() == payload
    start = offset(74, 10, sectors_d80)
    after = disk.read_bytes()
    assert after != before
    assert after == before[:start] + payload + before[start + 256:]
    print("PASS: KERNAL boot, original board, side B, native save and reload. Only D80 sector 74/10 changed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vice", type=lambda path: Path(path).resolve())
    parser.add_argument("--image", type=Path, default=ROOT.parent / "battle_chess.d80")
    parser.add_argument("--vice-data", type=Path, default=Path("/usr/local/share/vice"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        check(args.vice, args.image, args.vice_data, Path(directory))
