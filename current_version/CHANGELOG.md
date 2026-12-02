# CINAEDVS File Rescue — Change Log

## v0.20.7

- Removed the prohibited in-process background-thread and message-queue implementation.
- Added a separate `scan_worker.py` process for controlled source-folder and whole-drive searches.
- Preserved progress updates, cancellation, the six-level source-folder limit, the 100,000-file cap, exact matching, fuzzy matching, staging, and drive-search results.
- Added a three-second cancellation fallback that terminates an unresponsive scanner process without changing any Blender file paths.
- Kept all Blender data access and UI updates in Blender's main process; the worker handles filesystem names only.
- Corrected the full-drive warning to refer to the source scan's six-level limit.

## v0.20.6

- Reorganized the add-on from one large Python file into focused package modules.
- Kept add-on registration and class ordering in `__init__.py`.
- Moved shared reference, scan, matching, staging, and preview logic to `core.py`.
- Moved Blender property groups to `properties.py`.
- Moved workflow operators to `operators.py`.
- Moved UI lists, menus, dialogs, and the launcher panel to `ui.py`.
- Preserved the existing user-facing behaviour; this version is an internal organization change for easier review and maintenance.

## v0.20.5

- Limited the extension manifest to the Windows x64 platform.
- Kept the existing Windows drive-letter scanning behaviour unchanged.

## v0.20.4

- Removed the CINAEDVS Studios website operator and all clickable promotional links from the Blender UI.
- Removed the promotional “Made by CINAEDVS Studios” line from the in-Blender Quick Guide.
- Kept the functional Info guide and all File Rescue controls unchanged.

## v0.20.3

- Removed the Import-Export tag from blender_manifest.toml.
- Removed the Pipeline tag from blender_manifest.toml.
- Kept the System tag as the accurate extension category.

## v0.20.2

- Replaced the extension support/report URL with the public CINAEDVS Blender bug-report form.
- Added a packaged CHANGELOG.md so the contents of this build are recorded inside the ZIP.

## v0.20.1

- Launch automatically scans the active Blender file for missing external references.
- Choosing a source folder automatically begins the controlled six-level source scan.
- Manual scan actions are labelled as rescans.

## v0.20.0

- Added consistent native Blender status and action icons.

## v0.20.8 — working candidate, 2026-12-01

- Audited v0.20.7 against the six recorded Blender review requirements; all six changes are present in source. No UI redesign or scanner limit changes.
- Give cancellation priority over a late worker result; preserve manually staged/fixed mappings when scan results arrive.
- Stop workers and remove polling timers on add-on disable and before loading another .blend; clear stale reference setters.
- Prevent a missing-file list rebuild during a scan and detect unsuccessful Blender save operator returns.
- Pending: Python/Blender validation, Windows runtime tests and packaging. This is not a released or approved build.

### v0.20.8 candidate — adjustable scan preferences (2026-12-01)

- Added Settings next to Info and native extension preferences with Restore Defaults. Global preferences apply to subsequent scans and can be saved using Blender's own preference save action.
- Adjustable defaults: 6 child levels, 100000 files, 56% fuzzy similarity, 8 candidates, 32 drive results. Enforced a minimum of two suggestions so duplicate exact matches cannot become a single automatic match. Updated scan-scope labels and whole-drive warning.
- Native Blender UI, persistence and configurable-limit tests pending. No new release or ZIP yet.

## v0.20.9 — Windows scan IPC and diagnostics (2026-12-02)

- Fixed observed scan failure during status.json replacement: retry transient sharing violations and skip failed advisory progress writes instead of aborting the scan.
- Read final results after worker exit; retry briefly if locked. Capture worker stderr and recent scan outcomes for diagnostics.
- Added Settings > Run Test and Copy Test Log. The non-destructive test uses the real worker, temporary fixtures, exact/duplicate matching, depth/file/result limits, cancellation and simulated transient sharing failure.
- v0.20.8 user test confirmed registration after the earlier missing-class error, launch, missing reference enumeration, Settings button, and partial scanning (189 folders, 2,250 files) before IPC failure. This does not confirm settings persistence or recovery.
- Pending: install and test v0.20.9 in Blender, copy diagnostic log, rerun real scan and recovery; official validation and approval still pending.

## v0.20.10 — settings usability and scan summary (2026-12-02)

- Use a native settings dialog with an explicit Close confirmation button; preference edits are live and saving preferences remains separate.
- Clearly label completed self-tests and show a success or error icon.
- Count both MISSING and NOT_FOUND rows in the unresolved total.
- User verified v0.20.9: all nine diagnostic tests passed on Windows in Blender 5.2.1 / Python 3.13.13; actual source scan completed with 398 folders, 4,145 files, 22 deeper folders ignored, two fuzzy suggestions for one reference and two unresolved references. No scanner failure shown. Actual relink/save, preferences persistence, and native extension validation remain unverified. v0.20.10 UI changes still need runtime confirmation.

