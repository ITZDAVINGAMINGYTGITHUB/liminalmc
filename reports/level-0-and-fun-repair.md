# LiminalMC quality checkpoint

The new LiminalMC-Quality Java datapack stages two guarded repair batches. The Level 0 batch changes 2,633 blocks in a 45 by 45 block area around the existing arrival. It keeps the room geometry and uses warm fluorescent panels, muted walls, and a brown carpet with worn spots. The Level Fun batch replaced 28 matching four-block chairs with single stairs and reduced four oversized banquet tables while retaining their cakes. Other sections of both levels are pending.

The Minecraft environment requires no client mod or resource pack for these changes. The ImageGen reference is a design target. The before-and-after image uses saved blocks with approximate lighting.

## Verified in isolated Paper

- All 3,449 edited blocks matched the expected saved block IDs after apply, rollback, and reapply.
- Two protocol clients joined concurrently. One used the Prelude gate and acquired its discovery while the other took the Level ! gate and acquired chase state. The short chase exit returned the second player to the lobby and left the first player in the Prelude.
- The tests used the local QA server. Native-client visuals, actual chase pacing, external connectivity, and the wider level routes still need testing.

## Batch boundaries

The two downloadable pack archives have their pack.mcmeta at the archive root. Use a copy of the world for review. Source region files were backed up before applying the edits to the QA copy. Load the target chunks and run the associated liminalmc_quality apply function. The rollback function checks for the previously installed blocks before reverting each group.

| Batch | Overworld bounds for force loading | Apply | Rollback |
| --- | --- | --- | --- |
| Prelude | 11400114 11400114 to 11400158 11400158 | liminalmc_quality:prelude_apply | liminalmc_quality:prelude_rollback |
| Level Fun | 17600250 17600072 to 17600322 17600128 | liminalmc_quality:fun_apply | liminalmc_quality:fun_rollback |

The map audit covers 178 arrival locations and 63 registry gate origins. Overall room, furniture, lighting, and connectivity assessments are pending beyond the tested batches. The registered closed Hub bays require explicit destinations before opening. The known Level 34 tunnel geometry and remaining lobby proportion work are pending. The Level 24 lighting commands are staged in LiminalMC-Core.

