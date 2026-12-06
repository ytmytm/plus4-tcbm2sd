#!/usr/bin/env python3
"""Replay redone's campaign on a disposable D82 using a stock 64 KiB Plus/4."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

from paragraph_screen import expected_pages, screen_text, verify_page

TESTS = Path(__file__).resolve().parent
SRC = TESTS.parent / 'src'
sys.path.insert(0, str(SRC))
from build_d82 import offset, payload_sectors

CHAPTERS = ('magan', 'underworld-lansk', 'lansk-mudtoad', 'mudtoad-boots',
            'boots-magan', 'magan-nisir', 'nisir-navigation', 'namtar-nisir',
            'namtar-ending')
POLL = 0x4d41
THE_END = '29d9248a8ccacfdf60ca39d78fd2449886038af79470a33c401a702e41f9b105'
# Native victory at the pit, the fall, Purgatory, and the peaceful world.
EPILOGUE = (
    'ba44ea267d53e2d2ac03431027a24dcba4a3592bc566e7f811e34fb1d5d0d25a',
    '801a0b0631dc00364e216b39e97951c2c63ed2d7d7d3c6ec61398facbddea337',
    '46f0fd1de8cacd2dd3d65c9734992444b991235c9117322b27a46a9afdd0ea93',
    'f85aced8439e5ad9d618082b2a775287d2ebb721998776dece7beaa628d291de',
)


def prepare_disk(start_reu, path):
    image = bytearray((SRC/'dragon_wars-d82.d82').read_bytes())
    original_hash = hashlib.sha256(image).hexdigest()
    save = start_reu.read_bytes()[0x1cd00:0x20e00]
    if len(save) != 16640:
        raise ValueError('incomplete redone start save')
    layout = payload_sectors()
    for page in range(65):
        at = offset(*layout[0xcd+page])
        image[at:at+256] = save[page*256:(page+1)*256]
    path.write_bytes(image)
    return dict(image_sha256=original_hash, save_sha256=hashlib.sha256(save).hexdigest())


def boot(m, out, read_symbols):
    boot_prg = out/'boot.prg'
    labels = out/'boot.labels'
    subprocess.run(['acme', '-f', 'cbm', '-l', str(labels), '-o', str(boot_prg),
                    str(TESTS/'boot.asm')], check=True)
    m.command('g')
    time.sleep(.6)
    m.command('r')
    m.command(f'load "{boot_prg}" 0')
    m.run_until(0x0800, [read_symbols(labels)['finished']], 90)
    m.command('delete')
    assert m.memory(0x6f0, 1) == b'\xa5'
    m.run_until(0x100d, [0x8026], 90)
    m.command('delete')
    (out/'key.txt').write_text('1 7 4\n')
    m.run_until(None, [POLL], 120)


class Replay:
    def __init__(self, m, out, moves):
        self.m = m
        self.out = out
        self.moves = moves
        self.font = (SRC/'bins/subs0500.bin').read_bytes()
        self.pages = set()
        self.texts = expected_pages(SRC)

    def screen(self):
        path = self.out/'bitmap.bin'
        self.m.command(f'bsave "{path}" 0 $6000 $7f3f')
        return screen_text(path.read_bytes(), self.font)

    def state(self):
        reply = self.m.command('m f500 f503')
        match = re.search(r'>C:f500\s+((?:[\da-f]{2} ){3}[\da-f]{2})', reply)
        return list(bytes.fromhex(match[1]))

    def key(self, key):
        value = {'_': 0x9b, '=': 0x8d}.get(key, ord(key.lower()) | 128)
        self.m.command(f'> da {value:02x}')
        self.m.sock.sendall(b'x\n')
        self.m.sock.settimeout(120)
        response = b''
        while not response.endswith(b'(C:$4d41) '):
            chunk = self.m.sock.recv(16384)
            if not chunk:
                raise RuntimeError('VICE disconnected during input')
            response += chunk

    def record(self, **fields):
        self.moves.write(json.dumps(fields)+'\n')
        self.moves.flush()

    def combat(self, screen):
        for _ in range(160):
            text = screen.lower().replace('·', ' ')
            if 'will the party:' in text:
                key = 'a' if 'advance ahead' in text else 'q'
            elif 'choose:' in text and 'attack' in text:
                key = 'a'
            elif 'choose:' in text and 'dodge enemies' in text:
                key = 'd'
            elif 'target' in text:
                key = 'a'
            elif 'use these commands?' in text:
                key = 'y'
            elif 'experience' in text and 'press <--' in text:
                self.key('_')
                return self.screen()
            elif 'muskels' in text:
                key = ' '
            else:
                raise ValueError(('unexpected combat prompt', screen))
            self.key(key)
            screen = self.screen()
            self.record(combat=key, screen=screen)
        raise RuntimeError('combat did not finish')

    def finish_spell_battle(self, screen):
        # Damage and survival vary with the native RNG. A recorded victory
        # can take an extra round even with the same four characters.
        for _ in range(100):
            if 'experience' in screen and 'Press <--' in screen:
                return screen
            if 'Press <--' in screen or screen.startswith(('Magan Underworld','Depths of Nisir')):
                raise ValueError(('unexpected victory prompt',screen))
            if 'Will the party:' in screen:
                key = 'f'
            elif 'choose:' in screen and 'Cast spell' in screen:
                for key in 'cscw500=':
                    self.key(key)
                screen = self.screen()
                self.record(extra_spell='Wrath of Mithras 500', screen=screen)
                continue
            elif 'choose:' in screen and 'Dodge enemies' in screen:
                key = 'd'
            elif 'Use these commands?' in screen:
                key = 'y'
            elif 'Muskels' in screen:
                key = ' '
            else:
                raise ValueError(('unexpected boss prompt', screen))
            self.key(key)
            screen = self.screen()
            self.record(extra_key=key, screen=screen)
        raise RuntimeError('spell battle did not finish')

    def chapter(self, name, rows):
        for index, row in enumerate(rows):
            assert self.state() == row['before'], (name, index, 'before')
            current = self.screen()
            if (row.get('manual_combat') and 'experience' in current and 'Press <--' in current
                    and 'experience' not in row['prompt']):
                assert row['before'] == row['after']
                self.record(chapter=name,index=index,skip='already won',state=row['before'])
                continue
            if 'gained a level!' in row['prompt'] and 'gained a level!' not in current:
                assert row['before'] == row['after']
                self.record(chapter=name, index=index, skip='level-up absent', state=row['before'])
                continue
            if 'gained a level!' in current and 'gained a level!' not in row['prompt']:
                self.key('_')
            if 'Air Element, choose:' in row['prompt'] and 'Use these commands?' in current:
                self.record(chapter=name,index=index,skip='summon unavailable',state=row['before'])
                continue
            self.key(row['key'])
            screen = self.screen()
            recorded_world = row['result'].startswith(('Magan Underworld','Depths of Nisir'))
            if 'will the party:' in screen.lower() and (not row.get('manual_combat') or recorded_world):
                screen = self.combat(screen)
            if 'Use these commands?' in row['result'] and 'Air Element, choose:' in screen:
                self.key('d')
                screen = self.screen()
                self.record(summon='d',screen=screen)
            if row.get('manual_combat') and 'experience' in row['result'] and 'Press <--' in row['result']:
                screen = self.finish_spell_battle(screen)
            state = self.state()
            if (state[:3] == row['after'][:3] and state[3] != row['after'][3]
                    and 'The floor moved!' in screen):
                for _ in range((row['after'][3]-state[3]) % 4):
                    self.key('l')
                    self.record(turn='l', state=self.state())
                state, screen = self.state(), self.screen()
            self.record(chapter=name, index=index, key=row['key'], state=state, screen=screen)
            assert state == row['after'], (name, index, state, screen)
            page = re.search(r'Paragraph (\d+) / (\d+)', row['result'])
            if page:
                verify_page(screen, int(page[1]), int(page[2]), self.texts)
                if page.groups() not in self.pages:
                    self.pages.add(page.groups())
                    self.m.command(f'screenshot "{self.out}/paragraph-{page[1]}-{page[2]}.png" 2')
            if name == 'namtar-ending' and index >= 168:
                frame = self.out/f'epilogue-{index-167}'
                bitmap = (self.out/'bitmap.bin').read_bytes()
                assert hashlib.sha256(bitmap).hexdigest() == EPILOGUE[index-168], frame
                frame.with_suffix('.bin').write_bytes(bitmap)
                self.m.command('delete')
                self.m.command('step 20000')
                self.m.run_until(None, [POLL], 20)
                self.m.command(f'screenshot "{frame}.png" 2')
        self.m.command(f'screenshot "{self.out}/{name}.png" 2')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--routes', type=Path, required=True, help='redone loader/playthrough')
    parser.add_argument('--start-reu', type=Path, required=True, help='redone playthrough/start/start.reu')
    parser.add_argument('--pi1551', type=Path, default=Path('/mnt/batibat/Maciejdev/plus4/Pi1551/Pi1541'))
    parser.add_argument('--vice-data', type=Path, default=Path('/usr/local/share/vice'))
    args = parser.parse_args()
    sys.path.insert(0, str(args.pi1551/'tools'))
    from vice_session import Session, read_symbols
    build = TESTS/'build'
    build.mkdir(exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix='campaign-', dir=build))
    card = out/'card'
    card.mkdir()
    report = prepare_disk(args.start_reu, card/'GAME.D82')
    print(out, flush=True)
    m = Session(args.pi1551/'build/vice-browser/xplus4', args.vice_data,
                args.vice_data/'DRIVES/dos1551-318008-01.bin', out,
                env={'PI1551_TEST_ROOT': str(card), 'PI1551_TEST_KEY_FILE': str(out/'key.txt')})
    try:
        boot(m, out, read_symbols)
        with (out/'moves.jsonl').open('w') as moves:
            replay = Replay(m, out, moves)
            replay.key('c')
            assert replay.state() == [13,20,1,2] and 'Muskels' in replay.screen()
            report['chapters'] = []
            for name in CHAPTERS:
                rows = json.loads((args.routes/(name+'.json')).read_text())
                replay.chapter(name, rows)
                report['chapters'].append(name)
                report['pages'] = sorted(replay.pages)
                (out/'progress.json').write_text(json.dumps(report, indent=2)+'\n')
                print(name, flush=True)
            replay.key(' ')
            bitmap = m.memory(0x6000, 8000, 'the-end.bin')
            assert hashlib.sha256(bitmap).hexdigest() == THE_END
            m.command('delete')
            m.command('step 20000')
            m.command(f'screenshot "{out}/the-end.png" 2')
            report['the_end_sha256'] = THE_END
            report['epilogue_bitmaps_sha256'] = EPILOGUE
            (out/'results.json').write_text(json.dumps(report, indent=2)+'\n')
    finally:
        m.close()


if __name__ == '__main__':
    main()
