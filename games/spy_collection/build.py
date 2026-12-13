#!/usr/bin/env python3
"""Binary preparation and image checks for the Makefile."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
work = ROOT / "build"
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import add_d80_credit, offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "90ce811dcdb25e03b619973dd038ef24f07ec700985e3c29cea52ce153997a2c"

source = ROOT / 'spy_collection.d64'


def image():
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the original Spy Collection image {source}")
    target = work / "spy_collection.d80"
    image = bytearray(target.read_bytes())
    for track in range(1, 36):
        bam = offset(38, 0, sectors_d80) + 6 + 5 * (track - 1)
        for sector in range(sectors_d64(track)):
            src = offset(track, sector, sectors_d64)
            dest = offset(track, sector, sectors_d80)
            image[dest:dest + 256] = native[src:src + 256]
            image[bam] -= 1
            image[bam + 1 + sector // 8] &= ~(1 << (sector % 8))
    selector_file = work / "selector.bin"
    selector = selector_file.read_bytes()
    menu = bytearray(selector[0x200:0xee00])
    # After confirming a game, use the native disk setup without the Bag
    # transition effect. Both entry points keep the native stack setup.
    for address, before, after in (
        (0x3160, bytes.fromhex("4c6333"), bytes.fromhex("4c364e")),
        (0x4e3e, bytes.fromhex("4cf3e3"), bytes.fromhex("4c80ea")),
    ):
        pos = address - 0x0800
        assert menu[pos:pos + 3] == before
        menu[pos:pos + 3] = after
    write_stream(image, b"\x00\x08" + menu, 40, 50)
    write_stream(image, (work / "arctic.prg").read_bytes(), 50, 54)
    target.write_bytes(image)
    (work / "native-image.d80").write_bytes(image)


def write_stream(image, payload, first, end):
    chunks = [payload[i:i + 254] for i in range(0, len(payload), 254)]
    slots = [(track, sector) for track in range(first, end)
             for sector in range(sectors_d80(track))]
    assert len(chunks) <= len(slots)
    used = slots[:len(chunks)]
    for i, (chunk, (track, sector)) in enumerate(zip(chunks, used)):
        link = bytes(used[i + 1]) if i + 1 < len(used) else bytes((0, len(chunk) + 1))
        dest = offset(track, sector, sectors_d80)
        image[dest:dest + 2 + len(chunk)] = link + chunk
        page, index = divmod(track - 1, 50)
        bam = offset(38, 3 * page, sectors_d80) + 6 + 5 * index
        assert image[bam + 1 + sector // 8] & (1 << (sector % 8))
        image[bam] -= 1
        image[bam + 1 + sector // 8] &= ~(1 << (sector % 8))


def finish():
    target = work / "spy_collection.d80"
    image = (work / "native-image.d80").read_bytes()
    packed = bytearray(target.read_bytes())
    add_d80_credit(packed)
    for track in range(1, 36):
        length = sectors_d64(track) * 256
        start = offset(track, 0, sectors_d80)
        assert packed[start:start + length] == image[start:start + length]
    start = offset(40, 0, sectors_d80)
    end = offset(54, 0, sectors_d80)
    assert packed[start:end] == image[start:end]
    target.write_bytes(packed)


if __name__ == "__main__":
    actions = {'image': image, 'finish': finish}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    actions[args.action]()
