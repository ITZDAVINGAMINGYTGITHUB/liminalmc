# Indoor repairs batch 05

Two offline-validated overlays, no deployment or binary uploads. Original archive CRC and independent schematic reconstruction passed for all three candidates.

## Level 974 Deluxe
Source `BAU_Level_974_Kittys_House_Deluxe.zip`; patch `BAU_Level_974_Interior_Repair_v1.zip`, SHA256 `57d688e1c9c314c2df54f687c622f4baeac6bb30f5e3007e4a44cf6b5a3c70a0`.
- Four source and four overlay tiles; 1,066 changed cells including 206 explicit removals; 209 new invisible level-12 lights. Eight internal arches narrowed to 2x4 to accommodate lore's tall Kitty. Corridor clearance lowered to four blocks; CRT desk, dining table and kitchen island corrected. All 14 landmarks and original bed/switch preserved, no exterior connection from reachable rooms, unchanged outside walls and original stepped roof. Common standing samples 1,962: estimated feet light >=7 371 to 1,962; eyes 529 to 1,962. No live measurement.
- Deluxe footprint 64x48 remains far larger than lore's approximately 90 square meters; full compact replacement would require remap. Other furniture, tall statue and room ceilings remain largely unchanged.
- Lore https://backroomsarchiveunit.wikidot.com/level-974.

## Archive Campus office-only patch
Source `BAU_Archive_Campus_2.95M.zip`; patch `BAU_Archive_Campus_Office_Repair_v1.zip`, SHA256 `942a5af2a62448729c7cbe1114cb205b3cab87ceba6229554b00594a67ae9975`.
- 572 original tiles, 95 overlay tiles, 117,792 changed blocks, 0 removals. Eight office buildings, 96 rooms, 192 reduced openings and 864 stair chairs; room clearance 7 to 4 blocks. 7,488 new sea lantern positions. All 42 landmarks remain unchanged; each revised room retains a static same-floor route to its cross concourse. Lower ceilings continuous and top courses filled. Exterior and original stairs untouched. Common standing samples 98,208: estimated feet light >=7 22,080 to 89,280; eye 35,904 to 96,480. Minimum 5/6 after, no skylight. No live measurement or upstairs stair collision verification.
- Original noncanonical server adaptation; organization source https://backroomsarchiveunit.wikidot.com/backrooms-archive-unit. Other programs and outdoor campus excluded.

## Deferred
Level 148 source CRC and validator passed (430 tiles, 412 landmarks, reversible alarm). Official article unavailable and mixed-use geometry out of scope for whole-level repair; preserve alarm mechanics, no changes. Next: identify a distinct school/office package and verify lore and duplicate repair reports.

## Import
Both packages include source-dependent generation script, manifest, patch tiles, before/after voxel simulations, exact changed-cell CSV, removal list, landmark references, validation and handoff. Confirm original manifest hash and expected old blocks; backup including air/NBT; stage serially using air-skipping paste, then exact removals where necessary. Verify actual lighting, collision, registry and rollback before approval. No live server changes. Binary transfer unavailable via UTF-8-only connector.
