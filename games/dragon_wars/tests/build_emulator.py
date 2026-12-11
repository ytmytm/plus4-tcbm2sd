#!/usr/bin/env python3
"""Build a private Pi1551 TCBM2SD test adapter with D64 image selection."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

TESTS = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--pi1551',type=Path,required=True,help='Pi1551/Pi1541 source directory')
parser.add_argument('--vice-build',type=Path,required=True,help='existing GTK VICE build')
args = parser.parse_args()
with tempfile.TemporaryDirectory(prefix='dragon-wars-d64-pi1551-') as work:
    root = Path(work)
    for name in ('src','tests','tools'):
        shutil.copytree(args.pi1551/name,root/name,ignore=shutil.ignore_patterns('__pycache__'))
    (root/'uspi').mkdir()
    (root/'uspi/include').symlink_to((args.pi1551/'uspi/include').resolve(),target_is_directory=True)
    subprocess.run(['patch','-p1','-i',str(TESTS/'pi1551-disk-select.patch')],cwd=root,check=True)
    subprocess.run([sys.executable,str(root/'tools/build_browser_vice_test.py'),
                    '--vice-build',str(args.vice_build.resolve())],check=True)
    out = TESTS/'build/pi1551'
    (out/'build/vice-browser').mkdir(parents=True,exist_ok=True)
    (out/'tools').mkdir(exist_ok=True)
    for name in ('xplus4','build.json'):
        shutil.copy2(root/'build/vice-browser'/name,out/'build/vice-browser'/name)
    shutil.copy2(root/'tools/vice_session.py',out/'tools/vice_session.py')
