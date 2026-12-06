"""Translate the standalone C64 victory resource on native side zero for TED."""
from functools import lru_cache
from itertools import combinations

# The first ten bytes of the program at this logical (track-18-skipping) offset.
START = 0x111c6
SIGNATURE = bytes.fromhex('a9008d644d85daa98085')
# C64 palette indices to TED luminance and hue. Black and white are global.
TED = (0x00,0x71,0x32,0x63,0x44,0x45,0x26,0x67,
       0x48,0x28,0x52,0x21,0x41,0x65,0x56,0x51)
RGB = (0x000000,0xffffff,0x68372b,0x70a4b2,0x6f3d86,0x588d43,0x352879,0xb8c76f,
       0x6f4f25,0x433900,0x9a6759,0x444444,0x6c6c6c,0x9ad284,0x6c5eb5,0x959595)


def distance(a, b):
    return sum((((RGB[a] >> n) & 255) - ((RGB[b] >> n) & 255)) ** 2 for n in (0,8,16))


@lru_cache(maxsize=None)
def tile(raw):
    palette = (0, raw[8] >> 4, raw[8] & 15, raw[9] & 15)
    pixels = [palette[(v >> shift) & 3] for v in raw[:8] for shift in (6,4,2,0)]
    colors = sorted(set(pixels)-{0,1})
    # TED has two programmable colors per cell, plus global black and white.
    # For a tile with a third local color, minimize total squared pixel error.
    pairs = combinations(colors, 2) if len(colors) > 2 else [tuple((colors+[0,0])[:2])]
    def error(pair):
        return sum(min(distance(c, target) for target in (0,1,*pair)) for c in pixels)
    a, b = min(pairs, key=error)
    slots = (0,a,b,1)
    bits = [min(range(4), key=lambda i: distance(c, slots[i])) for c in palette]
    bitmap = bytes(sum(bits[(v >> n) & 3] << n for n in (6,4,2,0)) for v in raw[:8])
    return bitmap + bytes([((TED[a] & 15) << 4) | (TED[b] & 15),
                           (TED[a] >> 4) | (TED[b] & 0x70)])


def apply_ending(side, driver):
    """Side bytes in native block order, with the original 11 cell arrays."""
    assert side[START:START+len(SIGNATURE)] == SIGNATURE
    assert len(driver) <= 0x85c8-0x8185
    def patch(addr, data):
        offset = START + addr - 0x8000
        side[offset:offset+len(data)] = data
    # Redirect the original sequencer to the native IRQ, input and renderer.
    patch(0x800b, bytes.fromhex('208581eaeaea'))
    patch(0x8089, bytes.fromhex('20414d'))
    patch(0x808f, bytes.fromhex('4c8881'))
    patch(0x80c5, bytes.fromhex('4c8b81'))
    patch(0x8065, bytes.fromhex('eaeaea'))
    patch(0x8185, driver)
    for i in range(11):
        ptr = START + 0x16f + i*2
        offset = START + int.from_bytes(side[ptr:ptr+2], 'little') - 0x8000
        w,h,x,y = side[offset:offset+4]
        assert w and h and x+w <= 40 and y+h <= 25
        for pos in range(offset+4, offset+4+w*h*10, 10):
            raw = bytes(side[pos:pos+10])
            assert raw[9]  # all shipped tiles are opaque
            side[pos:pos+10] = tile(raw)
