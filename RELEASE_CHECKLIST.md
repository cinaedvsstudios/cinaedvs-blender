# v0.21.6 release checklist — 2 December 2026

## Source review completed
- [x] Public support repository confirmed public and not archived; set Report Issues field separately on the listing.
- [x] Seven readable Python modules, no threading/queue imports, scanner uses subprocess, no promotional UI URLs or custom updater/download logic; native local ZIP installer shortcut retained.
- [x] System tag, windows-x64, Blender 5.0 minimum, GPL-3.0-or-later SPDX; file and clipboard permissions declared.
- [x] 42 custom operator/menu descriptions; all cfr.* calls resolved to registered classes.
- [x] Expanded native Info guide and visible control tooltips.
- [x] Previous developer runtime evidence: scanner diagnostics 9/9, real 84k scan, packed inventory and visible Solid preview.

## Release gate — still to verify in Blender
- [ ] Install v0.21.6 from Blender Preferences > Get Extensions > Install from Disk, restart if needed, open Info and inspect all five guide tabs/tooltip text.
- [ ] Verify native local ZIP installer shortcut: cancel confirmation and file picker without losing selections; repository installs do not show it.
- [ ] Run Settings > Run Test; confirm 9/9 and Copy Test Log.
- [ ] On a disposable saved .blend, detect missing, packed and available images; select folder, scan, test cancellation and capped search; reopen and switch modes without losing staged matches; rescan unchanged references.
- [ ] Test unique exact and fuzzy threshold matching, equal-score behavior, preview arrows, manual browse, Ignore/Restore, discard and whole-drive search.
- [ ] Verify actual Recover & Save changes reference paths and creates an on-disk backup; reopen saved file and check render. Confirm ignored/unresolved assets remain unchanged. Test a failed save or missing replacement without harming an original project.
- [ ] Check Solid and Material linked-object preview, rotate/zoom, warning Proceed/Cancel and cleanup on close. Preview is in-process; risk remains for complex objects.
- [ ] Validate ZIP via Blender CLI: blender --command extension validate <ZIP>. If possible test Blender 5.0 as declared (5.2.1 is the tested build); otherwise document the verified version.
- [ ] Ensure GPL license text accompanies distribution and verify actual package contents.
- [ ] Confirm listing's Report Issues field links to public tracker; update About, What's New, compatibility, permissions and current screenshots using BLENDER_LISTING.md.
- [ ] Submit for moderation only after the release gate passes. Do not represent approval as complete.

## Known limitations
Filename similarity is not image identity; scan depth and file limits may omit results; duplicate filenames need review; UDIM/sequences require manual verification; inventory counts supported references, not all Blender datablocks. Linked objects are scoped to active scene. Session is temporary, not persistent across file load or extension unload. Backup captures last saved project, not unsaved edits. Object preview may still use substantial RAM/VRAM; diagnostics validate scanner fixtures only. Native dialog Close/Cancel both retain session.
