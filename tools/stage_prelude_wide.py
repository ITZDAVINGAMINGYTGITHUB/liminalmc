"""Extend the Prelude palette through the first 160 × 160 blocks."""
from collections import Counter
import argparse
import json
from pathlib import Path
from audit_world import World

LOW=11400064
HIGH=11400223
MATERIALS=((49,'yellow_wool','brown_wool'),
           (51,'yellow_terracotta','stripped_birch_wood[axis=y]'),
           (52,'yellow_terracotta','stripped_birch_wood[axis=y]'),
           (53,'end_stone_bricks','smooth_sandstone'),
           (54,'sea_lantern','ochre_froglight[axis=y]'))


def plan(world):
    return {(x,y,z):after for x in range(LOW,HIGH+1) for z in range(LOW,HIGH+1)
            for y,before,after in MATERIALS if world.block(x,y,z)==before}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('server',type=Path)
    p.add_argument('stage',type=Path)
    a=p.parse_args()
    edits=plan(World(a.server))
    if not edits:
        raise ValueError('No baseline palette matches')
    folder=a.stage/'LiminalMC-Quality/data/liminalmc_quality/function'
    folder.mkdir(exist_ok=True,parents=True)
    lines=[f'execute in minecraft:overworld run fill {LOW} {y} {LOW} {HIGH} {y} {HIGH} minecraft:{after} replace minecraft:{before}'
           for y,before,after in MATERIALS]
    (folder/'prelude_wide_apply.mcfunction').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (a.stage/'prelude-wide-repair.json').write_text(json.dumps([[*pos,after] for pos,after in edits.items()])+'\n',encoding='utf8')
    print(len(edits),'matching blocks',dict(Counter(edits.values())),flush=True)


if __name__=='__main__':
    main()

