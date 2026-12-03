"""Wire explicitly mapped exit landmarks after validating both saved landings."""
import argparse
import json
import math
from pathlib import Path

from audit_world import World, measure

# Exact manifest labels. Candidate and ambiguous labels are left for individual review.
EXITS = {
    'level_27': {'North staircase exit Level 11':11,'Stormstone exit Level 28':28},
    'level_324': {'Level 4 fire exit':4},
    'level_39': {'Level 213 Exit':213},
    'level_9': {'Level 10 wheat exit':10},
    'level_7': {'Level 8 exit airlock':8},
    'level_25': {'42. Emergency exit / Level 26':26},
    'level_308': {'Sea exit threshold / Level 7':7},
    'level_413': {'Beach / Level 48 exit marker':48},
    'level_605': {'Three-green fire exit to Level 213':213,'Cyan exit to Level 23':23},
    'level_69': {'Level 22 exit ramp marker':22},
    'level_98': {'Cellar / Level 64 exit':64},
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
    (hints, missing) = ((pack/'landmark_exit_hints.mcfunction').read_text(encoding='utf8').splitlines(),[])
    for source,labels in EXITS.items():
        for label,number in labels.items():
            target=f'level_{number}'
            origin=registry[source]['landmarks'][label]
            if target not in arrivals:
                missing.append({'source':source,'label':label,'destination':target})
                continue
            if not (pack/f'travel/{target}.mcfunction').is_file():
                raise ValueError(f'Missing travel function for {target}')
            origin=[math.floor(origin[0])+.5,origin[1],math.floor(origin[2])+.5]
            if not all(measure(world,p)['dry_landing_candidate'] for p in (origin,arrivals[target])):
                missing.append({'source':source,'label':label,'destination':target,'reason':'unsafe landing'})
                continue
            if any(math.dist(origin,row['pos'])<=4 for row in enabled):
                missing.append({'source':source,'label':label,'destination':target,'reason':'existing nearby gate'})
                continue
            point=' '.join(map(str,origin))
            gate.append(f'execute positioned {point} if entity @s[distance=..2] run return run function liminalmc:travel/{target}')
            title=json.dumps({'text':f'Level {number} exit  |  /trigger lm_gate','color':'aqua'})
            hints.append(f'execute in minecraft:overworld positioned {point} run title @a[distance=..2] actionbar {title}')
            enabled.append({'site':f'{source}_exit_{number}','destination':target,'pos':origin,
                            'label':label,'source_level':source})
    if 'function liminalmc:landmark_exit_hints' not in pulse:
        pulse.append('function liminalmc:landmark_exit_hints')
    args.stage.mkdir(exist_ok=True,parents=True)
    for name,lines in (('gate',gate),('pulse',pulse),('landmark_exit_hints',hints)):
        (args.stage/(name+'.mcfunction')).write_text('\n'.join(lines)+'\n',encoding='utf8')
    for name,value in (('portal_registry',routes),('unavailable',missing)):
        (args.stage/(name+'.json')).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(f'{len(hints)} total hinted exits, {len(missing)} skipped in this batch',flush=True)


if __name__=='__main__':
    main()


