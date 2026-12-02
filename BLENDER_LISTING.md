# CINAEDVS File Rescue — Blender Extensions listing

Prepared for v0.21.6, 2 December 2026. Paste the following sections into the existing submission after the release ZIP passes Blender validation.

## Name
CINAEDVS File Rescue

## Tagline
Find, review and repair missing external files in Blender

## About
Moved a Blender project, reorganised your texture library or migrated to a new hard drive? CINAEDVS File Rescue helps locate missing external references and reconnect them to existing files without individually browsing for every missing texture.

The Simple workflow guides you through detecting missing assets, choosing a search folder, reviewing matches and recovering selected references. Advanced mode provides manual browsing, filtering and per-file search controls. Switch modes or close the dialog without losing your current recovery session.

### Key features
- Project inventory with available external, packed, internal and missing assets.
- Controlled recursive folder searches, cancellable scanning and live progress.
- Unique exact filename matches and adjustable fuzzy filename matching; automatic bulk selection with an initial 80% threshold.
- Candidate review with image previews, previous/next navigation, manual replacement selection and whole-drive search.
- Linked-object inspection, with isolated Solid and Material object previews and memory-risk confirmation.
- Review or discard selected replacements before applying them; optional backup of the last saved .blend.
- Configurable scan limits and built-in scanner diagnostic tests.

### Getting started
Open the 3D Viewport sidebar with N, select the CINAEDVS tab and click Launch.
1. Detect: review the project inventory and missing references.
2. Search: select a folder, configure matching and start the search.
3. Review: use Auto-match or select replacements manually.
4. Recover: review your selections and choose Recover & Save.

Only Recover & Save applies selected paths and saves the open project. Packed assets already reside inside the .blend and do not require external searches. Similarity scores compare filenames, not image contents. Verify ambiguous matches, especially textures with generic names. Search limits may exclude matches. Save before complex previews; a memory warning cannot guarantee crash prevention.

### Compatibility and permissions
Windows x64; Blender 5.0 or later as declared in the manifest. Tested by the developer on Blender 5.2.1, with final release-candidate checks still required. No external Python dependencies or network scanning. Files permission is used to inspect paths, read assets and save backups/repaired projects. Clipboard permission is used only for requested path and diagnostic-log copying. GPL-3.0-or-later.

### Support
Report Issues: https://github.com/cinaedvsstudios/cinaedvs-blender/issues
Website/user guide: https://cinaedvsstudios.github.io/cinaedvs/file-rescue.html
When reporting a problem, include Blender version, operating system, extension version, steps to reproduce and the diagnostic log if relevant (remove private file paths first).

## What's New — 0.21.6
- Reorganised into modular Python files; scanner now runs in a separate subprocess.
- New Simple four-step workflow alongside Advanced mode, with shared recovery session.
- Project-wide asset inventory, packed counts, configurable automatic matching, candidate review and safe explicit recovery.
- Linked-object previews, memory-risk warning, optional project backup, diagnostics, expanded built-in help and tooltips.
- Restricted to Windows x64, System tag only; public issue tracker, declared file/clipboard permissions and no in-app promotional links or custom update downloads.

## Reviewer response (separate from public description)
Thank you for the previous review. All six requested changes have been addressed:
1. Report Issues: public GitHub Issues tracker (please also set the listing's Report Issues field to the URL above).
2. Seven Python modules: registration, core, operators, properties, scan_worker, ui and wizard.
3. Removed threading/queue; file scanning uses a subprocess and Blender timers.
4. Removed Import-Export and Pipeline tags; retained System.
5. Removed promotional UI links. For local installations only, a user-triggered ZIP shortcut delegates to Blender's native extensions.package_install_files operator; it does not fetch or install updates automatically. Repository installations use standard Blender updates.
6. Manifest restricts platforms to windows-x64.

Developer testing on Blender 5.2.1 / Windows included 9/9 scanner diagnostics, a real scan of 84,363 files in 9.3 s (v0.21.0), project inventories of 265 and 635 textures (v0.21.2), and a visible Solid linked-object preview (v0.21.5). These are historical test results, not a claim that the final candidate passed all runtime checks. Validate and smoke-test v0.21.6 before resubmission.

## Suggested screenshots
Use only screenshots captured from the submitted version: Detect inventory, Search options, Review with candidate details, Recover summary, and linked-object Solid preview. Avoid mockups and private file paths. Do not claim approval until the extension platform approves it.
