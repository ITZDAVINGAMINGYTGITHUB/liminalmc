"""Stage a lower, lit arrival aisle inside the existing Level 1 shell."""
import sys
from pathlib import Path
from audit_world import AIR, World
from stage_room_repairs import emit

server,stage=map(Path,sys.argv[1:])
w=World(server)
edits={}
for z in range(9600009,9600030):
    for x in range(9600077,9600084):
        if w.block(x,106,z)!='air' or w.block(x,114,z) in AIR|{'unknown'}:
            raise ValueError(f'Aisle roof does not match measured baseline at {x},{z}')
        block='sea_lantern' if x==9600080 and z%5==2 else 'smooth_stone'
        edits[(x,106,z)]=('air',block)
directory=stage/'LiminalMC-Quality/data/liminalmc_quality/function'
emit(directory,'mires_arrival',[edits])
print(f'{len(edits)} blocks staged for Level 1, four blocks of walking clearance')

