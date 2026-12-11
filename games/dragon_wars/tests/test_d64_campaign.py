#!/usr/bin/env python3
"""Replay the D82/redone route against five D64s and the native TED ending."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import tempfile

TESTS = Path(__file__).resolve().parent
GAMES = TESTS.parents[1]
sys.path.insert(0,str(GAMES/'dragon_wars_d82/tests'))
from test_campaign import CHAPTERS, EPILOGUE, POLL, THE_END, Replay
sys.path.insert(0,str(TESTS.parent))
from patch_ending import sectors


class D64Replay(Replay):
    def record(self,**fields):
        chapter=fields.get('chapter','')
        if chapter.startswith('d64-'):
            fields['chapter']=chapter[4:]
            index=fields['index']
            if fields['chapter']=='namtar-ending' and index==167:
                self.m.command(f'dump "{self.out}/before-ending.vsf"')
            if fields['chapter']=='namtar-ending' and index>=168:
                bitmap=(self.out/'bitmap.bin').read_bytes()
                assert hashlib.sha256(bitmap).hexdigest()==EPILOGUE[index-168]
                mode=self.m.command('m $ff06 $ff06')
                assert int(re.search(r'>C:ff06\s+([0-9a-f]{2})',mode,re.I)[1],16)==0x3b
                # Allow TED to finish a complete frame before capturing it.
                self.frame()
                frame=self.out/f'epilogue-{index-167}'
                frame.with_suffix('.bin').write_bytes(bitmap)
                self.m.command(f'dump "{frame}.vsf"')
                self.m.command(f'screenshot "{frame}.png" 2')
        super().record(**fields)

    def frame(self):
        self.m.command('condition 1 if RL == $10')
        self.resume()
        self.m.command('condition 1 if RL >= $0')

    def mount(self,side):
        self.mount_file.write_text(f'DISK{side+1}.D64\n')
        self.record(mount=side+1)

    def screen(self):
        if self.cached_screen is None:
            self.cached_screen=super().screen()
        return self.cached_screen

    def resume(self):
        while True:
            self.m.sock.sendall(b'x\n')
            self.m.sock.settimeout(120)
            response=b''
            while not response.endswith(b'(C:$4d41) '):
                try:
                    chunk=self.m.sock.recv(16384)
                except TimeoutError:
                    (self.out/'input-timeout.txt').write_bytes(response)
                    raise
                if not chunk:raise RuntimeError('VICE disconnected during input')
                response+=chunk
            self.cached_screen=None
            prompt=re.search(r'Please insert side ([1-5])',self.screen())
            if not prompt:return
            self.mount(int(prompt[1])-1)
            self.m.command('> da 9b')

    def key(self,key):
        if key=='PARAGRAPH_ACK':
            if 'Press <--' not in self.screen():
                return
            key='_'
        value={'_':0x9b,'=':0x8d}.get(key,ord(key.lower())|128)
        self.m.command(f'> da {value:02x}')
        self.resume()


class Native1551Replay(D64Replay):
    def mount(self,side):
        self.m.command(f'attach "{self.out}/card/DISK{side+1}.D64" 8')
        self.record(mount=side+1)


def rows_for_d64(rows):
    result = []
    for row in rows:
        row = dict(row)
        before = re.search(r'Paragraph (\d+) /',row['prompt'])
        after = re.search(r'Paragraph (\d+) /',row['result'])
        if before:
            assert row['before']==row['after']
            if after:
                continue  # Reader page navigation does not exist on D64.
            row['key']='PARAGRAPH_ACK'
            row['prompt']=f'Read paragraph {before[1]}.'
        if after:
            row['result'] = f'Read paragraph {after[1]}.'
        result.append(row)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--routes',type=Path,required=True)
    parser.add_argument('--start-save',type=Path,required=True,help='16640-byte prepared native save')
    parser.add_argument('--chapters',nargs='+',choices=CHAPTERS,default=CHAPTERS)
    parser.add_argument('--pi1551',type=Path,default=TESTS/'build/pi1551')
    parser.add_argument('--native-1551',action='store_true',help='test the original loader with an unmodified VICE 1551')
    parser.add_argument('--vice',type=Path,default=Path('/usr/local/bin/xplus4'))
    args = parser.parse_args()
    sys.path.insert(0,str(args.pi1551/'tools'))
    from vice_session import Session,read_symbols
    out=Path(tempfile.mkdtemp(prefix='dragon-wars-d64-campaign-'))
    suffix='campaign' if tuple(args.chapters)==CHAPTERS else 'campaign-'+'-'.join(args.chapters)
    if args.native_1551:
        suffix='1551-'+suffix
    published=TESTS/'build'/suffix
    published.mkdir(parents=True,exist_ok=True)
    (published/'results.json').unlink(missing_ok=True)
    print(out,flush=True)
    card = out/'card'
    card.mkdir(exist_ok=True)
    original = TESTS.parent/'src'/('dragon_wars_1-fixed-ending.d64' if args.native_1551 else 'dragon_wars-tcbmfast.d64')
    disk = bytearray(original.read_bytes())
    save = args.start_save.read_bytes()
    assert len(save)==16640
    layout = sectors()
    for page in range(65):
        at = layout[0xcd+page]
        disk[at:at+256] = save[page*256:(page+1)*256]
    (card/'DISK1.D64').write_bytes(disk)
    for side in range(2,6):
        shutil.copyfile(TESTS.parent/f'src/dragon_wars_{side}.d64',card/f'DISK{side}.D64')
    (out/'mount.txt').write_text('DISK1.D64\n')
    boot = (GAMES/'dragon_wars_d82/tests/boot.asm').read_text()
    boot = boot.replace('CD:GAME.D82','CD:DISK1.D64').replace('name: !text "GAME"','name: !text "DRAGON WARS"')
    boot = boot[:boot.index('    lda #mount_end-mount')]+boot[boot.index('    lda #name_end-name'):]
    (out/'boot.asm').write_text(boot)
    subprocess.run(['acme','-f','cbm','-l',str(out/'boot.labels'),'-o',str(out/'boot.prg'),str(out/'boot.asm')],check=True)
    if args.native_1551:
        from native_1551 import Native1551Session
        m=Native1551Session(args.vice,card,out)
    else:
        m = Session(args.pi1551/'build/vice-browser/xplus4',Path('/usr/local/share/vice'),
                Path('/usr/local/share/vice/DRIVES/dos1551-318008-01.bin'),out,
                env={'PI1551_TEST_ROOT':str(card),'PI1551_TEST_KEY_FILE':str(out/'key.txt'),
                     'PI1551_TEST_MOUNT_FILE':str(out/'mount.txt')})
    try:
        m.command('g');time.sleep(.6);m.command('r')
        m.command(f'load "{out}/boot.prg" 0')
        if args.native_1551:
            # Original $0265 autostart reads the rest of the file itself.
            # $1827 is the TCBM/1551 branch, before B-E starts the drive code.
            hit=m.run_until(0x800,[0x1827,0x1834],180)
            assert hit==0x1827, 'The original loader did not detect a 1551'
            m.command('delete')
            m.run_until(None,[0x8026],180)
            assert m.memory(0x5600,3)==bytes.fromhex('8de0fe')
            m.command(f'screenshot "{out}/original-intro.png" 2')
        else:
            m.run_until(0x800,[read_symbols(out/'boot.labels')['finished']],120)
            assert m.memory(0x6f0,1)==b'\xa5'
            m.command('delete')
            m.run_until(0x100d,[0x8026],120)
        m.command('delete')
        if args.native_1551:
            # Supply Space after the matrix scan, preserving the intro's
            # cleanup and its return address on the original stack.
            assert m.memory(0x8038,4)==bytes.fromhex('48205280')
            m.command('r a=$00')
            m.command('r pc=$8038')
        else:
            (out/'key.txt').write_text('1 7 4\n')
        m.command(f'break ${POLL:04x}')
        report = dict(image_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                      start_save_sha256=hashlib.sha256(save).hexdigest(),chapters=[],
                      loader='original 1551' if args.native_1551 else 'TCBM2SD',
                      emulator=str(args.vice) if args.native_1551 else str(args.pi1551/'build/vice-browser/xplus4'))
        with (out/'moves.jsonl').open('w') as moves:
            replay = (Native1551Replay if args.native_1551 else D64Replay)(m,out,moves)
            replay.mount_file=out/'mount.txt'
            replay.resume()
            replay.key('c')
            first=json.loads((args.routes/(args.chapters[0]+'.json')).read_text())[0]
            if 'Press <--' in replay.screen() and 'Press <--' not in first['prompt']:
                replay.key('_')
            assert replay.state()==first['before'] and 'Muskels' in replay.screen()
            for name in args.chapters:
                rows = rows_for_d64(json.loads((args.routes/(name+'.json')).read_text()))
                # Keep the native input checkpoint in place between ending
                # scenes; screenshots must not advance past its LDA $DA.
                replay.chapter('d64-'+name,rows)
                report['chapters'].append(name)
                (out/'progress.json').write_text(json.dumps(report,indent=2)+'\n')
                print(name,flush=True)
            replay.key(' ')
            bitmap = m.memory(0x6000,8000,'the-end.bin')
            assert hashlib.sha256(bitmap).hexdigest()==THE_END
            replay.frame()
            m.command('delete')
            m.command(f'screenshot "{out}/the-end.png" 2')
            report.update(the_end_sha256=THE_END,epilogue_bitmaps_sha256=EPILOGUE)
            (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
            print(f'PASS: D64 replay ({len(args.chapters)} chapters), four TED epilogue scenes and The End.',flush=True)
    finally:
        m.close()
        for name in ('key.txt','mount.txt'):
            (published/name).unlink(missing_ok=True)
        shutil.copytree(out,published,dirs_exist_ok=True)
        shutil.rmtree(out)


if __name__=='__main__':
    main()