## v0.20.11 — native local update shortcut (2026-12-02)

- Show installed version in Settings and native extension preferences.
- For a local extension repository only, expose Blender's built-in Install from Disk ZIP picker with overwrite and enable-on-install options. No custom updater, automatic downloads, external server or direct file replacement.
- Disable the shortcut during active scans and if any scene has staged mappings. Remote repositories use Blender's normal update mechanism.
- Runtime verification pending, including same-ID in-place installation, preferences preservation, and module refresh. Restart may still be necessary. Confirm reviewer accepts local installer shortcut before public submission.

## v0.21.0 — Simple / Advanced recovery workflow (2026-12-02)

- Native four-step Simple wizard, default 80% configurable automatic filename selection, unique exact and tie options, cached threshold reapplication, expandable result groups and explicit recovery. Automatically advance after a completed folder scan, skip Review when no unresolved references remain. Preserve the same live session when switching views, navigating or reopening.
- Collapsible Advanced workspace; retain existing manual and bulk operations, drive search, previews and linked objects. Add candidate location and Previous/Next preview controls; temporary candidate previews cleaned up. Reversible Ignore.
- Optional timestamped pre-recovery backup enabled by default, replacement preflight, explicit save and recovery summary; report rollback errors. Display elapsed time and current folder in Simple mode.
- No new filename algorithm, recovery index, custom UI graphics or metadata-based matching. Scanner worker unchanged in this build. Current candidate floor/limit apply; lowering below the retained floor requires a new search. Native Blender runtime tests and extension validation are still required.

## v0.21.1 — Wizard usability (2026-12-02)

- Detection totals and per-type available/missing counts; compact missing list; Rescan Missing Files label.
- Active step uses native depressed button, numbered icons; Info and Settings between Back and Next. Single top instruction/status box; separate folder selection and Start Search, padded controls.
- Close/Cancel leave live session untouched; remove forced save/discard warning from launch dialog. Advanced folder auto-search unchanged.
- v0.21.0 Windows runtime scan 84,363 files/12,647 folders in 9.3 s, one auto match, 9/9 diagnostic tests, local update button confirmed. v0.21.1 awaits runtime tests.

## v0.21.2 — Project asset summary and rescan (2026-12-02)

- Count all supported references, packed textures/sounds/fonts and internal images/fonts; show external available, packed, internal and missing counts separately. Packed tooltip; label disk search separately. Repair filters do not limit the inventory.
- Rescan Missing Files rechecks current references and retains unchanged candidates and staged selections, even with pending matches. Remove obsolete close warning handlers.
- Number and icon contained in each step button; add navigation spacing. Preserve active-session recovery and scanner settings.

## v0.21.3 — Simplified review (2026-12-02)

- Single project/status/instructions panel, padded mode switch, discard selections on all Simple steps.
- One results area with horizontal status tabs; label missing file, original path, suggested filename, similarity and source path. Preview/select near top; space manual actions. Limit visible list height.
- Explicit Auto-match at selected threshold (no rescan); Next advances without choosing more matches. Update confirmation warns temporary session is discarded on successful native install; cancelling ZIP picker preserves session.

## v0.21.4 — Object preview repair (2026-12-02)

- Browse for Replacement, Show All Linked Objects and Preview Selected Object labels.
- Render temporary scene to private temporary PNG and load/pack the temporary image; no reliance on global Render Result pixels. Remove temporary files and preview datablocks when closed. Use Blender 5 BLENDER_EEVEE; correct zoom lower bound and highlight active preview mode.
- v0.21.3 actual review screenshot confirmed improved layout and linked-object lookup. Object preview failed with empty pixel buffer; v0.21.4 requires runtime verification.

## v0.21.5 — Black preview and memory warning (2026-12-02)

- Replace legacy texture preview widget with native preview collection and template_icon; keep PNG until preview closes; reject empty/uniform image pixels instead of reporting success.
- Neutral solid shading, explicit visibility, detached constraints/parent, camera clipping and framing adjustments, share source geometry read-only rather than copying.
- Confirm before complex solid preview or switching to material mode. Heuristic based on base geometry/modifiers, not a measured memory estimate. Render remains in-process, so warning cannot guarantee crash prevention.

## v0.21.6 — Release preparation (2026-12-02)

- Expanded native guide with five topics; restored optional skip checkbox; added explicit tooltips for previously undocumented custom actions and visible settings.
- Retain the native local ZIP installer shortcut at user request; repository installations use Blender's standard updates. Declare clipboard permission and use public issues list as manifest website.
- User confirmed v0.21.5 Solid preview visible. Final native validation and recovery/material-mode smoke tests remain pending.
