#!/usr/bin/env python3
"""Execute the assembled mapper for every native sector, including disk 2's tail."""
import re
from paragraphs import paragraph_data
from py65.devices.mpu6502 import MPU
from build_d82 import ROOT, payload_sectors, native_side, offset, bam_entry

labels = {name: int(value, 16) for name, value in
          re.findall(r'\.label (\w+)=\$([0-9a-f]+)',
                     (ROOT / 'dragon_wars-tcbmfast.sym').read_text())}
prg = (ROOT / 'dragon_wars-d82.prg').read_bytes()
start = int.from_bytes(prg[:2], 'little')
cpu = MPU()
cpu.memory[start:start + len(prg) - 2] = prg[2:]
cpu.memory[0xff20:0xff3e] = cpu.memory[0x9f20:0x9f3e]
cpu.memory[0xff40:0x10000] = cpu.memory[0x9f40:0xa000]
image = (ROOT / 'dragon_wars-d82.d82').read_bytes()
sources = [native_side(side) for side in range(5)]
paragraphs = paragraph_data(ROOT)
sectors = payload_sectors(5 * 683 + len(paragraphs) // 256)
for index, expected in enumerate(sectors):
    side, block = divmod(index, 683)
    cpu.memory[0xf5df] = side
    cpu.memory[0xd8:0xda] = [block & 255, block >> 8]
    cpu.pc = labels['MapBlock']
    cpu.sp = 0xff
    cpu.stPushWord(0x02ff)
    for _ in range(5000):
        if cpu.pc == 0x0300:
            break
        cpu.step()
    else:
        raise AssertionError('mapper did not return')
    actual = cpu.memory[labels['Track']], cpu.memory[labels['Sector']]
    assert actual == expected, (side, block, actual, expected)
    assert cpu.memory[0xd8:0xda] == [block & 255, block >> 8]
    if side == 5:
        expected_bytes = paragraphs[block*256:(block+1)*256]
    else:
        src = block * 256
        expected_bytes = sources[side][src:src+256]
    dst = offset(*actual)
    assert image[dst:dst+256] == expected_bytes
    entry = bam_entry(actual[0])
    assert not image[entry + 1 + actual[1] // 8] & (1 << (actual[1] % 8))
print('PASS: assembled 6502 mapper, all native and paragraph sectors, exact source bytes, BAM and native block preservation.')
