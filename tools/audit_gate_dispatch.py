"""Cross-check gate selectors, travel coordinates, and saved block geometry."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re

from audit_world import World, measure

GATE = re.compile(r'^execute positioned (\S+) (\S+) (\S+) if entity @s\[distance=\.\.([\d.]+)([^\]]*(?:\}[^\]]*)?)\] run return run function liminalmc:(\S+)$')
TELEPORT = re.compile(r'\bteleport @s (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)')
PUBLIC = re.compile(r'^execute if score @s lm_pick matches (\d+) run return run function liminalmc:travel/(\S+)$')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server',type=Path)
    parser.add_argument('report',type=Path)
    args=parser.parse_args()
    world=World(args.server)
    pack=args.server/'world/datapacks/LiminalMC-Core/data/liminalmc/function'

    def read_function(name):
        return (pack/(name+'.mcfunction')).read_text(encoding='utf8').splitlines()

    def check(point):
        return measure(world,point)['dry_landing_candidate']

    def arrival(function):
        path=pack/(function+'.mcfunction')
        if not path.is_file():
            return None,'missing function'
        points=[list(map(float,m.groups())) for line in read_function(function)
                if (m:=TELEPORT.search(line))]
        if not points:
            return None,'interaction only'
        if len(points)>1:
            return points,'multiple teleports'
        return points[0],'safe' if check(points[0]) else 'unsafe arrival'

    registry=json.loads((args.server/'portal_registry.json').read_text(encoding='utf8'))['enabled']
    routes=[]
    parsed=set()
    for line_number,line in enumerate(read_function('gate'),1):
        if not line.startswith('execute positioned '):
            continue
        match=GATE.fullmatch(line)
        if not match:
            routes.append({'line':line_number,'state':'unparsed','command':line})
            continue
        x,y,z,r,condition,function=match.groups()
        point=list(map(float,(x,y,z)))
        target,status=arrival(function)
        entry={'line':line_number,'origin':point,'radius':float(r),'condition':condition,
               'function':function,'target':target,'state':status,'safe_origin':check(point)}
        entry['overlaps']=[old['line'] for old in routes if 'origin' in old
                           and math.dist(old['origin'],point)<old['radius']+float(r)]
        entry['registered_sites']=[g['site'] for g in registry if math.dist(g['pos'],point)<.02]
        parsed.update(entry['registered_sites'])
        routes.append(entry)
    directory=[]
    for line in read_function('directory/select'):
        if match:=PUBLIC.fullmatch(line):
            code,name=match.groups()
            target,status=arrival('travel/'+name)
            directory.append({'code':int(code),'travel':name,'target':target,'state':status})
    counts={'gate_commands':len(routes),'gate_results':dict(Counter(r['state'] for r in routes)),
            'unsafe_origins':[r['line'] for r in routes if r.get('safe_origin') is False],
            'overlapping_selectors':[r['line'] for r in routes if r.get('overlaps')],
            'unmatched_registry_sites':[g['site'] for g in registry if g['site'] not in parsed],
            'directory_entries':len(directory),'directory_results':dict(Counter(r['state'] for r in directory))}
    args.report.write_text(json.dumps({'summary':counts,'gates':routes,'directory':directory},indent=2)+'\n',encoding='utf8')
    print(json.dumps(counts,indent=2))


if __name__=='__main__':
    main()

