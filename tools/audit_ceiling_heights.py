"""Sample ceiling clearance along columns of every registered placed level."""
import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path

from audit_world import AIR, World, measure


def sample_column(world, x, z, low, high):
    ground = None
    gap = 0
    heights = []
    open_air = 0
    for y in range(low, high + 1):
        name = world.block(x, y, z)
        if name == "unknown":
            return [], 0
        if name in AIR:
            if ground is not None:
                gap += 1
        else:
            if gap >= 2:
                heights.append(gap)
            gap = 0
            ground = None if name in {"water", "lava", "powder_snow"} else y
    # Require enough headroom above the top surface to avoid labeling a roof
    # one block below world height as an outdoor observation.
    if gap >= 12:
        open_air = 1
    return heights, open_air


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('server', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    world = World(args.server)
    def read(name):
        return json.loads((args.server/name).read_text(encoding='utf-8'))

    live = read('tools/playable.json')
    rows = {}
    for row in read('level_registry.json'):
        key = row['id']
        if key not in live or row.get('preferred') or not row.get('bounds'):
            continue
        lo, hi = row['bounds']
        priority = key in {f'level_{i}' for i in range(1,6)}
        cap = 21 if priority else 9
        locations = {label: list(map(math.floor, point)) for label, point in row.get('landmarks', {}).items()
                     if all(lo[i] <= point[i] < hi[i] + 1 for i in range(3))}
        locations['arrival'] = list(map(math.floor,live[key]))
        sizes = [min(cap, max(1,(hi[i]-lo[i]+1)//4)) for i in (0,2)]
        grid = {(lo[0]+int((ix+.5)*(hi[0]-lo[0]+1)/sizes[0]),
                 lo[2]+int((iz+.5)*(hi[2]-lo[2]+1)/sizes[1]))
                for ix in range(sizes[0]) for iz in range(sizes[1])}
        grid.update((x,z) for x,y,z in locations.values())
        histogram = Counter()
        open_only = 0
        tall_columns = []
        empty = 0
        for x,z in sorted(grid):
            heights, sky = sample_column(world,x,z,lo[1], min(319,hi[1]+16))
            histogram.update(heights)
            open_only += sky and not heights
            empty += not heights and not sky
            if heights and max(heights)>6:
                tall_columns.append([x,z,max(heights)])
        marks = {}
        for label,(x,y,z) in locations.items():
            m=measure(world,(x,y,z))
            if m['dry_landing_candidate']:
                marks[label]={'position':[x,y,z],'ceiling':m['clearance_up_to_24'],
                              'width':m['axis_widths_capped_33']}
        rows[key]={'saved_bounds':row['bounds'],'build_height':hi[1]-lo[1]+1,
                   'columns':len(grid),'open_air_without_enclosed_gap':open_only,
                   'unclassified_columns':empty,'enclosed_gap_histogram':dict(sorted(histogram.items())),
                   'tall_column_candidates':tall_columns,'walkable_landmarks':marks,
                   'status':('review tall gaps for intended use' if tall_columns else
                             'sampled clearances at most six blocks' if histogram else 'open or unclassified')}
    out=args.output
    out.mkdir(parents=True,exist_ok=True)
    missing=sorted(set(live)-set(rows))
    (out/'ceiling-audit.json').write_text(json.dumps({'method':'Read-only saved-column survey. Enclosed gaps are vertical block observations, not validated rooms or resize instructions. Roof tops can appear in open-air samples. Widths are capped at 33. Landmark ceilings are capped at 24.','missing_bounds':missing,'levels':rows},indent=2)+'\n',encoding='utf-8')
    with (out/'ceiling-audit.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream)
        writer.writerow(['Level','Total build height','Columns','Open-only columns','Typical enclosed gap','Tallest sampled gap','Columns over 6','Status'])
        for key,r in rows.items():
            h=Counter(r['enclosed_gap_histogram'])
            writer.writerow([key,r['build_height'],r['columns'],r['open_air_without_enclosed_gap'],
                             h.most_common(1)[0][0] if h else '',max(h,default=''),
                             len(r['tall_column_candidates']),r['status']])
    print(f'{len(rows)} levels, {sum(r["columns"] for r in rows.values())} columns, missing bounds: {missing}')
    for i in range(1,6):
        key=f'level_{i}'
        r=rows[key]
        print(key,'columns',r['columns'],'over six',len(r['tall_column_candidates']),
              'arrival',r['walkable_landmarks'].get('arrival'),
              'landmark heights',Counter(m['ceiling'] for m in r['walkable_landmarks'].values()).most_common())


if __name__=='__main__':
    main()

