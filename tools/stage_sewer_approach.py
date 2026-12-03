"""Extend the low Level 34 ceiling along the dry sewer approach."""
from collections import defaultdict
from pathlib import Path
import sys
from audit_world import AIR,World
from stage_room_repairs import emit

LEFT,RIGHT=16434033,16434039
START,END=16434035,16434078
Y=42

def plan(world):
    groups=defaultdict(dict)
    for z in range(START,END+1):
        for x in range(16434035,16434038):
            if world.block(x,38,z)!='deepslate_bricks' or any(world.block(x,y,z) not in AIR for y in (39,40,41)):
                raise ValueError(f'Unsafe or changed sewer walkway at {x},{z}')
        for x in range(LEFT,RIGHT+1):
            before=world.block(x,Y,z)
            if before not in AIR or not any(world.block(x,y,z) not in AIR|{'unknown'} for y in range(43,49)):
                raise ValueError(f'Unexpected roof profile at {x},{z}')
            after='ochre_froglight[axis=y]' if x==16434036 and (z-START)%9==3 else 'deepslate_bricks'
            groups[x//16,z//16][x,Y,z]=(before,after)
    return list(groups.values())

if __name__=='__main__':
    server,stage=map(Path,sys.argv[1:])
    groups=plan(World(server))
    emit(stage/'LiminalMC-Quality/data/liminalmc_quality/function','sewer_approach',groups)
    print(sum(map(len,groups)),'blocks staged over',END-START+1,'blocks of existing 3-wide dry walkway',flush=True)

