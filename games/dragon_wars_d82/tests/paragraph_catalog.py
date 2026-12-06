"""Exercise every reader page in xplus4 after the native map-event test."""
import json
import re

from paragraph_screen import expected_pages, screen_text, verify_page


def check_catalog(m, src, out):
    symbols = dict(re.findall(r'\.label (\w+)=\$([0-9a-f]+)',
                              (src/'dragon_wars-tcbmfast.sym').read_text()))
    pending = int(symbols['pending'],16)
    entry = int(symbols['ParagraphInput'],16)
    subs = (src/'bins/subs0500.bin').read_bytes()
    pages = expected_pages(src)
    # The small test caller runs in TED bitmap padding. The actual hooks, code,
    # index and streams are fetched from the mounted game or its executable.
    start = 0x7fe0
    stop = start+3
    saved = m.memory(start,6)
    m.command(f'> {start:04x} 20 {entry&255:02x} {entry>>8:02x} 4c {stop&255:02x} {stop>>8:02x}')
    count = 0
    try:
        for n in range(1,148):
            m.command(f'> {pending:04x} {n:02x}')
            m.run_until(start,[0x4d41],60)
            m.command('delete')
            for i in range(1,len(pages[n])+1):
                rendered = screen_text(m.memory(0x6000,8000,'catalog-bitmap.bin'),subs)
                verify_page(rendered,n,i,pages)
                count += 1
                last = i==len(pages[n])
                m.command('> da eb' if last else '> da ec')
                m.run_until(None,[stop if last else 0x4d41],60)
                m.command('delete')
            assert m.memory(0xd00,1024)==subs[0x800:0xc00]
            (out/'catalog-progress.json').write_text(json.dumps(dict(paragraph=n,pages=count))+'\n')
        return count
    finally:
        m.command(f'> {pending:04x} 00')
        m.command(f'> {start:04x} '+saved.hex(' '))
