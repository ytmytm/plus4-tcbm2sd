#!/usr/bin/env python3
"""Exercise public startup, native editor keys, exact save bounds and game return."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import time

TESTS = Path(__file__).resolve().parent
SRC = TESTS.parent/'src'
sys.path.insert(0,str(SRC))
from build_d82 import offset, payload_sectors
from paragraph_screen import screen_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pi1551',type=Path,default=TESTS/'build/pi1551')
    parser.add_argument('--vice-data',type=Path,default=Path('/usr/local/share/vice'))
    args = parser.parse_args()
    sys.path.insert(0,str(args.pi1551/'tools'))
    from vice_session import Session, read_symbols
    out = TESTS/'build/startup-editor'
    out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').unlink(missing_ok=True)
    card = out/'card'
    card.mkdir(exist_ok=True)
    disk = card/'GAME.D82'
    shutil.copyfile(SRC/'dragon_wars.d82',disk)
    before = disk.read_bytes()
    caller = (TESTS/'boot.asm').read_text().replace('name: !text "GAME"','name: !text "DRAGON WARS"')
    (out/'boot.asm').write_text(caller)
    subprocess.run(['acme','-f','cbm','-l',str(out/'boot.labels'),'-o',str(out/'boot.prg'),str(out/'boot.asm')],check=True)
    labels = read_symbols(SRC/'editor.labels')
    startup = read_symbols(SRC/'startup.labels')
    m = Session(args.pi1551/'build/vice-browser/xplus4',args.vice_data,
                args.vice_data/'DRIVES/dos1551-318008-01.bin',out,
                env={'PI1551_TEST_ROOT':str(card),'PI1551_TEST_KEY_FILE':str(out/'key.txt')})
    sequence = 0
    table = bytes([20,13,0,0,0,0,0,64])+b'3WA4ZSE\x005RD6CFTX7YG8BHUV9IJ0MKON'+bytes([17])+b'PL'+bytes([145])+b'.:-,'+bytes([157])+b'*;'+bytes([29,27])+b'=+/1'+bytes([19,0])+b'2 '+bytes([0])+b'Q'+bytes([3])

    def stop(address,entry=None):
        m.command('delete')
        m.run_until(entry,[address],90)

    def key(char,address=0x104f):
        nonlocal sequence
        # Finish the preceding physical key release before another tap.
        m.command('delete')
        m.command('step 10000')
        index = table.index(ord(char))
        sequence += 1
        (out/'key.txt').write_text(f'{sequence} {index//8} {index%8}\n')
        m.command('delete')
        if address != 0x1010:
            # Let the matrix event reach polling loops before stopping them.
            # The small loader's one-shot entry must be armed immediately.
            m.command('g')
            time.sleep(.4)
            m.command('r')
        m.run_until(None,[address],180)

    def capture(name):
        if name in ('startup','returned-startup'):
            assert m.memory(0x0c00+15,11)==bytes(ord(c)&63 for c in 'DRAGON WARS')
            assert m.memory(0x0800+15,11)==b'\x71'*11
        if name in ('editor','attributes','skills','spells','inventory','item-library','saved'):
            assert 'PATCHED BY YTM/ELYSIUM' in editor_text()[:120], name
        m.command('delete')
        m.command('step 20000')
        m.command(f'screenshot "{out}/{name}.png" 2')

    def editor_text():
        raw = m.memory(0x6400,1000,'editor-screen.bin')
        return ''.join(chr((c&127)+64) if c&127 < 32 else chr(c&127) for c in raw)

    def numeric(value):
        for char in value:
            key(char,0x160c)
        key('\r',0x109f)

    def cursor():
        stop(labels['ScanRow'])
        position = m.memory(0xd1,3,'cursor-position.bin')
        expected = int.from_bytes(position[:2],'little')+position[2]-0x6400
        registers = m.command('m $ff0c $ff0d')
        match = re.search(r'>C:ff0c\s+([0-9a-f]{2})\s+([0-9a-f]{2})',registers,re.I)
        assert match, registers
        actual = ((int(match[1],16)&3)<<8)|int(match[2],16)
        assert actual==expected and actual<1000
        return actual

    try:
        m.command('g')
        time.sleep(.6)
        m.command('r')
        m.command(f'load "{out}/boot.prg" 0')
        stop(read_symbols(out/'boot.labels')['finished'],0x800)
        assert m.memory(0x6f0,1)==b'\xa5'
        stop(startup['MenuKey'],0x1010)
        capture('startup')
        # Physical E runs the disk-loaded editor and its depacker.
        startup_screen = m.memory(0x0c00,1000,'initial-screen.bin')
        key('E',0x100d)
        assert m.memory(0x0c00,1000,'editor-load-screen.bin')==startup_screen
        stop(labels['EditorStart'],0x100d)
        stop(0x104f)
        assert 'SJ OF AMOK' in editor_text()
        assert 'WRITE CURRENT SAVE' in editor_text()
        assert 'Q - RETURN TO LOADER' in editor_text()
        capture('editor')
        key('1',0x109f)
        key('A',0x160c)
        start = cursor()
        key('4',0x160c)
        assert cursor()==start+1
        key('9',0x160c)
        assert cursor()==start+2
        assert m.memory(0x6400+start,2)==b'49'
        key('\x14',0x160c)
        assert cursor()==start+1
        assert m.memory(0x6400+start,2)==b'4 '
        key('2',0x160c)
        assert cursor()==start+2
        assert m.memory(0x6400+start,2)==b'42'
        capture('attributes-entry')
        key('\r',0x109f)
        key('B',0x160c)
        numeric('43')
        assert m.memory(0x30cc,4)==bytes([42,42,43,43])
        capture('attributes')
        key('Z',0x171b)
        assert 'ARCANE LORE' in editor_text()
        capture('skills')
        key('Z',0x1b1b)
        capture('spells')
        key('Z',0x1e47)
        capture('inventory')
        key('X')
        # Built-in item library is browsed without file I/O.
        key('O',0x2edd)
        assert 'DRAGON STONE' in editor_text()
        capture('item-library')
        key('Z',0x2edd)
        assert 'HAND AXE' in editor_text()
        key('X')
        assert disk.read_bytes()==before
        key('S',labels['Confirm'])
        key('N')
        assert disk.read_bytes()==before
        key('S',labels['Confirm'])
        key('Y',labels['WaitKey'])
        assert 'SAVED AND VERIFIED' in editor_text()
        capture('saved')
        saved = disk.read_bytes()
        at = offset(*payload_sectors()[0xcd])+0xcc
        expected = bytearray(before)
        expected[at:at+4] = bytes([42,42,43,43])
        assert saved == expected, 'save modified bytes outside edited attributes'
        key(' ')
        # Read-back through the UI and discard an unsaved edit.
        key('R',labels['ReloadConfirm'])
        key('Y')
        assert m.memory(0x80cc,4)==bytes([42,42,43,43])
        key('1',0x109f)
        key('A',0x160c)
        numeric('44')
        assert m.memory(0x30cc,2)==bytes([44,44])
        key('Z',0x171b)
        key('A',0x160c)
        start = cursor()
        for char in '3':
            key(char,0x160c)
        assert cursor()==start+1
        assert m.memory(0x6400+start,1)==b'3'
        capture('skill-entry')
        key('\r',0x171b)
        assert 'ARCANE LORE:3' in editor_text()
        key('Z',0x1b1b)
        key('A',0x160c)
        key('1',0x160c)
        key('\r',0x1b1b)
        assert 'A-LOW MAGIC SPELLS :1 ' in editor_text()
        key('I',0x160c)
        start = cursor()
        for char in '123456':
            key(char,0x160c)
        assert cursor()==start+6
        assert m.memory(0x6400+start,6)==b'123456'
        capture('gold-entry')
        key('\r',0x1b1b)
        assert '123456' in editor_text()
        capture('unsaved-skill-spell-gold')
        key('Z',0x1e47)
        key('M',0x2d62)
        key('B',0x1e47)
        assert 'DRAGON STONE' in editor_text()
        capture('unsaved-item-assignment')
        key('X')
        key('Q',labels['QuitConfirm'])
        key('N')
        assert disk.read_bytes()==saved
        key('Q',labels['QuitConfirm'])
        key('Y',0x1010)
        returned = m.memory(0x0c00,1000,'loader-load-screen.bin')
        for word in ('SEARCHING','LOADING'):
            assert bytes(ord(c)&63 for c in word) not in returned
        stop(startup['MenuKey'],0x1010)
        assert disk.read_bytes()==saved
        capture('returned-startup')
        startup_screen = m.memory(0x0c00,1000,'returned-screen.bin')
        key('S',0x100d)
        assert m.memory(0x0c00,1000,'game-load-screen.bin')==startup_screen
        stop(0x8026,0x100d)
        # Start the original intro, then use its physical Space key.
        key(' ',0x4d41)
        capture('native-game-menu')
        for char in 'c6g':
            stop(0x4d41)
            m.command(f'> da {ord(char)|128:02x}')
            stop(0x4d41)
        overview = screen_text(m.memory(0x6000,8000,'native-overview.bin'),
                               (SRC/'bins/subs0500.bin').read_bytes())
        assert 'Valar' in overview and 'tr:42 Dex:43' in overview, overview
        capture('native-edited-overview')
        assert disk.read_bytes()==saved
        (out/'results.json').write_text(json.dumps(dict(
            image_sha256=hashlib.sha256(before).hexdigest(),
            physical_startup=True,editor_fields=True,item_library=True,
            cancel_unchanged=True,save_changed_bytes=4,
            unsaved_quit_unchanged=True,return_to_original_intro=True,native_edited_attributes=[42,43]),indent=2)+'\n')
        print('PASS: startup, original editor UI, exact four-byte save, discard and game return.',flush=True)
    finally:
        m.close()


if __name__ == '__main__':
    main()
