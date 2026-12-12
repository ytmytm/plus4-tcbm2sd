#!/usr/bin/env python3
"""Package the image, player notes and hashes with reproducible ZIP metadata."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("image", type=Path)
parser.add_argument("readme", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
files = {args.image.name: args.image.read_bytes(), "README.txt": args.readme.read_bytes()}
files["SHA256SUMS.txt"] = "".join(
    f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
).encode()
with ZipFile(args.output, "w") as archive:
    for name, data in files.items():
        entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        entry.compress_type = ZIP_DEFLATED
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, data)
