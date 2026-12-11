#!/usr/bin/env python3
"""Patch the native victory resource on a Dragon Wars boot D64 for TED."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
TED = ROOT.parent/'dragon_wars_d82/src'
sys.path.insert(0,str(TED))
from ending import START, apply_ending


def sectors():
    counts = [21]*17+[19]*7+[18]*6+[17]*5
    tracks = []
    offset = 0
    for track,count in enumerate(counts,1):
        tracks.append([offset+sector*256 for sector in range(count)])
        offset += count*256
    return [at for track in range(35) if track!=17 for at in tracks[track]]+tracks[17][::-1]


def patch(image,driver):
    assert len(image)==174848, 'Expected a 35-track D64 without an error table'
    layout = sectors()
    native = bytearray(b''.join(image[at:at+256] for at in layout))
    assert native[START+11:START+17]==bytes.fromhex('20ce81208581'), 'Expected the original C64 ending'
    apply_ending(native,driver)
    result = bytearray(image)
    for block,at in enumerate(layout):
        result[at:at+256] = native[block*256:(block+1)*256]
    return bytes(result)


def ips(before,after):
    result = bytearray(b'PATCH')
    at = 0
    while at<len(before):
        if before[at]==after[at]:
            at += 1
            continue
        end = at+1
        while end<len(before) and end-at<65535 and before[end]!=after[end]:
            end += 1
        result += at.to_bytes(3,'big')+(end-at).to_bytes(2,'big')+after[at:end]
        at = end
    return result+b'EOF'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--ips',type=Path,help='also write an IPS patch for the input image')
    args = parser.parse_args()
    if args.input.resolve()==args.output.resolve():
        parser.error('input and output must be different files')
    before = args.input.read_bytes()
    with tempfile.TemporaryDirectory() as work:
        driver = Path(work)/'ending.bin'
        subprocess.run(['acme','-f','plain','-o',str(driver),str(TED/'ending.asm')],check=True)
        after = patch(before,driver.read_bytes())
    args.output.write_bytes(after)
    if args.ips:
        args.ips.write_bytes(ips(before,after))
    print(f'{args.output}: {sum(a!=b for a,b in zip(before,after))} changed bytes; original preserved')


if __name__=='__main__':
    main()
