"""Fit office screens to the Level 4 arrival and verify adjacent corridors."""
from collections import deque
from pathlib import Path
import sys
from audit_world import AIR, World
from stage_room_repairs import emit

ARRIVAL=(-275680,102,-99296)
X,Y,Z=ARRIVAL
FLOORS={'gray_wool','light_gray_wool','white_concrete','gray_concrete'}
BOUND=12


def reachable(world, edits):
    def standing(dx,dz):
        x,z=X+dx,Z+dz
        return (world.block(x,Y-1,z) in FLOORS
                and all(edits.get((x,y,z),('',world.block(x,y,z)))[1] in AIR
                        for y in (Y,Y+1)))

    assert standing(0,0)
    cells={(0,0)}
    queue=deque(cells)
    while queue:
        x,z=queue.popleft()
        for pos in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if max(map(abs,pos))<=BOUND and pos not in cells and standing(*pos):
                cells.add(pos)
                queue.append(pos)
    return cells


def plan(world):
    edits={}
    for dx in (-5,5):
        for dz in (-1,0,1):
            for dy,material in enumerate(('gray_concrete','white_stained_glass','white_concrete')):
                pos=(X+dx,Y+dy,Z+dz)
                if world.block(*pos)!='air':
                    raise ValueError(f'Occupied screen block {pos}')
                if world.block(pos[0],Y-1,pos[2]) not in FLOORS:
                    raise ValueError(f'Missing screen support {pos}')
                edits[pos]=('air',material)
    before=reachable(world,{})
    after=reachable(world,edits)
    removed={(x-X,z-Z) for x,y,z in edits if y==Y}
    if not all(any(pos[axis]==sign*BOUND for pos in before)
               for axis in (0,1) for sign in (-1,1)):
        raise ValueError('Expected four connected corridor approaches')
    if before-removed!=after:
        raise ValueError('Screens would cut off standing positions or a corridor')
    return edits


if __name__=='__main__':
    server,stage=map(Path,sys.argv[1:])
    edits=plan(World(server))
    emit(stage/'LiminalMC-Quality/data/liminalmc_quality/function','office_screens',[edits])
    print(len(edits),'screen blocks. All four corridor approaches remain connected.',flush=True)

