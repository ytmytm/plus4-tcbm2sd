#!/usr/bin/env python3
"""Run the game against the production Pi1551 TCBM2SD backend, on a disposable D82."""
from pathlib import Path
import argparse,sys,subprocess,shutil,json,hashlib,time

ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--pi1551',type=Path,default=Path('/mnt/batibat/Maciejdev/plus4/Pi1551/Pi1541'))
p.add_argument('--vice-data',type=Path,default=Path('/usr/local/share/vice'))
p.add_argument('--rom',type=Path,default=Path('/usr/local/share/vice/DRIVES/dos1551-318008-01.bin'))
p.add_argument('--catalog',action='store_true',help='render and compare every numbered paragraph')
a=p.parse_args()
sys.path.insert(0,str(a.pi1551/'tools'))
from vice_session import Session,read_symbols
OUT=ROOT/'build'/('catalog' if a.catalog else 'run')
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'results.json').unlink(missing_ok=True)
if a.catalog:
    (OUT/'catalog-progress.json').unlink(missing_ok=True)
card=OUT/'card';card.mkdir(exist_ok=True)
disk=card/'GAME.D82';shutil.copyfile(ROOT/'../src/dragon_wars-d82.d82',disk)
source_hash=hashlib.sha256(disk.read_bytes()).hexdigest()
(OUT/'key.txt').unlink(missing_ok=True)
boot=OUT/'boot.prg';labels=OUT/'boot.labels'
subprocess.run(['acme','-f','cbm','-l',str(labels),'-o',str(boot),str(ROOT/'boot.asm')],check=True)
def start_emulator():
    return Session(a.pi1551/'build/vice-browser/xplus4',a.vice_data,a.rom,OUT,env=dict(PI1551_TEST_ROOT=str(card),PI1551_TEST_KEY_FILE=str(OUT/'key.txt')))

