#!/usr/bin/env python3
"""Build a TCBM2SD D80 from the official The Lands of Zador D64."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from battle_chess.build import offset, sectors_d80
SOURCE_SHA256 = "074263e74879398b57305d68055e579f8f6dc12bad2730cc93f951b479395ea8"
FILES = (
    "core", "ed", "es", "ess", "ls", "sf", "sh", "sp", "ss",
    "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8",
    "w1", "w2", "w3", "w4", "w5", "w6", "w7", "w8",
)


def build(source, output, work):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected SHA-256 for the original Zador disk image {source}")

    subprocess.run(["c1541", source.resolve(), "-extract"], cwd=work, check=True)
    subprocess.run(
        ["exomizer", "desfx", "-q", "-o", "boot-decoded.prg", "boot"],
        cwd=work, check=True,
    )
    decoded = (work / "boot-decoded.prg").read_bytes()
    assert decoded[:5] == bytes.fromhex("0d 10 4c 07 60")

    subprocess.run(["acme", ROOT / "load.asm"], cwd=work, check=True)
    subprocess.run(["acme", ROOT / "boot.asm"], cwd=work, check=True)
    boot = bytearray((work / "boot").read_bytes())
    # Redirect the SFX entry to the installer and its exit to the patch routine.
    for address, original, patched in (
        (0x100d, b"\xa0\x39\x78", b"\x4c\x03\x46"),
        (0x45c1, b"\x4c\x0d\x10", b"\x4c\x00\x07"),
    ):
        index = address - 0x1001 + 2
        assert boot[index:index + 3] == original
        boot[index:index + 3] = patched
    (work / "zador.prg").write_bytes(boot + (work / "boot-hook.bin").read_bytes())

    target = work / "zador.d80"
    subprocess.run(["c1541", "-format", "zador,16", "d80", target], check=True)
    subprocess.run(["c1541", target, "-write", "zador.prg", "zador"], cwd=work, check=True)
    image = bytearray(target.read_bytes())
    directory = offset(39, 1, sectors_d80)
    assert image[directory:directory + 3] == b"\x00\xff\x82"
    border = b"-" * 16
    for i, name in enumerate((border, b"PATCHED FOR", b"TCBM2SD BY", b"YTM/ELYSIUM 2026", border), 1):
        entry = directory + i * 32 + 2
        image[entry] = 0x80
        image[entry + 3:entry + 19] = name.center(16)
    target.write_bytes(image)

    command = ["c1541", target]
    for name in FILES:
        command.extend(("-write", name, name))
    subprocess.run(command, cwd=work, check=True)
    output.write_bytes(target.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT.parent / "lands_of_zador.d80")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        build(args.source, args.output, Path(directory))
