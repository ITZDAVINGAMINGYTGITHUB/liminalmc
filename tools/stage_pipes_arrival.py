"""Stage a lit ceiling over the enclosed Level 2 entrance chamber."""
import argparse
from pathlib import Path

from audit_world import AIR, World
from stage_room_repairs import emit

AREA = (15000027,15000027,15000037,15000037)


def plan(world):
    x1,z1,x2,z2=AREA
    edits={}
    for x in range(x1,x2+1):
        for z in range(z1,z2+1):
            if world.block(x,57,z) not in AIR:
                continue
            roof=next((y for y in range(60,67)
                       if world.block(x,y,z) not in AIR|{'unknown'}),None)
            if roof is None:
                raise ValueError(f'No enclosing roof at {x},{z}')
            panel=x in (15000030,15000034) and z in (15000029,15000035)
            edits[x,57,z]=(world.block(x,57,z),'sea_lantern' if panel else 'polished_andesite')
    if (15000032,57,15000032) not in edits:
        raise ValueError('Arrival ceiling differs from baseline')
    return edits


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('server',type=Path)
    p.add_argument('stage',type=Path)
    args=p.parse_args()
    edits=plan(World(args.server))
    emit(args.stage/'LiminalMC-Quality/data/liminalmc_quality/function','pipes_arrival',[edits])
    print(f'{len(edits)} guarded Level 2 ceiling edits',flush=True)

