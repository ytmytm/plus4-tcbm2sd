"""Verify that the campaign evidence follows one party and the production D82."""
import argparse
import hashlib
import json
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('work', type=Path)
parser.add_argument('published', type=Path)
parser.add_argument('--finished', action='store_true')
args=parser.parse_args()
work=args.work

def records(name):
    with (work/name).open() as stream:
        return [json.loads(line) for line in stream]

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

trace=records('recording.jsonl')
images=[row['frame'] for row in trace]
assert images==[f'{index:04d}.png' for index in range(len(trace))]
assert all((work/'frames'/image).is_file() for image in images)
digest=sha256(args.published)
disk=work/'card'/'GAME.D82'
assert digest==trace[0]['image_sha256']
expected_disk=bytearray(args.published.read_bytes())
storage_sector=472064  # D82 track 67 sector 14, Character track 28 sector 14
reset = trace[0]['label'] == 'reset'
if reset:
    from vice_fixture import reset_image

    expected_disk = reset_image(expected_disk)
    assert hashlib.sha256(expected_disk).hexdigest() == trace[0]['reset_sha256']
    assert (work / 'reset.d82').read_bytes() == expected_disk
    assert expected_disk[storage_sector:storage_sector + 256] == bytes(256)
    # The elder puts the ten prizes in storage after Tarmitia.
    expected_disk[0x734f0:0x734fa] = bytes.fromhex('7b 7c 74 73 87 88 99 98 9d 9c')
    expected_disk[0x73df0:0x73dfa] = bytes.fromhex('ff 0a ff ff ff ff ff ff ff ff')
    assert (work / 'elder-storage.d82').read_bytes() == expected_disk
    assert trace[1]['label'] == 'refugee-camp' and not trace[1]['keys']
    for row, slot in zip(trace[2:8], (0, 1, 3, 2, 4, 5)):
        assert row['label'] == f'member-{slot}'
        assert row['keys'] == ['A'] + ['Down'] * slot + ['Return']
    assert not any(row['label']=='same-campaign-checkpoint-resumed' for row in trace)
else:
    assert trace[0]['label']=='restore-prompt'
    assert trace[1]['label']=='refugee-camp' and trace[1]['keys']==['N']
    assert [row['label'] for row in trace[2:8]]==[f'member-{n}' for n in range(1,7)]
withdrawals={0x7b:240,0x73:243,0x88:245,0x99:246,0x9d:248}
withdrawn={
    int(row['item'],16) for row in trace if row['label'].startswith('native-storage-take-')
}
if any(row['label']=='native-storage-pick-bow' and row['inventory'] for row in trace):
    withdrawn.add(0x7b)
for item in withdrawn:
    address=storage_sector+withdrawals[item]
    assert expected_disk[address]==item
    expected_disk[address]=0
assert disk.read_bytes()==expected_disk, 'Unexpected change to the mounted campaign image'
if reset:
    assert withdrawn == set(withdrawals)
assert trace[8]['label']=='assisted-party'

corrections=[] if reset else records('recording-key-corrections.jsonl')
speed_inputs=[] if reset else records('keyboard-speed.jsonl')
assert all(record['key']=='Down' and record['last_frame'] in images for record in speed_inputs)
for amendment in corrections:
    original=records(amendment['source_log'])[int(Path(amendment['source_frame']).stem)]
    assert original['keys']==amendment['keys']

for index,row in enumerate(trace):
    if row['label']=='same-campaign-checkpoint-resumed':
        assert row['source_frame']==trace[index-1]['frame']
        assert any(sha256(path)==row['checkpoint_sha256']
                   for path in work.glob('*.vsf')),row
