#!/usr/bin/env python3
"""Package the four Plus/4 Bard II D64s with recovered dungeon data."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build import D64, offset, recover_ii_combat, recover_ii_dungeon_side


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_directory", type=Path)
    parser.add_argument("c64_dungeon_side1", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sources = [args.source_directory / f"Bard's Tale II - disk {number}.d64"
               for number in range(1, 5)]
    if args.output.resolve() in {path.resolve() for path in [*sources, args.c64_dungeon_side1]}:
        parser.error("Choose an output path different from the source images")
    disks = [path.read_bytes() for path in sources]
    reference = args.c64_dungeon_side1.read_bytes()
    if any(len(disk) != 174848 for disk in [*disks, reference]):
        parser.error("Expected 35-track D64 images")
    repaired = bytearray(disks[2])
    recover_ii_dungeon_side(repaired, reference)
    recovered = [bytearray(disk) for disk in disks]
    recovered[2] = repaired
    recover_ii_combat(recovered)
    expected = {(23, sector) for sector in (0, 1, 2, 6, 7, 8, 13, 14, 15)}
    changed = set()
    for track, sectors in enumerate(D64, 1):
        for sector in range(sectors):
            start = offset(D64, track, sector)
            block = repaired[start:start + 256]
            if block != disks[2][start:start + 256]:
                changed.add((track, sector))
                if block != reference[start:start + 256]:
                    raise ValueError(f"Recovered sector {track}/{sector} differs from C64")
    if changed != expected:
        raise ValueError(f"Expected the damaged Plus/4 disk 3, found changes at {sorted(changed)}")
    combat = offset(D64, 3, 9)
    differences = [i for i, (old, new) in enumerate(zip(disks[3], recovered[3])) if old != new]
    if differences != list(range(combat + 0x7a, combat + 256)):
        raise ValueError("Expected the 134 corrupt combat bytes on disk 4")

    report = ["Source D64 SHA-256"]
    report.extend(f"{sha256(data).hexdigest()}  {path.name}"
                  for path, data in zip(sources, disks))
    report.extend(["", "C64 recovery reference SHA-256",
                   f"{sha256(reference).hexdigest()}  {args.c64_dungeon_side1.name}",
                   "", "Replaced sectors on Plus/4 disk 3",
                   "23/0, 23/1, 23/2, 23/6, 23/7, 23/8, 23/13, 23/14, 23/15",
                   "", "Repaired sector on Plus/4 disk 4",
                   "3/9 bytes $7A-$FF, copied from identical sectors on disks 2 and 3"])
    disks = [bytes(disk) for disk in recovered]
    files = {path.name: data for path, data in zip(sources, disks)}
    files["SHA256SUMS.txt"] = ("\n".join(
        f"{sha256(data).hexdigest()}  {name}" for name, data in files.items()) + "\n").encode()
    files["REPAIR.txt"] = (Path(__file__).with_name("d64_repair.txt").read_bytes()
                           + b"\n" + "\n".join(report).encode() + b"\n")
    with ZipFile(args.output, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in files.items():
            entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    print(f"Created {args.output} with {len(changed) + 1} repaired sectors")


if __name__ == "__main__":
    main()