m=start_emulator()
try:
    # Let the real ROM initialize before the test caller uses KERNAL vectors.
    m.command('g');time.sleep(.5);m.command('r')
    m.command(f'load "{boot}" 0')
    m.run_until(0x0800,[read_symbols(labels)['finished']],60)
    marker=m.memory(0x6f0,2)
    assert marker[0]==0xa5,('KERNAL LOAD failed',marker.hex())
    original=(ROOT/'../src/dragon_wars-d82-exo.prg').read_bytes()
    assert m.memory(0x1001,len(original)-2)==original[2:]
    m.command('delete')
    m.run_until(0x100d,[0xc02a],60)
    m.command('delete')
    print('PASS: mounted D82, actual KERNAL/TCBM LOAD, exact executable and SFX entry to original intro.',flush=True)
    sys.path.insert(0,str(ROOT/'../src'))
    from build_d82 import native_sectors,payload_sectors,offset,d64_sectors
    native=native_sectors();dest=payload_sectors()
    sources=[(ROOT/f'../src/dragon_wars_{side+1}.d64').read_bytes() for side in range(5)]
    def abi(side,block,operation,data=None,address=0x5600):
        if data is not None:
            path=OUT/'sector.prg';path.write_bytes(address.to_bytes(2,'little')+data)
            m.command(f'load "{path}" 0')
        m.command('> $f5df '+f'{side:02x}')
        m.command('> $d5 '+f'{operation:02x} {address&255:02x} {address>>8:02x} {block&255:02x} {block>>8:02x}')
        m.command('> $0300 78 a9 00 8d 3f ff 20 9f ff 4c 09 03')
        m.run_until(0x0300,[0x0309],20)
        m.command('delete')
        assert m.memory(0xd8,2)==block.to_bytes(2,'little')
        return m.memory(address,256)
    probes=[(side,b) for side in range(5) for b in (0,1,0xcd,663,664,682)]
    # Both sides of every D82 zone and the reserved DOS-track gap.
    for i in range(1,len(dest)):
        if dest[i][0]!=dest[i-1][0] and (dest[i][0] in (40,54,65,78,117,131,142)):
            probes.extend([divmod(i-1,683),divmod(i,683)])
    probes=sorted(set(probes))
    n=len(probes)*256
    reserved=m.memory(0xc800,n,'probe-reserved.bin')
    (OUT/'probes.inc').write_text('probe_count='+str(len(probes))+'\n'+
        'sides: !byte '+','.join(str(side) for side,block in probes)+'\n'+
        'blocks_lo: !byte '+','.join(str(block&255) for side,block in probes)+'\n'+
        'blocks_hi: !byte '+','.join(str(block>>8) for side,block in probes)+'\n')
    probe=OUT/'probe.prg';probe_labels=OUT/'probe.labels'
    subprocess.run(['acme','-f','cbm','-l',str(probe_labels),'-o',str(probe),str(ROOT/'probe.asm')],cwd=OUT,check=True)
    m.command(f'load "{probe}" 0')
    m.run_until(0x0300,[read_symbols(probe_labels)['finished']],30)
    m.command('delete')
    results=m.memory(0xc800,n,'probe-results.bin')
    for i,(side,block) in enumerate(probes):
        src=offset(*native[block],d64_sectors)
        assert results[i*256:(i+1)*256]==sources[side][src:src+256],(side,block)
    restore=OUT/'restore.prg';restore.write_bytes(b'\x00\xc8'+reserved)
    m.command(f'load "{restore}" 0')
    before=disk.read_bytes();saved=abi(0,0xcd,1)
    edited=bytes(v^0x5a for v in saved)
    abi(0,0xcd,2,edited)
    assert abi(0,0xcd,1)==edited
    changed=disk.read_bytes();at=offset(*dest[0xcd])
    assert changed[:at]==before[:at] and changed[at+256:]==before[at+256:]
    assert changed[at:at+256]==edited
    # The final payload byte stays on DIO until the Plus/4 observes ACK.
    # These four byte values are also TCBM commands when the bus is idle.
    for tail in range(0x81, 0x85):
        pattern = edited[:-1] + bytes([tail])
        abi(0,0xcd,2,pattern)
        assert abi(0,0xcd,1)==pattern
    abi(0,0xcd,2,saved)
    assert disk.read_bytes()==before
    print(f'PASS: U0 reads for {len(set(probes))} boundary sectors across all five sides; U0 write/readback changes exactly one save sector; restore exact.',flush=True)
    # Restore native side before the original intro initializes game state.
    m.command('> $f5df 00')
    m.run_until(0xc02a,[0x8026],30)
    m.command('delete')
    m.command(f'screenshot "{OUT / "intro.png"}" 2')
    (OUT/'key.txt').write_text('1 7 4\n')
    m.run_until(None,[0xc061],30)
    m.command('delete')
    m.run_until(None,[0x4d41],60)
    m.command('delete')
    m.command(f'screenshot "{OUT / "game.png"}" 2')
    print('PASS: Space exits original intro and game reaches its native keyboard poll using only mounted D82.',flush=True)
    # Native pending-key ABI: Begin, confirm, then accept the displayed party.
    for step,key in enumerate((0xe2,0xf9,0xe2)):
        m.command(f'> $da {key:02x}')
        m.run_until(None,[0x4d41],60)
        m.command('delete')
        m.command(f'screenshot "{OUT / ("new-game-"+str(step)+".png")}" 2')
    # Finish several TED frames before inspecting the newly drawn scene.
    m.command('step 20000')
    state=m.memory(0xf500,4,'purgatory-state.bin')
    assert state==bytes([13,20,1,2]),('new game state',state.hex())
    m.command(f'screenshot "{OUT / "purgatory.png"}" 2')
    print('PASS: native Begin-new-game flow reaches Purgatory at Y=13, X=20, region=1, facing=2.',flush=True)
    from paragraph_screen import screen_text
    subs=(ROOT/'../src/bins/subs0500.bin').read_bytes()

    def bitmap():
        return m.memory(0x6000,8000,'paragraph-bitmap.bin')

    def at_key():
        m.run_until(None,[0x4d41],60)
        m.command('delete')

    def game_key(value):
        m.command(f'> $da {value:02x}')
        at_key()
        m.command('step 20000')
        at_key()

    at_key()
    for _ in range(2):
        assert 'Press <--' in screen_text(bitmap(),subs)
        game_key(0x9b)
    # Position fixture only. Walking north executes the original map script.
    m.command('> $f500 0e 14 01 00')
    game_key(0xe9)
    first=bitmap()
    assert 'Paragraph 14 / 1' in screen_text(first,subs)
    assert 'Your knowledge of city lore' in screen_text(first,subs)
    assert m.memory(0xf500,4)==bytes([15,20,1,0])
    # Exercise the TED matrix for all navigation, with a new sequence per key.
    # Run freely until the IRQ has scanned and released the emulated key.
    def matrix(sequence,row,column,expected):
        (OUT/'key.txt').write_text(f'{sequence} {row} {column}\n')
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            m.command('g')
            time.sleep(.4)
            m.command('r')
            if expected in screen_text(bitmap(),subs):
                at_key()
                return
        raise AssertionError(('physical key',row,column,expected,screen_text(bitmap(),subs)))

    def capture_reader(name):
        m.command('step 20000')
        at_key()
        m.command(f'screenshot "{OUT/name}" 2')

    matrix(2,5,2,'Paragraph 14 / 2')
    assert 'Graffiti is scrawled' in screen_text(bitmap(),subs)
    capture_reader('purgatory-paragraph-14-page-2.png')
    matrix(3,4,2,'Paragraph 14 / 1')
    capture_reader('purgatory-paragraph-14.png')
    assert bitmap()==first
    matrix(4,6,3,'Paragraph 14 / 2')
    matrix(5,6,0,'Paragraph 14 / 1')
    assert bitmap()==first
    matrix(6,4,5,'Warrior')
    assert m.memory(0x4ca6,1)==b'\x95'
    assert 'Paragraph 14 /' not in screen_text(bitmap(),subs)
    assert m.memory(0xd00,1024)==subs[0x800:0xc00]
    assert disk.read_bytes()==before
    print('PASS: native paragraph 14 event, physical J/L, cursor keys and K, exact first-page and SUBS1 restoration.',flush=True)
    catalog_pages=0
    if a.catalog:
        from paragraph_catalog import check_catalog
        catalog_pages=check_catalog(m,ROOT.parent/'src',OUT)
        assert disk.read_bytes()==before
        print(f'PASS: all 147 paragraphs, {catalog_pages} complete screens from mounted D82.',flush=True)
    if not a.catalog:
        game_key(0xf3)  # S, then Yes in the native save dialog
        assert 'Yes' in screen_text(bitmap(),subs)
        game_key(0xf9)
        saved=disk.read_bytes()
        changed={i for i in range(len(saved)//256)
                 if saved[i*256:(i+1)*256]!=before[i*256:(i+1)*256]}
        allowed={offset(*dest[b])//256 for b in range(0xcd,0x10e)}
        assert changed and changed<=allowed, ('native save sectors',changed-allowed)
        m.close()
        (OUT/'monitor.json').replace(OUT/'monitor-before-save-restart.json')
        (OUT/'key.txt').unlink(missing_ok=True)
        m=start_emulator()
        m.command('g');time.sleep(.6);m.command('r')
        m.command(f'load "{boot}" 0')
        m.run_until(0x0800,[read_symbols(labels)['finished']],90)
        assert m.memory(0x6f0,1)==b'\xa5'
        m.command('delete')
        m.run_until(0x100d,[0x8026],60)
        m.command('delete')
        (OUT/'key.txt').write_text('1 7 4\n')
        at_key()
        game_key(0xe3)  # Continue in a fresh emulator with the same SD card
        assert m.memory(0xf500,4)==bytes([15,20,1,0])
        # Continue re-enters the saved tile and runs its original event again.
        assert 'Paragraph 14 / 1' in screen_text(bitmap(),subs)
        game_key(0xeb)
        assert 'Warrior' in screen_text(bitmap(),subs)
        before=saved
        print(f'PASS: native Save to {len(changed)} changed sectors, cold Continue at Y=15 X=20.',flush=True)
    # Four SUBS1 pages have a sector-aligned copy on side 0. Exercise the
    # read-only overlay recovery after gameplay so the probe can use scratch RAM.
    base=0x0d00
    reference=(ROOT/'../src/bins/subs0500.bin').read_bytes()[0x800:0xc00]
    assert m.memory(base,1024,'subs-before.bin')==reference
    for page in range(4):
        addr=base+256*page
        m.command(f'f ${addr:04x} ${addr+255:04x} 55')
        assert m.memory(addr,256)==bytes([0x55])*256
    for page in range(4):
        abi(0,0x4a+page,1,address=base+256*page)
    assert m.memory(base,1024,'subs-after.bin')==reference
    assert disk.read_bytes()==before
    print('PASS: four SUBS1 pages restored from mounted D82 after overwrite in Purgatory.',flush=True)
    (OUT/'results.json').write_text(json.dumps(dict(image_sha256=source_hash,backend=str(a.pi1551/'build/vice-browser/xplus4'),kernal_load_exact=True,sector_read_probes=len(set(probes)),sector_write_exact=True,command_valued_write_tails=[129,130,131,132],intro_to_game=True,new_game_purgatory=True,native_save_continue=not a.catalog,catalog_pages=catalog_pages,paragraph14_matrix=True,subs_pages_restored=4),indent=2)+'\n')
finally:
    m.close()
