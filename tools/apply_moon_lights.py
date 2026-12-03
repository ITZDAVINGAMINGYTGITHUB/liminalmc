"""Install and verify the staged Moon surface lighting on saved Paper worlds."""
from pathlib import Path
import shutil
import sys

root=Path.cwd()
main=root/'outputs/LiminalMC'
qa=root/'work/qa-server'
sys.path[:0]=[str(main/'tools'),str(root/'work/quality-repo/tools')]
import assemble,operations
from audit_world import World

pack=Path('world/datapacks/LiminalMC-Core/data/liminalmc/function')
function='install_moon_lights.mcfunction'
source=World(main)
points=[tuple(map(int,line.split()[3:6])) for line in (main/pack/function).read_text().splitlines() if line]
assert len(points)==len(set(points))==8
assert all(source.block(x,y,z)=='air' and source.block(x,y-1,z)=='polished_andesite' for x,y,z in points)
regions={f'r.{x//512}.{z//512}.mca' for x,y,z in points}
backup=main/'backups/pre-moon-surface-lights'
script=root/'work/moon-lights-commands.txt'
script.write_text('\n'.join(
    [f'execute in minecraft:overworld run forceload add {x} {z}' for x,y,z in points]+
    ['# liminal-pause 5','execute in minecraft:overworld run function liminalmc:install_moon_lights',
     '# liminal-pause 5','save-all flush']+
    [f'execute in minecraft:overworld run forceload remove {x} {z}' for x,y,z in points]+['']))
for target in (qa,main):
    assemble.ROOT=operations.ROOT=target
    world=World(target)
    with operations.server_guard():
        if target==main:
            backup.mkdir()
        else:
            shutil.copy2(main/pack/function,qa/pack/function)
        for name in regions:
            shutil.copy2(source.folder/name,(backup if target==main else world.folder)/name)
    sys.argv=['assemble.py','--commands',str(script),'--log',str(root/'work'/f'moon-lights-{target.name}.log')]
    assemble.main()
    World.chunk.cache_clear()
    measured=[(p,world.block(*p),world.light(*p,'BlockLight')) for p in points]
    print(target.name,measured,flush=True)
    assert all(block=='light' and light is not None and light>=9 for _,block,light in measured)

