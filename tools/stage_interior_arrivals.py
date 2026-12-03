"""Stage bounded, reversible interior ceiling panels at verified arrivals."""
from pathlib import Path
import argparse
from audit_world import AIR, World, measure
from stage_room_repairs import emit

SITES = (
    ('electrical_aisle', (29200006,59,29200016), (-2,2,-4,6), 8, 4,'polished_andesite'),
    ('hotel_arrival', (23240160,50,23240224), (-6,6,-5,5), 17, 5,'dark_oak_planks'),
    ('sewer_arrival', (16434036,39,16434027), (-3,3,-3,7), 8, 3,'deepslate_bricks'),
)


def plan(world,site):
    name,(x,y,z),(left,right,front,back),before,after,material=site
    if measure(world,(x,y,z))['clearance_up_to_24']!=before:
        raise ValueError(f'{name}: arrival ceiling differs from baseline')
    edits={}
    for dx in range(left,right+1):
        for dz in range(front,back+1):
            cx,cz=x+dx,z+dz
            if world.block(cx,y+after,cz) not in AIR:
                continue
            roof=next((h for h in range(after+1,before+5)
                       if world.block(cx,y+h,cz) not in AIR),None)
            if roof is None or world.block(cx,y+roof,cz)=='unknown':
                continue
            light=dx in (-2,0,2) and dz%5==0
            pos=(cx,y+after,cz)
            edits[pos]=(world.block(*pos),'ochre_froglight[axis=y]' if light else material)
    if (x,y+after,z) not in edits:
        raise ValueError(f'{name}: no enclosed ceiling at arrival')
    return edits


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('server',type=Path)
    p.add_argument('stage',type=Path)
    a=p.parse_args()
    w=World(a.server)
    for site in SITES:
        edits=plan(w,site)
        emit(a.stage/'LiminalMC-Quality/data/liminalmc_quality/function',site[0],[edits])
        print(site[0],len(edits))

