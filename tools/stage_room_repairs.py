"""Generate guarded repairs for measured, repeated geometry in saved Paper chunks."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from audit_world import World


def prelude(world):
    edits = {}
    for x in range(11400114, 11400159):
        for z in range(11400114, 11400159):
            for y, before, after in (
                (49, "yellow_wool", "light_gray_wool" if (x + 3*z) % 19 == 0 else "brown_wool"),
                (51, "yellow_terracotta", "stripped_birch_wood[axis=y]"),
                (52, "yellow_terracotta", "stripped_birch_wood[axis=y]"),
                (53, "end_stone_bricks", "smooth_sandstone"),
                (54, "sea_lantern", "ochre_froglight[axis=y]"),
            ):
                pos = (x, y, z)
                if world.block(*pos) == before:
                    edits[pos] = before, after
    return edits


def components(points):
    while points:
        first = min(points)
        points.remove(first)
        pending = [first]
        group = {first}
        while pending:
            x, z = pending.pop()
            for next_point in ((x-1,z), (x+1,z), (x,z-1), (x,z+1)):
                if next_point in points:
                    points.remove(next_point)
                    group.add(next_point)
                    pending.append(next_point)
        yield group


def chairs(world, xs, zs):
    edits = {}
    for x in xs:
        for z in zs:
            if any((x+dx,y,z+dz) in edits for dx in (-1,0,1)
                   for y in range(33,37) for dz in (0,1)):
                continue
            for step, face in ((1,"east"),(-1,"west")):
                # Two rows wide with a two-block seat and a four-block back.
                back = [(x,y,z+dz) for y in range(33,37) for dz in (0,1)]
                seat = [(x+step,y,z+dz) for y in (33,34) for dz in (0,1)]
                clear = [(x+step,y,z+dz) for y in (35,36) for dz in (0,1)]
                if (all(world.block(*pos) == "blue_concrete" for pos in back+seat)
                    and all(world.block(*pos) == "air" for pos in clear)
                    and all(world.block(x+dx,32,z+dz) in {"green_wool","lime_wool"}
                            for dx in (0, step) for dz in (0,1))
                    and world.block(x,33,z-1) == world.block(x,33,z+2) == "air"):
                    replacement = f"warped_stairs[facing={face},half=bottom,shape=straight,waterlogged=false]"
                    edits.update({pos: ("blue_concrete", "air") for pos in back+seat})
                    edits[(x,33,z)] = ("blue_concrete", replacement)
                    break
    return edits


def tables(world, xs, zs):
    found = []
    for group in components({(x,z) for x in xs for z in zs if world.block(x,35,z)=="white_wool"}):
        x1,x2 = min(x for x,z in group),max(x for x,z in group)
        z1,z2 = min(z for x,z in group),max(z for x,z in group)
        if x1 == xs.start or x2 == xs.stop-1 or z1 == zs.start or z2 == zs.stop-1:
            continue
        length = z2-z1+1
        if x2-x1 != 5 or length < 8 or len(group) != 6*length:
            continue
        old = {(x,y,z):world.block(x,y,z) for x,z in group for y in range(33,37)}
        if any(block not in {"air","dark_oak_planks","white_wool","cake","red_wool"}
               for block in old.values()):
            continue
        cakes = [pos for pos,block in old.items() if block == "cake"]
        if not cakes or any(pos[1] != 36 for pos in cakes):
            continue
        new = dict.fromkeys(old,"air")
        for z in range(z1+2,z2-1):
            for x in (x1+2,x1+3):
                new[x,34,z] = "stripped_birch_wood[axis=y]"
                if z in (z1+2,z2-2):
                    new[x,33,z] = "dark_oak_fence"
        for _,_,z in cakes:
            if z1+2 <= z <= z2-2:
                new[x1+2,35,z] = "cake[bites=0]"
        if sum(v.startswith("cake") for v in new.values()) != len(cakes):
            continue
        found.append({pos:("cake[bites=0]" if old[pos]=="cake" else old[pos],new[pos])
                      for pos in sorted(old) if old[pos] != new[pos]})
    return found


def dump(directory, name, lines):
    (directory/(name+".mcfunction")).write_text("\n".join(lines)+"\n",encoding="utf-8")


def emit(directory, batch, groups):
    for direction in ("apply","rollback"):
        entries = []
        for index, edits in enumerate(groups):
            if not edits:
                continue
            name = f"{batch}/{direction}_{index}"
            entries.append(f"execute in minecraft:overworld run function liminalmc_quality:{name}_guard")
            changed = [(pos, before, after) if direction=="apply" else (pos, after, before)
                       for pos,(before,after) in edits.items()]
            positions = [(" ".join(map(str,pos)),before,after) for pos,before,after in changed]
            target = directory/batch
            target.mkdir(exist_ok=True)
            # Small batches and a single conjunction make each group all-or-none.
            guard = " ".join(f"if block {pos} minecraft:{before}" for pos,before,_ in positions)
            dump(directory,name+"_guard",[f"execute {guard} run function liminalmc_quality:{name}"])
            ordered = sorted(positions,key=lambda item: (not item[1].startswith("cake") if item[2]=="air" else True,
                                                           item[2].startswith("cake")))
            dump(directory,name,[f"setblock {pos} minecraft:{after}" for pos,_,after in ordered])
        dump(directory,f"{batch}_{direction}",entries)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server",type=Path)
    parser.add_argument("stage",type=Path)
    args=parser.parse_args()
    world=World(args.server)
    xs,zs=range(17600250,17600323),range(17600072,17600129)
    fixtures=chairs(world,xs,zs)
    table_groups=tables(world,xs,zs)
    walls=prelude(world)
    report={"level_0_arrival_changes":len(walls),"level_fun_chairs":sum("warped_stairs" in after for _,after in fixtures.values()),
            "level_fun_tables":len(table_groups),
            "level_fun_furniture_changes":len(fixtures)+sum(map(len,table_groups))}
    if not all(report.values()):
        raise ValueError(f"Expected repair signatures missing: {report}")
    pack=args.stage/"LiminalMC-Quality"
    directory=pack/"data/liminalmc_quality/function"
    directory.mkdir(parents=True,exist_ok=True)
    metadata=json.loads((args.stage/"LiminalMC-Core/pack.mcmeta").read_text(encoding="utf-8"))
    metadata["pack"]["description"]="LiminalMC Quality | Guarded Level 0 and Level Fun repairs"
    (pack/"pack.mcmeta").write_text(json.dumps(metadata,indent=2)+"\n")
    # A Level 0 repaint can run independently for any loaded chunk.
    panels = defaultdict(dict)
    for (x,y,z),pair in walls.items():
        panels[x//16,z//16,y][x,y,z] = pair
    emit(directory,"prelude",list(panels.values()))
    chair_groups=[]
    for pos,pair in fixtures.items():
        if pair[1]=="air":
            continue
        x,_,z=pos
        step=1 if "east" in pair[1] else -1
        chair_groups.append({p:q for p,q in fixtures.items()
                             if p[0] in (x,x+step) and p[2] in (z,z+1)})
    emit(directory,"fun",chair_groups+table_groups)
    (args.stage/"level-0-and-fun-repair.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))


if __name__=="__main__":
    main()


