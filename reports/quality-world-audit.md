# Server geometry and overnight repair audit

Baseline GitHub main was 1100926aace05f9ffefcfb139ec510fe76883b1d. The repository exposes 153 individual schematics and seven ZIP files. The readable payloads list 174 schematic entries total, including pilots, successive revisions and rollback copies. This total does not represent unique level repairs.

- Industrial Level 34 contains an offline-validated 13-block pilot. The saved server still measures six to nine blocks of clearance at the sampled junctions and arrival. The BAU article calls for increasingly tight and intentionally dark tunnels. Review the uploaded pilot against the placed original before extending it.
- Office batch 06 records Level 45 and 303 overlays, but those two directories contain README files only. The referenced ZIP is absent. Their checkpoints establish offline work, not uploaded geometry or deployment.
- Dreamcore revisions and industrial and leisure pilots contain actual files. Their reports describe offline tests and should not be treated as live deployment.

The Anvil audit inspected 178 saved arrivals and 63 gate origins. All passed the sampled dry-landing check, and 291 Hub bays are closed. A landing result alone cannot establish path connectivity, produce a furniture inventory, or certify an entire level. Validate complete paths and source/destination evidence before enabling closed bays.

## Staged first repairs

Run `python tools/stage_quality_patch.py SERVER_ROOT NEW_STAGING_DIRECTORY` with nbtlib installed. The generator copies the Core pack into a new directory. It adds the expedition directory at spawn, a shorter Level ! finish about 268 blocks from arrival with up to four nearby chase mobs, and a guarded eight-light Level 24 surface patch. The original Level ! finish and surrounding geometry are retained. Paper loaded the staged pack in an isolated QA server. A complete multiplayer chase and light propagation pass are still pending. The currently running worlds have no staged patch applied.

Before deploying, back up the world and Core pack, check the selected chunks with a player present, and validate arrival, finish, corridor movement and cleanup in a staging copy. Run `liminalmc:install_moon_lights` with the eight target chunks loaded in the overworld. `liminalmc:rollback_moon_lights` clears the matching light states. The configuration-only 32-chunk view-distance change is separate from this patch.

Sources: [Level 34 BAU](https://backroomsarchiveunit.wikidot.com/level-34), [overnight Level 34 pilot](https://github.com/ITZDAVINGAMINGYTGITHUB/liminalmc/tree/main/repaired/industrial/level-34/pilot-001), [office batch 06](https://github.com/ITZDAVINGAMINGYTGITHUB/liminalmc/blob/main/reports/office/batch-06-checkpoint.md).
