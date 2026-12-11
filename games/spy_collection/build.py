#!/usr/bin/env python3
"""Build a Spy Collection D80 from the original 1541/1551 D64."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import add_d80_credit, offset, sectors_d64, sectors_d80

SOURCE_SHA256 = "90ce811dcdb25e03b619973dd038ef24f07ec700985e3c29cea52ce153997a2c"


def build(source, output, work):
    native = source.read_bytes()
    if hashlib.sha256(native).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the original Spy Collection image {source}")

    target = work / "spy_collection.d80"
    subprocess.run(["c1541", "-format", "spy collection,sc", "d80", target], check=True)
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
    subprocess.run(
        ["exomizer", "raw", "-d", "-q", "-o", selector_file, ROOT / "selector.bin.exo"],
        check=True,
    )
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
    payload = b"\x00\x08" + menu
    chunks = [payload[i:i + 254] for i in range(0, len(payload), 254)]
    slots = [(track, sector) for track in range(40, 50)
             for sector in range(sectors_d80(track))]
    assert len(chunks) <= len(slots)
    used = slots[:len(chunks)]
    for i, (chunk, (track, sector)) in enumerate(zip(chunks, used)):
        link = bytes(used[i + 1]) if i + 1 < len(used) else bytes((0, len(chunk) + 1))
        dest = offset(track, sector, sectors_d80)
        image[dest:dest + 2 + len(chunk)] = link + chunk
        bam = offset(38, 0, sectors_d80) + 6 + 5 * (track - 1)
        image[bam] -= 1
        image[bam + 1 + sector // 8] &= ~(1 << (sector % 8))

    target.write_bytes(image)
    subprocess.run(["acme", ROOT / "boot.asm"], cwd=work, check=True)
    subprocess.run(
        ["c1541", target, "-write", "spy-collection.prg", "spy collection"],
        cwd=work, check=True,
    )
    packed = bytearray(target.read_bytes())
    add_d80_credit(packed)
    for track in range(1, 36):
        length = sectors_d64(track) * 256
        start = offset(track, 0, sectors_d80)
        assert packed[start:start + length] == image[start:start + length]
    for track, sector in used:
        start = offset(track, sector, sectors_d80)
        assert packed[start:start + 256] == image[start:start + 256]
    output.write_bytes(packed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent / "spy_collection.d80")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.source, args.output, Path(directory))
