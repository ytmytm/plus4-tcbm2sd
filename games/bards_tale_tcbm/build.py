#!/usr/bin/env python3
"""Build a TCBM2SD disk from the original Plus/4 disk sides."""
import argparse
from hashlib import sha256
from pathlib import Path
import re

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
    first_file, copy_start, sources = (
        ((16, 0), 0x18AB, (0x19CB, 0x1ACB)) if game == 1 else
        ((1, 1), 0x18AB, (0x1A0A, 0x1B0A))
    )
    boot = file_chain(disks[0], *first_file)[197:]
    if boot[:8] != bytes.fromhex("a2 08 a9 0f a0 0f 20 ba"):
        raise ValueError("Unexpected Plus/4 bootstrap")
    loader = work / "loader.bin"
    # Enter the original installation loop after its drive upload. The
    # standard KERNAL LOAD has already closed the file and restored vectors.
    boot[:13] = bytes.fromhex("a9 0b 8d 06 ff a9 ff 8d f3 fe 4c") + copy_start.to_bytes(2, "little")
    address = sources[0] - 0x1800
    payload = loader.read_bytes().ljust(512, b"\0")
    assert sources[1] == sources[0] + 256
    boot[address:address + len(payload)] = payload
    unpacked = work / "boot-unpacked.prg"
    unpacked.write_bytes(b"\x00\x18" + boot)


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


def fix_mangar(side):
    # Mangar's seven-word riddle retained the old map address. The Plus/4
    # map attributes live at $0600; otherwise its stairs never appear.
    stair = offset(D64, 14, 14) + 0x5f
    if side[stair:stair + 5] != bytes.fromhex("a9 02 8d c9 fa"):
        raise ValueError("Unexpected Mangar's Tower stair activation")
    side[stair + 4] = 0x06
    gate = offset(D64, 15, 3) + 0x26
    if side[gate:gate + 5] != bytes.fromhex("a9 52 8d 54 f9"):
        raise ValueError("Unexpected Mangar's Tower geometric gate")
    side[gate + 4] = 0x05


def patch_game(disks, game, work):
    # Utilities expects separate floppies. Keep S and ignore the disk commands.
    if game == 1:
        menu, choices, key, mask, retry = 0x26af, 2, 0x1d3c, 0, 0xae2f
    else:
        menu, choices, key, mask, retry = 0x12f1a, 4, 0x1261b, 0xea, 0x900a
    side = disks[1]
    if side[key:key + 2] != bytes([0xc9 ^ mask, 0xc3 ^ mask]):
        raise ValueError("Unexpected Copy Characters handler")
    # JMP back to the same keyboard loop as the original invalid-key branch.
    side[key:key + 3] = bytes(b ^ mask for b in (0x4c, retry & 255, retry >> 8))
    for _ in range(choices):
        end = side.index(mask, menu)
        side[menu:end] = bytes([0xa0 ^ mask]) * (end - menu)
        menu = end + 1
    if game == 2:
        loader = labels(work / "loader.labels")
        patch_stream(disks[0], 21, 0, [
            (0x639f, bytes.fromhex("8d b5 63"), jsr(loader["select_id"])),
        ])
        return

    binary = work / "game_i.bin"
    symbols = work / "game_i.labels"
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
    fix_mangar(disks[1])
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



def recover_ii_dungeon_side(disk, reference):
    track = offset(D64, 23, 0)
    end = offset(D64, 24, 0)
    damaged_hash = "a2b28c78bd6d958f0be6bf4565d1c4bfd79a28d52ab33927ec23b2d2055809cb"
    if reference is None:
        # C64 23/0 and Plus/4 23/4 have the same payload. The C64
        # sector has the original stream-ending link and byte count.
        donor = track + 4 * 256
        data = disk[donor + 2:donor + 256]
        if (sha256(disk[track:track + 256]).hexdigest() == damaged_hash
                and sha256(data).hexdigest() ==
                "2a8f849f40420c137b00174328eac59f4c2cd43c24a717a0d7aa34dc52e3275f"):
            disk[track:track + 256] = b"\x00\x34" + data
        return

    reference_hash = "f8d28129c71c1c2609aba0a05ece419a75fa671070904be7af589385d30f773e"
    if sha256(reference[track:end]).hexdigest() != reference_hash:
        raise ValueError("Expected the C64 Bard's Tale II Dungeon Disk side 1")
    for pos in range(track, end, 256):
        source = disk[pos:pos + 256]
        recovered = reference[pos:pos + 256]
        if source == recovered:
            continue
        if sha256(source).hexdigest() != damaged_hash:
            raise ValueError(f"Unexpected data in Plus/4 disk 3 sector 23/{(pos - track) // 256}")
        disk[pos:pos + 256] = recovered


