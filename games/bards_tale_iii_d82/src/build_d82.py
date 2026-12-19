#!/usr/bin/env python3
"""Pack the four Csory disk sides and the TCBM2SD boot program."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
CSORY = ROOT.parents[1] / "bards_tale_iii/csory"
TRACK_OFFSETS = (0, 39, 74, 109)


def d64_sectors(track):
    return 21 if track < 18 else 19 if track < 25 else 18 if track < 31 else 17


def d82_sectors(track):
    track = (track - 1) % 77 + 1
    return 29 if track < 40 else 27 if track < 54 else 25 if track < 65 else 23


def offset(track, sector):
    return (sum(d82_sectors(t) for t in range(1, track)) + sector) * 256


def source_disk(side):
    return CSORY / f"Bard's Tale III - Csory version - disk {side + 1}.d64"


def build(boot, output):
    with TemporaryDirectory(dir=output.parent) as temp:
        image = Path(temp) / output.name
        subprocess.run(["c1541", "-format", "bards tale iii,bt", "d82", image], check=True)
        packed = bytearray(image.read_bytes())
        payload = {}
        for side, base in enumerate(TRACK_OFFSETS):
            source = source_disk(side).read_bytes()
            assert len(source) == 683 * 256, source_disk(side)
            if side == 0:
                # The splash checks U separately. Always take the Play branch.
                where = source.index(bytes.fromhex("48 20 89 47 68 29 40 f0 04")) + 7
                source = source[:where] + b"\xea\xea" + source[where + 2:]
            src = 0
            for track in range(1, 36):
                dst_track = base + track
                assert dst_track not in (38, 39)
                group, index = divmod(dst_track - 1, 50)
                bam = offset(38, group * 3) + 6 + index * 5
                for sector in range(d64_sectors(track)):
                    dst = offset(dst_track, sector)
                    block = source[src:src + 256]
                    packed[dst:dst + 256] = payload[dst] = block
                    byte = bam + 1 + sector // 8
                    bit = 1 << (sector % 8)
                    assert packed[byte] & bit, (dst_track, sector)
                    packed[byte] &= ~bit
                    packed[bam] -= 1
                    src += 256
        image.write_bytes(packed)
        subprocess.run(["c1541", "-attach", image, "-write", boot, "bards tale iii"],
                       check=True)
        subprocess.run(["python3", CSORY / "add_credit.py", image], check=True)
        subprocess.run(["c1541", "-attach", image, "-list"], check=True)
        result = image.read_bytes()
        assert len(result) == 1066496
        assert len(payload) == 4 * 683
        for dst, block in payload.items():
            assert result[dst:dst + 256] == block, dst
        image.replace(output)
    print("Verified all 2732 native sectors after adding the boot file.")


if __name__ == "__main__":
    build(ROOT / "bardstale3-d82-exo.prg", ROOT / "bards_tale_iii.d82")