required=['native-brilhasti-victory','native-valarian-artifacts',
          'elder-after-arboria' if reset else 'native-arboria-turn-in','native-crystal-lens','native-smokey-lens',
          'native-black-lens','native-lanatir-relics','native-gelidia-turn-in',
          'native-luce-ileg-lesson','luce-arrived','native-crystal-key',
          'native-dragon-blood','native-cyanis-triangle','native-rainbow-rose',
          'native-alliria-relics','native-lucencia-turn-in','native-kine-obra-lesson',
          'native-kinestia-arrival','native-hawkslayer-answer',
          'native-kinestia-right-key','native-kinestia-left-key',
          'native-workshop-right-lock','native-workshop-left-lock',
          'native-urmech-peace','native-ferofist-relics',
          'native-kinestia-turn-in','native-oluk-ecea-lesson','oluk-arrived',
          'native-tar-collected','native-dark-copse-tar','native-shadow-door',
          'native-shadow-lock','native-place-shadow-door','native-sceadus-demens',
          'native-sceadus-inner-demens','native-sceadu-wall-warp','sceadu-combat-exit',
          'native-sceadu-relics']
assert [row['rose'] for row in trace if row['label']=='native-alliria-rose-offering'] == [
    '91','92','93','94','95']
assert any(row.get('side')==3 for row in trace if row['label']=='native-kinestia-arrival')
if args.finished:
    required += [
        'native-tenebrosia-turn-in', 'native-aece-lesson', 'aece-arrived',
        'native-tarmitia-wasteland', 'native-tarmitia-hiroshima',
        'native-tarmitia-troy', 'native-tarmitia-nottingham',
        'native-tarmitia-stalingrad', 'native-tarmitia-rome',
        'native-tarmitia-kun-wang', 'native-tarmitia-return-wasteland',
        'native-tarmitia-return-berlin', 'native-werra-domain',
        'native-werra-battle-victory', 'native-werra-black-slayers-victory',
        'native-werra-shield', 'native-return-from-tarmitia',
        'native-malefia-quest', 'native-skara-storage-relics', 'evil-arrived',
        'native-hawkslayer-strifespear', 'native-malefia-statue-freed',
        'native-malefia-inner-gate-after-all-six',
        'native-malefia-priestess-victory', 'native-malefia-redbeard-victory',
        'native-tarjan-lair', 'native-tarjan-minions-victory',
        'native-tarjan-victory', 'native-ending',
    ]
    assert [row['answer'] for row in trace if row['label']=='native-tarmitia-ghost-answer']==[
        'SDIABM','SUSA-NO-O','ARES','ST. GEORGE','SVARAZIC','MARS','YEN-LO-WANG','TYR'
    ]
    # Treat native "Powerless" responses as rejected item uses.
    failures={failed for row in trace if row['label']=='native-malefia-item-user-correction'
              for failed in row['failed_attempts']}
    rejected=[]
    for frame in sorted(failures):
        index=int(Path(frame).stem)
        response,attempt=trace[index:index+2]
        assert response['label']==f"native-{attempt['statue']}-statue-dialogue"
        assert attempt['label']=='native-malefia-statue-freed'
        rejected.append(attempt['frame'])
    successful=[row for row in trace if row['label']=='native-malefia-statue-freed'
                and row['frame'] not in rejected]
    if reset:
        assert [row['statue'] for row in successful] == [
            'sceadu','ferofist','werra','alliria','valarian','lanatir'
        ]
        assert all(row['confirmed_fade'] for row in successful)
    else:
        assert [row['statue'] for row in successful] == [
            'sceadu','ferofist','alliria','lanatir','werra','valarian'
        ]
        assert all(row['confirmed_fade'] for row in successful[-2:])
    gate=next(row['frame'] for row in trace if row['label']=='native-malefia-inner-gate-after-all-six')
    assert all(row['frame']<gate for row in successful)
labels=[row['label'] for row in trace]
for label in required:
    assert label in labels,label
