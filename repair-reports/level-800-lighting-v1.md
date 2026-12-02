# Level 800 lighting-only overlay v1

Offline-validated archive: `BAU_Level_800_Lighting_Repair_v1.zip` (SHA-256 `e14011925fe9ff717932a0f7260f6076ddb4906864ddddb333dad83bd2000925`). Original `BAU_Level_800_The_Stone_Apartments_FULL.zip` preserved. ZIP binary not committed: available GitHub connector writes UTF-8 text only.

- Original 268 Sponge v2 tiles independently decoded and matched stored geometry: 2,224,406 non-air blocks, 37 rows of sealed recesses, complete roof and 15 connected landmarks.
- 667 invisible light blocks added only in original air two blocks above walking surfaces; levels 11 and 13. 64 independently round-tripped sparse overlay tiles. Zero removals and zero visible block changes. All 11,293 walking positions, existing landmarks, command/control blocks, railings, window recesses, and floorless void preserved. Identity coordinate mapping. Monumental scale is canonically appropriate, not an error.
- Conservative six-neighbor estimated block-light >=4 for all walking positions: feet 20/11,293 to 11,293/11,293; eyes 33/11,293 to 11,293/11,293. Plateau threshold >=7: feet 0/1,527 to 1,527/1,527; eyes 2/1,527 to 1,527/1,527. Minimum after: feet 4 and eye 5 overall; plateau feet 7 and eyes 8. No skylight; solids opaque. Not a live lighting measurement. Deep void unchanged; light can naturally spill adjacent to paths.
- Stage on exact original, verify expected air in changed_cells.csv, backup including air/NBT, serialize clipboard paste -a, validate actual new lights, walkability, original ambience and bench access. Restore backup or revert only verified added light cells to air on rollback. No live server access or external transition implementation.

Lore: https://backroomsarchiveunit.wikidot.com/level-800 (theneongreens, CC BY-SA 3.0). Next: inspect Level 974 residential interior; avoid overlap with enigmatic repairs. No duplicate repairs of Levels 4, 13, 234 or 800 v1.
