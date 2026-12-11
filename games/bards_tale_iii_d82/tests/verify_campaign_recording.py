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
assert trace[0]['label']=='restore-prompt'
assert trace[1]['label']=='refugee-camp' and trace[1]['keys']==['N']
assert [row['label'] for row in trace[2:8]]==[f'member-{n}' for n in range(1,7)]
assert trace[8]['label']=='assisted-party'

corrections=records('recording-key-corrections.jsonl')
speed_inputs=records('keyboard-speed.jsonl')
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
          'native-arboria-turn-in','native-crystal-lens','native-smokey-lens',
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
    assert [row['statue'] for row in successful]==[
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
    assert any(memory[0x3a40:0x3f40]), 'Missing ending text in the TED bitmap'
    allowed_writes={(0xb5,1)}
    for base in (0x3e00,0x3e80,0x3f00,0x3f80,0xbf00,0xbf80,0x1f80):
        allowed_writes.update(
            (base+offset,length) for offset,length in
            ((0x10,5),(0x1d,4),(0x21,8),(0x25,2),(0x2d,1),(0x54,9),(0x5c,2),(0x66,1),(0x69,1))
        )
    for row in records('monitor-late-campaign.jsonl'):
        for command in row['command'].splitlines():
            if command.startswith('> '):
                _,address,*payload=command.split()
                assert (int(address[1:],16),len(payload)) in allowed_writes,command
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
