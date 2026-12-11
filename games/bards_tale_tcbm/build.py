#!/usr/bin/env python3
"""Build a TCBM2SD disk from the original Plus/4 disk sides."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

from g64 import recover_side

ROOT = Path(__file__).resolve().parent
D64 = [21] * 17 + [19] * 7 + [18] * 6 + [17] * 5
D80 = [29] * 39 + [27] * 14 + [25] * 11 + [23] * 13
SIDE_OFFSETS = (0, 39, 77, 112)
DIR_CREDIT = (
    b"----------------",
    b"PATCHED FOR",
    b"TCBM2SD BY",
    b"YTM/ELYSIUM 2026",
    b"----------------",
)


def offset(geometry, track, sector):
    if not 1 <= track <= len(geometry) or not 0 <= sector < geometry[track - 1]:
        raise ValueError(f"Invalid track/sector {track}/{sector}")
    return 256 * (sum(geometry[:track - 1]) + sector)


def file_chain(image, track, sector):
    data = bytearray()
    visited = set()
    while track:
        if (track, sector) in visited:
            raise ValueError("Circular boot file chain")
        visited.add((track, sector))
        pos = offset(D64, track, sector)
        track, sector = image[pos:pos + 2]
        data.extend(image[pos + 2:pos + (256 if track else sector + 1)])
    return data


def build_boot(disks, game, work):
    first_file, copy_start, sources, boot_ts = (
        ((16, 0), 0x18AB, (0x19CB, 0x1ACB), (1, 1)) if game == 1 else
        ((1, 1), 0x18AB, (0x1A0A, 0x1B0A), (3, 0))
    )
    boot = file_chain(disks[0], *first_file)[197:]
    if boot[:8] != bytes.fromhex("a2 08 a9 0f a0 0f 20 ba"):
        raise ValueError("Unexpected Plus/4 bootstrap")
    loader = work / "loader.bin"
    subprocess.run([
        "acme", "-I", str(ROOT), "-f", "plain", f"-DGAME={game}",
        f"-DBOOT_TRACK={boot_ts[0]}", f"-DBOOT_SECTOR={boot_ts[1]}",
        "-l", str(work / "loader.labels"), "-o", str(loader), str(ROOT / "loader.asm"),
    ], check=True)
    # Enter the original installation loop after its drive upload. The
    # standard KERNAL LOAD has already closed the file and restored vectors.
    boot[:13] = bytes.fromhex("a9 0b 8d 06 ff a9 ff 8d f3 fe 4c") + copy_start.to_bytes(2, "little")
    address = sources[0] - 0x1800
    payload = loader.read_bytes().ljust(512, b"\0")
    assert sources[1] == sources[0] + 256
    boot[address:address + len(payload)] = payload
    unpacked = work / "boot-unpacked.prg"
    unpacked.write_bytes(b"\x00\x18" + boot)
    program = work / "boot.prg"
    subprocess.run(["exomizer", "sfx", "6144", "-t", "4", "-n",
                    "-o", str(program), str(unpacked)], check=True)
    return program


def labels(path):
    return {name: int(value, 16) for name, value in re.findall(
        r"^\s*(\w+)\s*=\s*\$([0-9a-f]+)", path.read_text(), re.M
    )}


def jsr(address):
    return b"\x20" + address.to_bytes(2, "little")


def patch_stream(disk, track, sector, patches):
    """Replace bytes by their loaded address in an XOR-encoded linked stream."""
    first = offset(D64, track, sector)
    address = int.from_bytes(bytes(b ^ 0xea for b in disk[first + 2:first + 4]), "little")
    positions = {}
    visited = set()
    start = 4
    while track:
        if (track, sector) in visited:
            raise ValueError("Circular game stream")
        visited.add((track, sector))
        pos = offset(D64, track, sector)
        track, sector = disk[pos:pos + 2]
        stop = 256 if track else 2 + sector
        for index in range(start, stop):
            positions[address] = pos + index
            address += 1
        start = 2
    for at, original, replacement in patches:
        places = [positions[at + i] for i in range(len(replacement))]
        if bytes(disk[pos] ^ 0xea for pos in places[:len(original)]) != original:
            raise ValueError(f"Unexpected game code at ${at:04x}")
        for pos, byte in zip(places, replacement):
            disk[pos] = byte ^ 0xea


def patch_game(disks, game, work):
    if game == 2:
        loader = labels(work / "loader.labels")
        patch_stream(disks[0], 21, 0, [
            (0x62a0, bytes.fromhex("bd 1a 64"), jsr(loader["select_overlay"])),
            (0x639f, bytes.fromhex("8d b5 63"), jsr(loader["select_id"])),
        ])
        # The distributed Plus/4 disk 3 has an unrelated block at 23/0.
        # The first block ends with the M in MANGAR. Sector 23/4 still
        # contains the rest of the answer and the Magic Mouth caption.
        riddle = offset(D64, 22, 18)
        tail = offset(D64, 23, 0)
        donor = offset(D64, 23, 4) + 2
        disk = disks[2]
        if (disk[riddle:riddle + 4] == bytes.fromhex("17 00 ea 48")
                and disk[riddle + 255] == (0xcd ^ 0xea)
                and disk[tail:tail + 7] == bytes.fromhex("46 c7 ea 08 96 00 17")
                and disk[donor:donor + 17] == bytes.fromhex(
                    "2b 24 2d 2b 38 27 0b 0d 03 09 4a 27 05 1f 1e 02 36")):
            disk[tail:tail + 20] = b"\x00\x12" + disk[donor:donor + 17] + b"\xea"
        return

    binary = work / "game_i.bin"
    symbols = work / "game_i.labels"
    subprocess.run(["acme", "-I", str(ROOT), "-f", "plain", "-l", str(symbols),
                    "-o", str(binary), str(ROOT / "game_i.asm")], check=True)
    symbols = labels(symbols)
    payload = binary.read_bytes()
    base = symbols["read_overlay"]
    patches = []
    for label, original in (
        ("read_overlay", "20 55 7b"), ("game_transport", "c9 ee f3"),
        ("write_party", "78 a6 2d"),
    ):
        start, end = symbols[label], symbols[label + "_end"]
        patches.append((start, bytes.fromhex(original), payload[start - base:end - base]))
    patch_stream(disks[0], 21, 0, patches)
    patch_stream(disks[0], 19, 0, [
        (0x08d6, bytes.fromhex("20 41 c5"), b"\xea" * 3),
        (0x0990, bytes.fromhex("20 99 f8 20 92 19"), b"\xea" * 6),
    ])
    # The old Make Disk option expects a blank floppy. The merged image
    # already includes the character area used by ordinary saves.
    overlay = offset(D64, 2, 8)
    at = overlay + 0x196
    if disks[1][at:at + 3] != bytes.fromhex("20 e5 1e"):
        raise ValueError("Unexpected character disk utility")
    disks[1][at:at + 3] = bytes.fromhex("4c 25 ae")

    for label, original in (
        ("utility_read", "a9 80 20 55 7b"),
        ("utility_write", "a9 90 20 55 7b"),
        ("utility_format", "a9 08 20 b1 ff"),
    ):
        start, end = symbols[label], symbols[label + "_end"]
        at = overlay + start - 0xae00
        expected = bytes.fromhex(original)
        if disks[1][at:at + len(expected)] != expected:
            raise ValueError(f"Unexpected character utility code at ${start:04x}")
        disks[1][at:at + end - start] = payload[start - base:end - base]



def build_image(disks, game, work):
    geometry = D80 if game == 1 else D80 * 2
    kind = "d80" if game == 1 else "d82"
    name = "bards tale" if game == 1 else "bards tale ii"
    program = build_boot(disks, game, work)
    disks = [bytearray(disk) for disk in disks]
    patch_game(disks, game, work)
    target = work / f"bardstale{game}-tcbmfast.{kind}"
    subprocess.run(["c1541", "-format", name + ",bt", kind, str(target)], check=True)
    image = bytearray(target.read_bytes())
    for disk, track_offset in zip(disks, SIDE_OFFSETS):
        for track, sectors in enumerate(D64, start=1):
            dest_track = track + track_offset
            start = offset(D64, track, 0)
            dest = offset(geometry, dest_track, 0)
            image[dest:dest + sectors * 256] = disk[start:start + sectors * 256]
            group, slot = divmod(dest_track - 1, 50)
            bam = offset(geometry, 38, group * 3) + 6 + 5 * slot
            for sector in range(sectors):
                byte = bam + 1 + sector // 8
                mask = 1 << (sector % 8)
                assert image[byte] & mask, (dest_track, sector)
                image[byte] &= ~mask
                image[bam] -= 1
    target.write_bytes(image)
    subprocess.run(["c1541", "-attach", str(target), "-write", str(program), name], check=True)
    packed = bytearray(target.read_bytes())
    # The boot PRG occupies the first slot of the new directory on track 39.
    directory = offset(geometry, 39, 1)
    for slot, line in enumerate(DIR_CREDIT, start=1):
        entry = directory + 32 * slot + 2
        assert packed[entry:entry + 30] == bytes(30), "Credit needs an empty directory slot"
        packed[entry] = 0x80  # Closed DEL with no data blocks.
        packed[entry + 3:entry + 19] = line.ljust(16, b"\xa0")
    for disk, track_offset in zip(disks, SIDE_OFFSETS):
        for track, sectors in enumerate(D64, start=1):
            start = offset(D64, track, 0)
            dest = offset(geometry, track + track_offset, 0)
            size = sectors * 256
            assert packed[dest:dest + size] == disk[start:start + size], (track, track_offset)
    target.write_bytes(packed)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=int, choices=(1, 2))
    parser.add_argument("disks", nargs="+", type=Path, help="I: boot D64 and protected G64; II: four original D64s")
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.resolve() in {path.resolve() for path in args.disks}:
        parser.error("Choose an output path different from the source images")
    disks = [path.read_bytes() for path in args.disks]
    if len(disks) != (2 if args.game == 1 else 4):
        parser.error("Supply all original disk sides in order")
    if args.game == 1:
        disks[1] = recover_side(disks[1], D64)
    if any(len(disk) != 174848 for disk in disks):
        parser.error("Expected 35-track source disks")
    with tempfile.TemporaryDirectory() as temp:
        target = build_image(disks, args.game, Path(temp))
        args.output.write_bytes(target.read_bytes())


if __name__ == "__main__":
    main()
