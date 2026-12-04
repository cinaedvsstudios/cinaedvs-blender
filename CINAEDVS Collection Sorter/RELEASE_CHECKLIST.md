# Collection Sorter — private test and release checklist

## v0.1.0 diagnostic candidate
- [x] Manifest and GPL license included; Python syntax compilation passed.
- [x] Five pure-Python exporter/manifest tests passed; report JS syntax checked.
- [x] Install/source ZIP CRC and contents verified; immutable F: archives independently hash-verified.
- [ ] Extract source archive into independent current_version/ and tests/ on F:; verify source hashes.
- [ ] Native Blender extension validate command.
- [ ] Install and enable in supported Blender 5.x; inspect N-panel and tooltips, coexist with File Rescue/Render Profiles.
- [ ] Scan default cube/light/camera scene; compare counts, world bounds and collection memberships to Blender.
- [ ] Test selected and active-collection scopes; hidden and multi-membership objects, linked/instanced assets, malformed bounds, parent chain and animation flags.
- [ ] Test optional evaluated geometry, cancellation, reload/unregister cleanup, repeated scans, invalid folder, exports and offline report opening.
- [ ] Verify no changes to scene object properties or memberships; inspect CSV/JSON/HTML and privacy fields.
- [ ] Real scenes: furnished interior, complex tree, large exterior; record runtime, errors, feature coverage and intended grouping.
- [ ] Calibrate relationship rules; implement later milestones.
- [ ] Final compatibility/license/tag/moderation review; product website integration and actual deployment; official listing only when ready.
