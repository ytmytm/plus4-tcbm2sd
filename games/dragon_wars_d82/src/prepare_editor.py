"""Port SJ/Amok's supplied UI to TED and the mounted D82 current-save hooks."""
import hashlib
import re
from pathlib import Path
from py65.devices.mpu6502 import MPU
from build_d82 import payload_sectors

ROOT = Path(__file__).resolve().parent


def sectors():
    pairs = payload_sectors()[0xcd:0xd6]
    (ROOT/'editor-sectors.asm').write_text(
        'Tracks: !byte '+','.join(str(t) for t,s in pairs)+'\n'+
        'Sectors: !byte '+','.join(str(s) for t,s in pairs)+'\n')


def prepare():
    binary = (ROOT/'bins/editor-original.prg').read_bytes()
    assert hashlib.sha256(binary).hexdigest() == 'b5d266b577ec12314c43cb69f43380083e42e878439eb326f94e968c21017d90'
    cpu = MPU(pc=0x080b)
    start = int.from_bytes(binary[:2],'little')
    cpu.memory[start:start+len(binary)-2] = binary[2:]
    cpu.memory[1] = 0x37
    for _ in range(1000000):
        if cpu.pc >= 0xa000:
            break
        cpu.step()
    assert cpu.pc == 0xab1e
    ram = bytearray(cpu.memory)
    symbols = {name:int(value,16) for name,value in re.findall(
        r'^\s*(\w+)\s*=\s*\$([0-9a-f]+)',(ROOT/'editor.labels').read_text(),re.M|re.I)}
    def jump(at, name):
        address = symbols[name]
        ram[at:at+3] = bytes([0x4c,address&255,address>>8])
    # All ROM calls in the original UI use these rendering/input entries.
    targets = {0xab1e:'Print',0xbdcd:'PrintNumber',0xffd2:'PutChar',
               0xffe4:'GetKey',0xfff0:'Plot'}
    for at in range(0x1000,0x3000):
        if ram[at] not in (0x20,0x4c):
            continue
        target = int.from_bytes(ram[at+1:at+3],'little')
        if target in targets:
            address = symbols[targets[target]]
            ram[at+1:at+3] = address.to_bytes(2,'little')
    jump(0x1012,'EditorMenu')
    jump(0x1100,'TerminalInit')
    jump(0x2000,'Reload')
    jump(0x2200,'EditorSave')
    jump(0x1384,'EditorSave')
    jump(0x1350,'EditorKey')
    jump(0x1ad0,'PrintLong')
    # Original direct C64 screen writes become TED screen writes.
    for at in (0x1114,0x1117,0x111a,0x1374,0x1377,0x137a,0x137d,0x2e04):
        assert ram[at] == 0x9d, hex(at)
        address = int.from_bytes(ram[at+1:at+3],'little')
        assert 0x400 <= address < 0x800
        ram[at+1:at+3] = (address+0x6000).to_bytes(2,'little')
    # Every original UI page prints this shared title string.
    title = ("\x93       Dragon Wars character editor\r"
             "        (C) 1990 by SJ of Amok!\r"
             "        Patched by YTM/Elysium\r")
    encoded_title = bytes(ord(c)|128 if 'A'<=c<='Z' else
                          ord(c)-32 if 'a'<=c<='z' else ord(c) for c in title)
    assert len(encoded_title) < 0xa9e-0xa32
    ram[0xa32:0xa9e] = encoded_title.ljust(0xa9e-0xa32,b'\0')
    # Preserve the three header/credit rows, as in the reference editor.
    for at in (0x1374,0x1377,0x137a):
        assert ram[at+1] == 0x50
        ram[at+1] = 0x78
    # The original import/export library keys are disabled in EditorKey.
    # The bundled item browser remains available through the selected character.
    text = b'\r      S - WRITE CURRENT SAVE\r      R - RELOAD CURRENT SAVE\r      Q - RETURN TO LOADER\0'
    assert len(text)<=0x0a32-0x09d4
    ram[0x09d4:0x0a32] = text.ljust(0x0a32-0x09d4,b'\0')
    library_help = b"\r\r    O - BROWSE BUILT-IN ITEM LIBRARY\0"
    ram[0x2a16:0x2a8e] = library_help.ljust(120,b'\0')
    items = (ROOT/'bins/editor-items.prg').read_bytes()
    address = int.from_bytes(items[:2],'little')
    assert address == 0x4000
    ram[address:address+len(items)-2] = items[2:]
    runtime = (ROOT/'editor.bin').read_bytes()
    ram[0xa000:0xa000+len(runtime)] = runtime
    (ROOT/'editor-raw.prg').write_bytes(b'\x00\x08'+ram[0x800:0xa000+len(runtime)])


if __name__ == '__main__':
    import sys
    sectors() if '--sectors' in sys.argv else prepare()
