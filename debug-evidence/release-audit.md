# Independent release/install/test audit

Date: 2026-12-08 Asia/Tokyo. Source reviewed: `<local-addon-source>`. Full handoff was read. This audit did not run Blender, change user settings/scenes, download binaries, retry runtime extraction, or change permissions/security settings.

## Findings

1. **Concrete validation gap, now addressed in the future real-RNA script:** the original `tests/test_blender.py` resolved only three native IDs. It did not establish that every `_OPERATOR_SLUGS` key exists, any `_PROPERTY_GUIDANCE` owner/property pair exists, every supported modifier enum exists, or semantic parameters have the expected RNA types and allowed values. The enhanced script calls `get_rna_type()` for every map/rule ID plus `object.modifier_add`, checks map resolution, all modifier enums, all property-owner pairs, all semantic-rule parameter types/allowed enums, and all literal/data-driven UI icons. It also verifies every declared captured metadata property. This would catch the `mesh.merge_by_distance` alias found independently by the data/API audit. **These new real-RNA assertions are NOT RUN; syntax success is not RNA evidence.**

2. **Concrete stale installer harness:** the previous workspace's `check_blguide_install.py` asserts version `(0, 1, 1)`, so it cannot validate current/future final ZIPs accurately. New `tests/test_install_blender.py` derives expected version directly from the ZIP AST. It requires a separate background/factory-startup process, `--python-exit-code 1`, three absolute empty user directories under an explicit isolation root, and a clean module state. Before any install preference operation, the script confirms Blender actually uses those paths and refuses an already discovered installation. It installs with `overwrite=False`, checks the exact imported file is inside the isolated scripts directory, and performs two enable/disable cycles with RNA cleanup checks. It never saves preferences or a scene. **This harness is NOT RUN locally.**

3. **Test data cleanup improved:** the original real-operator metadata test removed the temporary cube object but left its mesh datablock behind. It now creates an empty temporary mesh/object directly through the data API, removes both in `finally`, and restores previous selection/active object. The test still uses a separate factory-startup process; this does not authorize running against a user's current scene.

## Packaging and installation structure

The reviewed 0.1.2 builder reads `bl_info` without importing Blender, snapshots bytes from an explicit seven-file allowlist, writes beside the final archive name, checks exact member names, CRC and bytes, atomically replaces the ZIP, and generates SHA256. The intended package root is `blender_learning_guide/`, with the entry point beneath it; there is no bare top-level `__init__.py`, extension manifest, recursive cache inclusion or runtime dependency.

Adding the new installer harness requires the root owner to change the builder/final verification allowlists from seven to eight files and to update docs/version/counts consistently. The previous verifier also hardcodes `(0, 1, 2)` and `Ran 24 tests`; root was informed to parameterize or update it for the final release. These are release pipeline maintenance requirements, not evidence of a broken installed add-on.

The already downloaded, official-checksum-verified Blender ZIPs were read in-memory without extraction. Their bundled `scripts/startup/bl_operators/userpref.py` confirms `preferences.addon_install` exists in 3.6.23 (class line 580) and 4.2.0 (class line 604), uses the default user scripts `addons` directory, and extracts legacy ZIP contents. 4.2.0 lines 715–719 explicitly reject bare top-level `__init__.py`; this add-on's nested entry structure satisfies that static structure requirement. This is source/structure evidence only, not an actual installation PASS.

## Runtime blocker review

Read prior `blender36-validation/RESULT.md` and `blender-guide-final-verification/work/extract42-evidence.json`. They record ordinary extraction failures at the bundled `python.exe`, with PermissionError at `open(targetpath, 'wb')`; 3.6 also records immediate DLL creation failure and no usable runtime. Partial extraction directories cannot run the tests. The evidence does not establish antivirus involvement. No lawful useful new runtime attempt was identified that avoids repeating the same failed extraction or circumventing the restriction, so this audit made none. Actual RNA, actual final-ZIP installation, and interactive UI remain **BLOCKED / NOT RUN**, rather than PASS.

## Checks executed for the changes

Both edited/new real-Blender test scripts parse successfully using Python 3.10 grammar (the minimum target Blender 3.6 Python grammar). No bpy import, real RNA registration, installer operation, or UI was executed. Existing mock tests do not stand in for these checks.

## Files owned by this audit

- Edited `tests/test_blender.py` only in the shared source.
- Added `tests/test_install_blender.py` with explicit root authorization.
- Added this audit record in the current workspace's `work/` directory.

No other shared source/document/build files were edited by this audit agent.
