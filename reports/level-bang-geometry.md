# Level ! geometry repair

The first 268 blocks from the existing arrival now form the short chase route. The staged geometry narrows typical clear width from 16 to 8 blocks and lowers typical clear height from 7 to 3. It adds 22 ceiling lights and preserves existing non-air blocks, including props and the original distant exit.

An isolated Paper instance applied, rolled back, and reapplied the patch. Each pass verified all 4,184 edited coordinates from saved Anvil chunks. The standing-route scan reached the finish with 2,140 reachable standing cells after application. Native-client chase pacing, mob behavior, and the exit trigger still need a playtest.

Generate the commands with `python tools/stage_bang_geometry.py SERVER STAGE` after staging the core pack. Back up the destination regions before installation. The patch touches two overworld region files, `r.48847.48847.mca` and `r.48847.48848.mca`. Load the corridor chunks before running `liminalmc:chase/repair_geometry`. Use `liminalmc:chase/rollback_geometry` with those chunks loaded to reverse the geometry patch on the backed-up baseline. Re-read the saved chunks after applying or rolling back.
