"""Read-only diagnostics of placed Paper chunks and uploaded repair artifacts."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
import io
import json
import math
from pathlib import Path
import struct
from zipfile import ZipFile
import zlib

import nbtlib


class World:
    def __init__(self, root):
        self.folder = root / 'world/dimensions/minecraft/overworld/region'

    @lru_cache(maxsize=128)
    def chunk(self, cx, cz):
        path = self.folder / f'r.{cx//32}.{cz//32}.mca'
        if not path.is_file():
            return {}
        with path.open('rb') as stream:
            stream.seek(4 * (cz % 32 * 32 + cx % 32))
            slot = int.from_bytes(stream.read(4), 'big') >> 8
            if not slot:
                return {}
            stream.seek(slot * 4096)
            length, kind = struct.unpack('>IB', stream.read(5))
            raw = stream.read(length - 1)
        raw = {1: gzip.decompress, 2: zlib.decompress, 3: lambda data: data}[kind](raw)
        return {int(s['Y']): s for s in nbtlib.File.parse(io.BytesIO(raw))['sections']}

    def block(self, x, y, z):
        sections = self.chunk(x // 16, z // 16)
        if not sections:
            return 'unknown'
        section = sections.get(y // 16, {})
        states = section.get('block_states')
        if not states:
            return 'air'
        palette = states['palette']
        bits = max(4, (len(palette) - 1).bit_length())
        index = (y % 16 * 16 + z % 16) * 16 + x % 16
        packed = states.get('data')
        slot = 0 if packed is None else (int(packed[index // (64 // bits)]) >> (bits * (index % (64 // bits)))) & ((1 << bits) - 1)
        state = palette[slot]
        return str(state if isinstance(state, nbtlib.String) else state.get('id', state.get('', state.get('Name', 'unknown')))).removeprefix('minecraft:')

    def light(self, x, y, z, key):
        section = self.chunk(x//16, z//16).get(y//16, {})
        data = section.get(key)
        if data is None:
            return None
        index = (y % 16 * 16 + z % 16) * 16 + x % 16
        return (int(data[index//2]) >> (4 * (index%2))) & 15


AIR = {'air','cave_air','void_air','light'}
PASSABLE = AIR | {'water','grass','short_grass','snow','torch','wall_torch'}


def measure(world, point):
    x, y, z = map(math.floor, point)
    feet = world.block(x,y,z)
    head = world.block(x,y+1,z)
    floor = world.block(x,y-1,z)
    clearance = next((dy for dy in range(25) if world.block(x,y+dy,z) not in PASSABLE), None)
    def width(dx,dz):
        left = next((i for i in range(1,17) if world.block(x-i*dx,y,z-i*dz) not in PASSABLE),17)
        right = next((i for i in range(1,17) if world.block(x+i*dx,y,z+i*dz) not in PASSABLE),17)
        return left+right-1
    return {'floor': floor, 'feet': feet, 'head': head, 'clearance_up_to_24': clearance,
            'axis_widths_capped_33': [width(1,0),width(0,1)],
            'saved_block_light':world.light(x,y,z,'BlockLight'),'saved_sky_light':world.light(x,y,z,'SkyLight'),
            'dry_landing_candidate': floor not in PASSABLE | {'unknown','lava','powder_snow'} and feet in AIR and head in AIR}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server',type=Path)
    parser.add_argument('repo',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    world=World(args.server)
    def read(name):
        return json.loads((args.server/name).read_text(encoding='utf8'))
    live=read('tools/playable.json')
    routes=read('portal_registry.json')
    builds=[r for r in read('level_registry.json') if r['id'] in live and not r.get('preferred')]
    report={'method':'Saved Anvil geometry. Width and clearance are bounded samples. Missing light arrays are unknown. PASS is limited to the checked landing; full room, connectivity, furniture and roof review is pending.', 'levels':{},'gates':[],'uploaded':[]}
    for row in builds:
        key=row['id']
        point=live[key]
        marks={'arrival':measure(world,point)}
        if key in ('level_24','level_34','level_!','lobby'):
            lo,hi=row['bounds']
            for label,pos in row['landmarks'].items():
                if all(a<=v<=b+1 for a,v,b in zip(lo,pos,hi)):
                    marks[label]=measure(world,pos)
        classification={'level_24':'MINOR REPAIR','level_34':'MAJOR REPAIR','level_!':'MAJOR REPAIR','lobby':'MAJOR REPAIR'}.get(key)
        if not classification:
            classification='PASS (landing only)' if marks['arrival']['dry_landing_candidate'] else 'MINOR REPAIR (review landing)'
        report['levels'][key]={'classification':classification,'samples':marks}
    for gate in routes['enabled']:
        report['gates'].append({'site':gate['site'],'destination':gate['destination'],
            'origin':measure(world,gate['pos']), 'destination_present':gate['destination'] in live})
    report['closed_hub_bays']=routes['hub_closed_bays']
    for path in sorted((args.repo/'repaired').rglob('*')):
        if path.suffix not in ('.zip','.schem'):
            continue
        try:
            if path.suffix=='.zip':
                with ZipFile(path) as arc:
                    assert arc.testzip() is None
                    count=sum(n.lower().endswith('.schem') for n in arc.namelist())
            else:
                with gzip.open(path,'rb') as stream:
                    nbt=nbtlib.File.parse(stream)
                root=nbt.get('Schematic',nbt)
                assert all(int(root[k])>0 for k in ('Width','Height','Length'))
                count=1
            status='readable'
        except (AssertionError, OSError, ValueError, KeyError) as error:
            count,status=0,type(error).__name__
        report['uploaded'].append({'path':path.relative_to(args.repo).as_posix(),'schematics':count,'status':status})
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(len(builds),'placed levels;',len(report['gates']),'active gates;',len(report['closed_hub_bays']),'closed Hub bays;',Counter(row['status'] for row in report['uploaded']))
    print(Counter(r['classification'] for r in report['levels'].values()))


if __name__=='__main__':
    main()

