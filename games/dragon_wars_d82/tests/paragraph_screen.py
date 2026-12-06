"""Decode the native TED bitmap using the game's packed four-pixel font."""
from functools import lru_cache


def glyph(subs, code):
    start = 0x400 + (code & 126) * 4
    shift = 4 if code & 1 else 0
    return bytes(subs[0x720 + ((n >> shift) & 15)] for n in subs[start:start+8])


@lru_cache(maxsize=1)
def glyphs(subs):
    result = {}
    for code in range(32, 127):
        pixels = glyph(subs, code)
        for invert in (0, 255):
            result.setdefault(bytes(n ^ invert for n in pixels), chr(code))
    return result


def screen_text(bitmap, subs):
    font = glyphs(subs)
    rows = (''.join(font.get(bitmap[x:x+8], '·') for x in range(y, y+320, 8))
            for y in range(0, 8000, 320))
    return ' '.join(' '.join(row.strip('· ') for row in rows).split())


def expected_pages(src):
    import gzip
    from paragraphs import encode, read_paragraphs

    subs = (src/'bins/subs0500.bin').read_bytes()
    font = glyphs(subs)
    # The bitmap cannot distinguish some pairs of glyphs, such as S and 5.
    chars = {v: font[glyph(subs, v)] for v in range(32, 127)}
    with gzip.open(src/'paragraphs.sgml.gz', 'rt', encoding='ascii') as source:
        entries = read_paragraphs(source.read())
    pages = {}
    for number, body in entries.items():
        parts = encode(body)[:-1].split(b'\x01')
        pages[number] = [' '.join(''.join(chars[v & 127] if v != 0x8d else ' '
                                         for v in part).split()) for part in parts]
    return pages


def verify_page(screen, number, page, pages):
    header = f'Paragraph {number} / {page}'
    footer = 'J/LEFT L/RIGHT K:BACK'
    assert header in screen and footer in screen, (number, page, screen)
    body = screen.split(header, 1)[1].split(footer, 1)[0].strip()
    assert body == pages[number][page-1], (number, page, body)
