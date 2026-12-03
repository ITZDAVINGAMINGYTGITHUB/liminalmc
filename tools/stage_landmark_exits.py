"""Wire explicitly mapped exit landmarks after validating both saved landings."""
import argparse
import json
import math
from pathlib import Path

from audit_world import World, measure

EXITS = {
    'level_3': {
        'Exit marker Level 4 / Elevator':4, 'Exit marker Level 5 / Elevator':5,
        'Exit marker Level 31 / Wooden door':31, 'Exit marker Level 69 / Parked car':69,
        'Exit marker Level 19 / Roof trapdoor':19, 'Exit marker Level 2 / PIPES door':2,
        'Exit marker Level 17 / Rare noclip':17, 'Exit marker Level 309 / Rare noclip':309,
        'Exit marker Level 96 / Rare noclip':96,
    },
    'level_34': {
        'Level 9 crawl exit marker':9, 'Level 138 ladder marker':138,
        'Level 35 grate ladder marker':35, 'Level 348 flood marker':348,
        'Level 386 door marker':386,
    },
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server',type=Path)
    parser.add_argument('stage',type=Path)
    args=parser.parse_args()
    def read(name):
        return json.loads((args.server/name).read_text(encoding='utf8'))

    world=World(args.server)
    registry={r['id']:r for r in read('level_registry.json') if not r.get('preferred')}
    arrivals=read('tools/playable.json')
    routes=read('portal_registry.json')
    enabled=routes['enabled']
    pack=args.server/'world/datapacks/LiminalMC-Core/data/liminalmc/function'
    gate=(pack/'gate.mcfunction').read_text(encoding='utf8').splitlines()
    pulse=(pack/'pulse.mcfunction').read_text(encoding='utf8').splitlines()
    hints, missing=[],[]
    for source,labels in EXITS.items():
        for label,number in labels.items():
            target=f'level_{number}'
            origin=registry[source]['landmarks'][label]
            if target not in arrivals:
                missing.append({'source':source,'label':label,'destination':target})
                continue
            if not (pack/f'travel/{target}.mcfunction').is_file():
                raise ValueError(f'Missing travel function for {target}')
            if not all(measure(world,p)['dry_landing_candidate'] for p in (origin,arrivals[target])):
                raise ValueError(f'Unsafe exit or arrival {source} to {target}')
            if any(math.dist(origin,row['pos'])<=4 for row in enabled):
                raise ValueError(f'Overlapping gate at {origin}')
            point=' '.join(map(str,origin))
            gate.append(f'execute positioned {point} if entity @s[distance=..2] run return run function liminalmc:travel/{target}')
            title=json.dumps({'text':f'Level {number} exit  |  /trigger lm_gate','color':'aqua'})
            hints.append(f'execute in minecraft:overworld positioned {point} run title @a[distance=..2] actionbar {title}')
            enabled.append({'site':f'{source}_exit_{number}','destination':target,'pos':origin,
                            'label':label,'source_level':source})
    pulse.append('function liminalmc:landmark_exit_hints')
    args.stage.mkdir(exist_ok=True,parents=True)
    for name,lines in (('gate',gate),('pulse',pulse),('landmark_exit_hints',hints)):
        (args.stage/(name+'.mcfunction')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    for name,value in (('portal_registry',routes),('unavailable',missing)):
        (args.stage/(name+'.json')).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(f'{len(hints)} exits staged, {len(missing)} destination builds missing',flush=True)


if __name__=='__main__':
    main()