order=[labels.index(label) for label in required]
assert order==sorted(order),required
if args.finished:
    assert trace[-1]['label']=='native-ending'
    assert sha256(work/'native-ending.png')==sha256(work/'frames'/trace[-1]['frame'])
    assert (work/'native-ending.vsf').is_file()
    assert trace[-1]['script_page']==7 and trace[-1]['next_script_word']=='0000'
    memory=(work/'native-ending.ram').read_bytes()
    assert memory[0xb4a2]==7 and memory[0x9311:0x9313]==b'\x00\x00'
    if reset:
        assert [row['script_page'] for row in trace if row['label']=='tarjan-epilogue-scroll'] == list(range(1,8))
        # Page seven ends with the text area cleared. $3e00 starts the party.
        for page in range(1,7):
            bitmap = (work / f'epilogue-{page}.ram').read_bytes()
            assert bitmap[0xb4a2] == page and any(bitmap[0x3a40:0x3e00])
        assert memory == (work / 'epilogue-7.ram').read_bytes()
    else:
        assert any(memory[0x3a40:0x3f40]), 'Missing ending text in the TED bitmap'
    allowed_writes={(0xb5,1)}
    for base in (0x3e00,0x3e80,0x3f00,0x3f80,0xbf00,0xbf80,0x1f80):
        allowed_writes.update(
            (base+offset,length) for offset,length in
            ((0x10,5),(0x1d,4),(0x21,8),(0x25,2),(0x2d,1),(0x54,9),(0x5c,2),(0x66,1),(0x69,1))
        )
    if reset:
        allowed_writes.add((0x32,1))  # text speed
        monitor = json.loads((work / 'monitor.json').read_text())
        assert [row['command'] for row in monitor if row['command'].startswith('r pc=')][:2] == [
            'r pc=$0800', 'r pc=$100d'
        ]
        start = next(i for i,row in enumerate(monitor) if row['command']=='r pc=$100d')
        monitor = monitor[start+1:]
        assert not any(row['command'].startswith(('load ', 'bload ', 'undump ')) for row in monitor)
        codes = {'Return': 0x8d, 'Down': 0x95, 'Up': 0x88, 'Left arrow': 0x9b, 'Space': 0xa0}
        inputs = [int(row['command'].split()[2], 16) for row in monitor
                  if row['command'].startswith('> $b5 ')]
        keys = [key for row in trace for key in row['keys']]
        assert len(inputs) == len(keys)
        for key, code in zip(keys, inputs):
            if key in codes:
                assert code == codes[key]
            else:
                # The menus and movement routines use different letter cases.
                assert code in (ord(key.lower()) | 0x80, ord(key.upper()) | 0x80)
    else:
        monitor = records("monitor-late-campaign.jsonl")
        from test_campaign import KEY_CODES
        codes = dict(KEY_CODES, Up=0x88)
        keys = []
        frame = 0
        for row in monitor:
            command = row['command']
            if command.startswith('> $b5 '):
                keys.append(int(command.split()[2], 16))
            if command.startswith('screenshot ') and '/frames/' in command:
                assert Path(command.split('"')[1]).name == images[frame]
                expected = trace[frame]['keys']
                assert len(keys) == len(expected), frame
                for code, key in zip(keys, expected):
                    if key in codes:
                        assert code == codes[key], frame
                    else:
                        assert code in (ord(key.lower()) | 128, ord(key.upper()) | 128), frame
                keys.clear()
                frame += 1
        assert frame == len(trace) and not keys
    for row in monitor:
        for command in row['command'].splitlines():
            if command.startswith('> '):
                _,address,*payload=command.split()
                assert (int(address.lstrip("$"),16),len(payload)) in allowed_writes,command
            if command.startswith('r pc='):
                assert command[5:] in ('$9dc9','$9c18','$9b40','$9bff'),command
print(json.dumps({
    'image_sha256':digest,
    'mounted_image_sha256':sha256(disk),
    'native_storage_withdrawals':sorted(f'{item:02x}' for item in withdrawn),
    'frames':len(trace),
    'recorded_keys':sum(len(row['keys']) for row in trace),
    'corrected_keys':sum(len(row['keys']) for row in corrections),
    'physical_combat_speed_inputs':len(speed_inputs),
    'regions':len({row['region'] for row in trace}),
    'checkpoint_resumes':labels.count('same-campaign-checkpoint-resumed'),
    'milestones':{label:trace[index]['frame'] for label,index in zip(required,order)}
},indent=2))
