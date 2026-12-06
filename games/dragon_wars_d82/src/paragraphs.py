"""Encode the redone transcription for the native 36-column reader."""
import gzip
import re
import textwrap

WIDTH = 36
LINES = 16

def read_paragraphs(source):
    parts = re.split(r"<sect1>(\d+)\s*", source)[1:]
    paragraphs = {}
    for number, body in zip(parts[::2], parts[1::2]):
        number = int(number)
        if number in paragraphs:
            raise ValueError(f"duplicate paragraph {number}")
        body = re.split(r"<sect>|</article>", body)[0]
        body = re.sub(r"</?(?:p|quote)>", "", body)
        body = body.replace("``", '"').replace("''", '"')
        if "<" in body or ">" in body:
            raise ValueError(f"unhandled SGML in paragraph {number}")
        paragraphs[number] = body.strip()
    if set(paragraphs) != set(range(1, 148)):
        raise ValueError("expected exactly paragraphs 1 through 147")
    return paragraphs


def encode(body):
    lines = []
    for block in re.split(r"\n\s*\n", body):
        if lines:
            lines.append("")
        lines.extend(textwrap.wrap(" ".join(block.split()), WIDTH,
                                   break_long_words=True, break_on_hyphens=False))
    output = bytearray()
    for start in range(0, len(lines), LINES):
        if start:
            output.append(1)  # Wait and clear before the next page.
        for index, line in enumerate(lines[start:start + LINES]):
            if index:
                output.append(0x8D)
            for char in line:
                if not 32 <= ord(char) <= 126:
                    raise ValueError(f"unsupported character {char!r}")
                output.append(ord(char) | 0x80)
    output.append(0)
    return output


def paragraph_data(root):
    with gzip.open(root/'paragraphs.sgml.gz', 'rt', encoding='ascii') as source:
        entries = read_paragraphs(source.read())
    overlay = (root/'paragraph-reader.bin').read_bytes()
    if len(overlay) > 768:
        raise ValueError('reader overlaps sector buffer')
    data = bytearray(overlay.ljust(6 * 256, b'\0'))
    for number, body in sorted(entries.items()):
        sector = len(data) // 256
        data[4 * 256 + number] = sector & 255
        data[5 * 256 + number] = sector >> 8
        data.extend(encode(body))
        data.extend(bytes(-len(data) % 256))
    return data
