# Level 4 ordinary-office repair v1

Offline validated, not deployed. ZIP: `BAU_Level_4_Office_Repair_v1.zip` (SHA-256 `819eae9f55239c4ac1afcaed28bbf3e749bba97735a03c7007cf0e95f31c86b2`). Source: `BAU_Level4_Abandoned_Office.zip`. Binary not uploaded: connector supports text files only.

- 576 original Sponge v2 tiles decoded, 2,678,760 non-air blocks. 99 ordinary rooms revised, 396 openings reduced from nominal 6x4 to 2x2 blocks, ceiling clearance 6 to 4 blocks, 363 desk/chair models repaired (one-block-high desktop, stairs for seating).
- 396 independently decoded overlay tiles, 251,191 changed non-air blocks plus 3,267 explicit removals, 254,458 changed cells total. Exact reconstruction after overlay and removals verified.
- 12,184 new sea lantern positions and 441 invisible light[level=11] sources. Ordinary-room common floor samples: light >=7 at feet 108,505 to 193,114 of 212,686; eye height 135,210 to 207,787. Dark-room light >=4 at feet 481 to 15,930 of 21,411; eyes 608 to 19,303. Estimates only, no live measurement; dark pockets remain.
- 204/204 landmarks connected on conservative floor graph, protected control cells unchanged, coordinates unchanged. Outer shell already sealed; revised ceiling planes have zero air gaps. Yellow Halls and special outposts preserved. External connector corridors and other furniture not comprehensively revised.
- Staging only: back up all affected cells including air/NBT, compare expected_old in changed_cells.csv, pilot clipboard, serialize paste -a, apply only exact removal entries after verifying old block, confirm expected_new, test real lighting and collision. No live changes.

Lore: https://backroomsarchiveunit.wikidot.com/level-4 (NOTDAVIN and Nissan_Silvia; CC BY-SA 3.0). Next candidate: Level 800 Stone Apartments; first check overlap with other repair runs.