def recover_ii_combat(disks):
    # Dungeon-B's shared combat code has a corrupt sector tail. The
    # character disk and Dungeon-A contain identical, intact copies.
    start = offset(D64, 3, 9)
    copies = [disk[start:start + 256] for disk in disks[1:]]
    good_hash = "20fdf7862e272a24eeba04c414f86df5f6cab6e6d8707d0356e3a91623f240cc"
    bad_hash = "9f52783e09c6ef7f6d5dff95bf193fb67ac4f8162eab83313ea37e3a15b37d07"
    if copies[0] != copies[1] or sha256(copies[0]).hexdigest() != good_hash:
        raise ValueError("Unexpected Bard II combat recovery copies")
    if copies[2] == copies[0]:
        return
    if sha256(copies[2]).hexdigest() != bad_hash:
        raise ValueError("Unexpected Bard II Dungeon-B combat sector")
    disks[3][start:start + 256] = copies[0]


def prepare(game):
    work = ROOT / "build" / str(game)
    if game == 1:
        disks = [(ROOT.parent / "bards_tale_i" / name).read_bytes()
                 for name in ("bards_tale_a.d64", "bards_tale_b.g64")]
        disks[1] = recover_side(disks[1], D64)
    else:
        disks = [(ROOT.parent / "bards_tale_ii" / f"Bard's Tale II - disk {number}.d64").read_bytes()
                 for number in range(1, 5)]
    if any(len(disk) != 174848 for disk in disks):
        raise ValueError("Expected 35-track source disks")
    build_boot(disks, game, work)
    disks = [bytearray(disk) for disk in disks]
    patch_game(disks, game, work)
    if game == 2:
        reference = (ROOT / "Bard's Tale II (Dungeon Disk side 1).d64").read_bytes()
        recover_ii_dungeon_side(disks[2], reference)
        recover_ii_combat(disks)
    for number, disk in enumerate(disks, 1):
        (work / f"side-{number}.bin").write_bytes(disk)


def image(game):
    geometry = D80 if game == 1 else D80 * 2
    kind = "d80" if game == 1 else "d82"
    work = ROOT / "build" / str(game)
    target = work / f"bardstale{game}-tcbmfast.{kind}"
    count = 2 if game == 1 else 4
    disks = [(work / f"side-{number}.bin").read_bytes() for number in range(1, count + 1)]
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


def finish(game):
    geometry = D80 if game == 1 else D80 * 2
    kind = "d80" if game == 1 else "d82"
    work = ROOT / "build" / str(game)
    target = work / f"bardstale{game}-tcbmfast.{kind}"
    count = 2 if game == 1 else 4
    disks = [(work / f"side-{number}.bin").read_bytes() for number in range(1, count + 1)]
    packed = bytearray(target.read_bytes())
    # The boot PRG occupies the first slot of the new directory on track 39.
    directory = offset(geometry, 39, 1)
    for slot, line in enumerate(DIR_CREDIT, start=1):
        entry = directory + 32 * slot + 2
        assert packed[entry:entry + 30] == bytes(30), "Credit needs an empty directory slot"
        packed[entry] = 0x80  # Closed DEL with no data blocks.
        packed[entry + 3:entry + 19] = line.center(16, b" ")
    for disk, track_offset in zip(disks, SIDE_OFFSETS):
        for track, sectors in enumerate(D64, start=1):
            start = offset(D64, track, 0)
            dest = offset(geometry, track + track_offset, 0)
            size = sectors * 256
            assert packed[dest:dest + size] == disk[start:start + size], (track, track_offset)
    target.write_bytes(packed)


if __name__ == "__main__":
    actions = {"prepare": prepare, "image": image, "finish": finish}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    parser.add_argument("game", type=int, choices=(1, 2))
    args = parser.parse_args()
    actions[args.action](args.game)
