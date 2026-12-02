# LiminalMC / BAU build archive

Central staging area for Minecraft schematic repairs. No live server deployment is performed here.

## Layout
- `originals/`: immutable source archives, when available and approved for publication.
- `repaired/<category>/<level>/`: versioned validated repair ZIPs and source.
- `reports/<category>/`: independent inspection and blocked-source reports.
- `tools/`: offline validation and import helpers.

Categories: enigmatic, office, industrial, leisure, quality. Keep each level in its own directory; do not overwrite another agent's output. Use unique filenames and non-force commits. Preserve original portal identities, protect outdoor geometry, back up verified bounds, and test in staging before deployment. Air-skipping paste cannot remove obsolete geometry.

This repository is public: do not commit credentials, private server configurations or unapproved third-party assets. A report is not a completed schematic repair. Mark offline checks separately from live Minecraft tests.
