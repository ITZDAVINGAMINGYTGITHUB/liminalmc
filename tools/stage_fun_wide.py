"""Find remaining exact Level Fun furniture matches across the full footprint."""
import argparse
import json
from pathlib import Path
from audit_world import World
from stage_room_repairs import chairs,tables,emit


def plan(world):
    xs=range(17600000,17600960)
    zs=range(17600000,17600960)
    edits=chairs(world,xs,zs)
    groups=[]
    for (x,y,z),(_,new) in edits.items():
        if not new.startswith('warped_stairs'):
            continue
        step=1 if 'east' in new else -1
        groups.append({p:v for p,v in edits.items()
                       if p[0] in (x,x+step) and p[2] in (z,z+1)})
    chair_count=len(groups)
    groups.extend(tables(world,xs,zs))
    return chair_count,groups


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server',type=Path)
    parser.add_argument('stage',type=Path)
    a=parser.parse_args()
    chairs,groups=plan(World(a.server))
    print(chairs,'chairs and',len(groups)-chairs,'tables',flush=True)
    if not groups:
        return
    folder=a.stage/'LiminalMC-Quality/data/liminalmc_quality/function'
    emit(folder,'fun_wide',groups)
    payload=[[[*pos],list(pair)] for group in groups for pos,pair in group.items()]
    (a.stage/'fun-wide-repair.json').write_text(json.dumps(payload)+'\n',encoding='utf8')
    lines=[]
    for i,group in enumerate(groups):
        xs,_,zs=zip(*group)
        box=f'{min(xs)} {min(zs)} {max(xs)} {max(zs)}'
        lines += [f'execute in minecraft:overworld run forceload add {box}',
                  '# liminal-pause 0.7',
                  f'execute in minecraft:overworld run function liminalmc_quality:fun_wide/apply_{i}_guard',
                  f'execute in minecraft:overworld run forceload remove {box}']
    (a.stage/'fun-wide-commands.txt').write_text('\n'.join(lines+['save-all flush','']),encoding='utf8')


if __name__=='__main__':
    main()

