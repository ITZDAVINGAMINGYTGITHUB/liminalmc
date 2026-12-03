"""Stage and validate a reversible, player-scale Level ! corridor repair."""
import argparse
from collections import deque
import json
from pathlib import Path

from audit_world import World

X = 25010000
Z = 25010000
START = (14, 12)
FINISH = (14, 280)
CLEAR = {"air", "cave_air", "void_air"}


def plan(world):
    edits = {}
    for z in range(19, 283):
        for x in range(10, 20):
            candidates = [(70, "polished_deepslate")]
            if x in (10, 19):
                candidates.extend((y, "red_nether_bricks") for y in range(67, 70))
            if x == 14 and z % 12 == 0:
                candidates = [(70, "shroomlight")]
            for y, material in candidates:
                if world.block(X + x, y, Z + z) == "air":
                    edits[x, y, z] = material
    return edits


def verify(world, edits):
    def stand(x, z):
        return (world.block(X + x, 66, Z + z) in
                {"polished_andesite", "smooth_stone", "gray_concrete"}
                and all(edits.get((x, y, z), world.block(X + x, y, Z + z)) in CLEAR
                        for y in (67, 68)))

    queue = deque([START])
    seen = {START}
    if not stand(*START):
        raise ValueError("Arrival lacks clear footing")
    while queue:
        x, z = queue.popleft()
        for point in ((x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)):
            nx, nz = point
            if 11 <= nx <= 18 and 12 <= nz <= 282 and point not in seen and stand(nx, nz):
                queue.append(point)
                seen.add(point)
    if FINISH not in seen:
        raise ValueError("No standing route through the repaired hallway")
    return len(seen)


def commands(edits, rollback):
    for (x, y, z), material in edits.items():
        pos = f"{X+x} {y} {Z+z}"
        before, after = (material, "air") if rollback else ("air", material)
        yield f"execute in minecraft:overworld if block {pos} minecraft:{before} run setblock {pos} minecraft:{after}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("stage", type=Path)
    args = parser.parse_args()
    world = World(args.server)
    edits = plan(world)
    result = {
        "level": "Level !",
        "classification": "MAJOR REPAIR",
        "arrival_to_finish_blocks": FINISH[1] - START[1],
        "typical_clear_width_before": 16,
        "typical_clear_width_after": 8,
        "typical_clear_height_before": 7,
        "typical_clear_height_after": 3,
        "reachable_standing_cells_before": verify(world, {}),
        "reachable_standing_cells_after": verify(world, edits),
        "air_blocks_to_replace": len(edits),
        "ceiling_lights": sum(block == "shroomlight" for block in edits.values()),
    }
    (args.stage / "level-bang-geometry.json").write_text(json.dumps(result, indent=2) + "\n")
    directory = args.stage / "LiminalMC-Core/data/liminalmc/function/chase"
    for name, undo in (("repair_geometry", False), ("rollback_geometry", True)):
        (directory / (name + ".mcfunction")).write_text("\n".join(commands(edits, undo)) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()


