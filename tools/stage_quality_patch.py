"""Build targeted staged command patches from checked world geometry."""
import argparse
import json
from pathlib import Path
import shutil
from audit_world import World, measure


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('server',type=Path)
    p.add_argument('stage',type=Path)
    a=p.parse_args()
    a.stage.mkdir()
    w=World(a.server)
    registry={r['id']:r for r in json.loads((a.server/'level_registry.json').read_text(encoding='utf8')) if not r.get('preferred')}
    source=a.server/'world/datapacks/LiminalMC-Core'
    pack=a.stage/'LiminalMC-Core'
    shutil.copytree(source,pack)
    f=pack/'data/liminalmc/function'
    short=next((z for z in range(25010280,25010341)
                if measure(w,(25010014,67,z))['dry_landing_candidate']),None)
    if short is None:
        raise ValueError('Short chase finish lacks a clean landing')
    gate=f/'gate.mcfunction'
    old=gate.read_text(encoding='utf8')
    lines=old.splitlines()
    # Add new access without moving the original finish or any other portal.
    lines.insert(3,f'execute positioned 25010014.5 67 {short}.5 if entity @s[distance=..3,scores={{lm_run=1..}}] run return run function liminalmc:travel/lobby')
    lines.insert(3,'execute positioned -8.5 53 237.5 if entity @s[distance=..8] run return run function liminalmc:directory/show')
    gate.write_text('\n'.join(lines)+'\n',encoding='utf8')
    directory=f/'directory/select.mcfunction'
    old=directory.read_text(encoding='utf8')
    guard=next(line for line in old.splitlines() if 'Use the level directory at the Grand Archive.' in line)
    old=old.replace(guard,guard.replace('unless entity', 'unless entity',1).replace('run return',
      'positioned -8.5 53 237.5 unless entity @s[distance=..8] run return',1),1)
    directory.write_text(old,encoding='utf8')
    pulse=f/'chase/pulse.mcfunction'
    lines=pulse.read_text(encoding='utf8').splitlines()
    lines.insert(2,f'execute positioned 25010014.5 67 {short}.5 if entity @s[distance=..2] run return run function liminalmc:travel/lobby')
    pulse.write_text('\n'.join(lines)+'\n',encoding='utf8')
    wave=f/'chase/wave.mcfunction'
    (f/'chase/reinforce.mcfunction').write_text(
      'execute store result score @s lm_wave if entity @e[type=minecraft:husk,tag=lm_chaser,distance=..24]\n'
      'execute if score @s lm_wave matches ..3 if block ~ ~ ~ minecraft:air if block ~ ~1 ~ minecraft:air unless block ~ ~-1 ~ minecraft:air unless block ~ ~-1 ~ minecraft:cave_air unless block ~ ~-1 ~ minecraft:void_air unless block ~ ~-1 ~ minecraft:water unless block ~ ~-1 ~ minecraft:lava run summon minecraft:husk ~ ~ ~ {Tags:["lm_chaser"],DeathLootTable:"minecraft:empty",CanPickUpLoot:0b,PersistenceRequired:1b}\n',encoding='utf8')
    # At every spawn point, recount nearby members to keep waves bounded across players.
    wave.write_text(wave.read_text().splitlines()[0]+'\n'+'\n'.join(
        f'execute positioned ~{x} ~ ~-{z} run function liminalmc:chase/reinforce'
        for x,z in ((0,6),(1,7),(-1,8),(0,9)))+'\n',encoding='utf8')
    apply=[]
    undo=[]
    for label, point in registry['level_24']['landmarks'].items():
        if not any(word in label for word in ('survey','crossroads','bypass','gate','horizon')) or point[1]!=83:
            continue
        x,y,z=map(int,point)
        for dx in (2,-2):
            if w.block(x+dx,y,z)=='air' and w.block(x+dx,y-1,z) in ('polished_andesite','andesite','stone'):
                xyz=f'{x+dx} {y} {z}'
                cmd=f'execute if block {xyz} minecraft:air run setblock {xyz} minecraft:light[level=9]'
                if cmd not in apply:
                    apply.append(cmd)
                    undo.append(f'execute if block {xyz} minecraft:light[level=9] run setblock {xyz} minecraft:air')
                break
    for name,commands in [('install_moon_lights',apply),('rollback_moon_lights',undo)]:
        (f/(name+'.mcfunction')).write_text('\n'.join(commands)+'\n',encoding='utf8')
    print(f'Short finish z={short}, {len(apply)} guarded Moon light placements. Stage only.')


if __name__=='__main__':
    main()

