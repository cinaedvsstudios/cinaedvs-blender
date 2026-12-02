# CINAEDVS Render Profiles
## Master development plan and Blender Extensions review checklist

**Plan revision:** 0.04 · 2 December 2026  
**Status:** Development build 0.0.2 created; static and pure-Python checks passed; native Blender validation pending
**Project directory:** `F:\GITHUB\cinaedvs-blender\CINAEDVS Render Profiles`  
**Product name:** CINAEDVS Render Profiles (no Organon branding)  
**Proposed extension ID:** `cinaedvs_render_profiles`  
**Target:** Blender 5.2.x first, using the supplied 5.2.1 screenshots as the reference; evaluate 4.5 LTS compatibility before declaring it supported.

## 1. Purpose and scope

Provide a native Blender extension that saves, loads, reloads, clones and edits reusable render configurations. A profile is a named snapshot of supported render properties, not a scene or a replacement for a `.blend` file. Profiles remain available across projects and Blender restarts. The second core purpose is a contextual, offline educational helper that explains individual settings, their dependencies and their practical consequences.

The extension must use Blender's native UI and terminology. It must not depend on the Organon website, external services, AI subscriptions, network access or Windows-only paths. Implementation tasks may only be marked complete after their relevant verification; partial implementations remain unchecked. This document is a living specification; update it after each completed task, record the version and preserve outstanding work.

## 2. Mandatory rules inherited from previous extension review

These six reviewer comments were supplied by the project owner from a different extension. Apply them proactively to this extension; do not treat them as evidence that the present extension has already been reviewed.

| ID | Previous review feedback | Mandatory implementation and acceptance condition |
|---|---|---|
| R01 | Replace Report Issues link with a public bug tracker | Establish a publicly readable project issue tracker with issue reporting enabled. Verify anonymously before submission. Use the supported manifest/listing metadata fields for support; do not put promotional links in the extension UI. Candidate: the parent GitHub repository's Issues page, only if public and appropriate; otherwise establish a separate public tracker. |
| R02 | Organize the add-on in multiple files | Separate registration, UI, operators, storage, engine-specific property mappings, help content, presets and tests. Keep `__init__.py` small. Document module ownership. Review the package tree before submission. |
| R03 | Do not use `threading` or `queue`; use `subprocess` or remove features | No imports or use of `threading`, `queue`, thread pools or indirectly threaded background mechanisms in shipped Python code. Ordinary profile operations stay on Blender's main thread. If benchmarking is implemented later, use Blender's native render workflow or an isolated subprocess, with main-thread polling and safe cleanup; never access Blender RNA from another thread/process in the running session. Audit dependencies as well as direct imports. |
| R04 | Remove Import-Export and Pipeline tags | Neither tag is permitted for this product. Use only currently accepted and genuinely relevant tags (proposed: Render, subject to validation). Profile JSON import/export remains a feature, not a reason to use the Import-Export tag. |
| R05 | Advertising in Blender UI is against the terms; remove links | No commercial, donation, social-media, shop, cross-promotion or marketing links, buttons, banners or calls to action in the installed interface. No outbound links in custom UI for initial release; legitimate support metadata remains outside custom panels. Product identification is limited to functional naming. |
| R06 | Windows-only drive checks require platform limits in manifest | The F: drive is a development location only. Use `pathlib`, Blender file selectors and Blender's extension user-data directory for installed storage. Do not scan drive letters or assume separators, home directories, hardware or executable paths. Declare only tested platforms; if only Windows x64 passes, restrict the release to `windows-x64` until other platforms pass. |

**Policy distinction:** The six rules above are project requirements from reviewer feedback. Official Blender documentation also warns about Python thread safety and prohibits advertising in the Blender UI. The manifest supports a platform allowlist; omission makes the extension available across operating systems. Compliance must be verified against the rules in force at actual submission time, not assumed from this plan.

## 3. User interface and workflow

### 3.1 Compact Render Properties panel

Add a collapsible CINAEDVS Render Profiles panel in Render Properties. It displays the loaded profile, current engine/device, modified state and a searchable profile selector. Provide actions: Load Profile, Reload Profile, Capture Current, Clone Profile, Edit Profile, and Restore Previous Settings. The expanded manager provides rename, delete, favorites, category editing and import/export. Keep buttons disabled when invalid; show concise status and errors.

### 3.2 Primary filter tabs

At the top of the profile manager:

- Engine: Cycles | EEVEE | Workbench (Workbench is a proposed additional engine, not a requirement for first release).
- Device: All | CPU | GPU. For Cycles only. EEVEE/Workbench do not expose the equivalent Cycles CPU/GPU switch, so hide or disable the device row for those engines.
- Secondary filter: All | General | Animation | Specialist | Performance | Custom | Favorites; support user-created categories and text search by nickname, description and tags.

Initialize filters from the active scene when the manager opens. Selecting filters or a profile must not alter the scene. The library must contain genuinely engine/device-compatible records, not merely relabeled versions of Cycles presets. A device-neutral profile may appear in both CPU/GPU views when appropriate. Selecting an unsupported device must never silently change preferences or switch to CPU.

### 3.3 Approved three-tier profile library (locked 2 December 2026)

- Five always-visible standard profiles in this order: Draft, Low, Medium, High, Ultra. Show five for each engine/device filter, not an exhaustive dropdown. Quality targets are independent of device speed; shared Cycles presets are device-neutral unless a feature requires a specific device.
- Expandable specialist library: search and filter the longer list by Animation, Environment, Characters, Materials, VFX, Performance and Assets. Each profile is immutable and cloneable. Candidate numeric settings originate in the earlier research discussion and must be benchmarked before publication.
- Expandable My Custom Profiles: captured, cloned and imported profiles, editable under user-assigned nicknames. Engine/device filters also apply to this library. User categories are retained.
- Favourites: pin specialist/custom profiles underneath the standard five; keep factory profiles read-only. Selecting a filter or row must never change scene settings.
- Output, colour management and performance/simplification groups remain opt-in during application. Profile comparison and expanded independent resolution controls remain planned.

### 3.4 Expanded editor

Proposed layout: library on the left, scrollable settings editor in the center, collapsible contextual helper on the right. Use native Blender controls and familiar labels, order, groups and conditional states. Adapt to narrow areas. Investigate native split-area, dedicated editor workspace or popup-based alternatives; do not promise an arbitrary custom editor type or exact dock arrangement before a prototype proves feasibility.

Edit Profile mode refers to editing a render profile, not Blender mesh Edit Mode. Edits are staged in a working copy; do not mutate the active scene merely by changing a saved profile. Buttons: Save, Save As, Cancel, Apply/Load, Reset Section, Help. Applying settings to a scene is explicit; saving a custom profile does not automatically apply it. Factory profiles are immutable and can be cloned. Unsaved changes must be protected when navigating away.

## 4. Profile operations and data model

| Operation | Behavior |
|---|---|
| Capture Current | Read actual supported settings from the active scene; prompt for nickname and optional category/notes; save a snapshot without changing scene settings. |
| Load Profile | Validate compatibility, preview optional scope/differences, capture a temporary rollback snapshot, apply included values, and report applied/skipped/failed settings. |
| Reload Profile | Restore the saved version of the active profile, not an arbitrary factory default; respect the selected scope and warn if the profile was edited/deleted. |
| Clone | Create a new independent custom record with its own ID and nickname, preserving the original. |
| Edit / Save | Stage changes, validate and save a custom record. Factory records must be cloned first. |
| Rename / Delete | Affect only custom records; confirm deletion; do not change unrelated scene settings. |
| Restore Previous | Revert the last profile application for that scene using the captured rollback snapshot; report failures. |
| Compare / Selective Load | Show current vs stored or profile vs profile with changed values; choose entire settings groups to apply. |
| Import / Export | Local JSON via native file picker; validate schema/types/ranges, resolve duplicate IDs and names explicitly, never execute imported data. |

Each record contains a stable UUID, nickname, description, engine, device applicability, category, favorites, factory/custom status, schema version, source Blender version, creation/modification timestamps, optional clone origin, and an allowlisted map of supported settings grouped by category. Maintain per-scene loaded-profile ID, applied baseline and included groups. Do not store live RNA references. Serialize enum identifiers, scalar values, arrays, and supported structured settings with explicit handlers.

Store user profiles in the per-extension writable directory via `bpy.utils.extension_path_user`, not the installed code folder. Use UTF-8 JSON, atomic writes (temporary file + replace), a last-good backup, schema migrations, and meaningful recovery errors. Bundle read-only factory JSON. Profiles must survive upgrades. Keep project-specific paths, cameras, object references, caches and hardware preferences outside default capture/apply; support explicitly portable references only if later tested. A profile may record CPU/GPU intent without altering global compute-device preferences.

## 5. Settings coverage inventory

The supplied screenshots are the initial Cycles Render Properties inventory. All shown settings should be represented in the specification and audited against actual RNA availability. Do not simply copy screenshot values as defaults. Maintain a coverage registry containing property path, type, supported Blender versions, engine, group, dependency, portability, help entry and round-trip test status.

| Group | Planned coverage |
|---|---|
| Engine and device | Engine; Cycles CPU/GPU; OSL where supported. Global hardware configuration remains outside default application. |
| Sampling / Viewport | Adaptive threshold, max/min samples, denoise enablement, denoiser, passes, prefilter, quality, start sample, GPU option. |
| Sampling / Render | Adaptive threshold, max/min samples, time limit, denoise options and device. |
| Path Guiding | Enablement, training samples, surface and volume. Respect device/engine restrictions. |
| Lights / Advanced | Light Tree, light threshold, pattern, seed and animated seed, minimum light/transparent bounces, sample subset offset/length. |
| Light Paths | Total, diffuse, glossy, transmission, volume and transparent bounces; direct/indirect clamping; reflective/refractive caustics; filter glossy. |
| Fast GI | Enablement, method, AO factor/distance, viewport/render bounce controls. |
| Volumes | Biased option and other supported engine/version-specific controls. |
| Subdivision / Curves | Dicing rates, offscreen scale, maximum subdivision; curve shape, subdivision, viewport display and additional subdivision. Dicing camera is an object reference and excluded by default. |
| Simplify | Enablement; viewport/render subdivision, child particles, volume/texture controls; camera/distance culling; Grease Pencil playback and feature toggles. |
| Motion Blur | Enablement, position, shutter, rolling shutter type/duration; shutter curve with explicit structured-data handler. |
| Film | Exposure, pixel filter and width, transparency, transparent glass and roughness threshold. |
| Performance | Compositor device, denoise nodes device/quality, threads mode/count, tile size, texture cache options, spatial splits, compact BVH, persistent data, viewport pixel size. Machine-specific options opt-in; exclude commands like Generate/Clear. |
| Bake | Type, view, multires, direct/indirect and contribution options, selected-to-active, cage options, extrusion, distance, target, clear image, margin type/size. Exclude actual Bake action and project-specific cage object from default application. |
| Grease Pencil / Freestyle | Viewport/render SMAA, SSAA, motion blur steps where available; Freestyle toggle and line thickness settings. |
| Color Management | Display, view transform, look, exposure, gamma, curves, white balance, temperature/tint, working spaces and display emulation. Explicit opt-in group; complex curves require round-trip support. |
| Output (proposed additional group) | Resolution X/Y and percentage, aspect ratio, frame rate, file format and relevant format options. Preserve dimensions/aspect unless opted in; output file path and animation range excluded by default. |

EEVEE and any later Workbench support require separate inventories from their native panels and RNA. Do not apply a Cycles property to EEVEE. Version-specific fields that cannot be handled must be listed as unsupported; no silent omissions. Do not claim full coverage until audited and tested, including nested curve data.

## 6. Factory profile library

Create separate Cycles CPU, Cycles GPU and EEVEE libraries. General profiles: Ultra Fast Draft, Low Quality, Medium Quality, High Quality, Ultra Quality. Additional categories: Fast Animation, Production Animation, Interior Lighting, Outdoor Environment, Character/Hair, Glass/Reflections, Volumetrics, Transparent Assets, Low Memory. Specialist presets must be engine-appropriate and tested before inclusion. User-created nicknames and categories have no fixed naming pattern.

Initial Cycles tuning hypotheses (not benchmarked):

| Profile | CPU max samples / noise | GPU max samples / noise | Optional resolution scale |
|---|---|---|---|
| Ultra Fast Draft | 16 / 0.20 | 16 / 0.20 | 25% |
| Low | 32 / 0.15 | 32 / 0.15 | 50% |
| Medium | 128 / 0.05 | 128 / 0.05 | 100% |
| High | 256 / 0.025 | 512 / 0.01 | 100% |
| Ultra | 1024 / 0.01 | 2048 / 0.005 | 100% |
| Fast Animation | 64 / 0.10 | 64 / 0.10 | 100% |
| Production Animation | 128 / 0.05 | 256 / 0.025 | 100% |

These are example limits, not achieved sample counts, render-time promises or hardware requirements. CPU and GPU can produce equivalent quality with equivalent effective settings; the differences above are workflow tradeoffs, not inherent GPU image-quality advantages. Resolution is independent of sampling quality. Default factory loading should preserve project dimensions and color management unless the user includes those groups. EEVEE presets will use its own supported controls, not Cycles noise thresholds or bounce counts. Establish tested values and notes with representative scenes; avoid claiming universally optimal settings.

## 7. Contextual helper (core feature)

In Edit Profile mode, a Help button opens a persistent adjacent help area. Clicking a setting label or dedicated help icon selects that setting and updates the helper without changing its value. Where Blender does not permit reliable native field-focus events, use explicit per-property help controls. Keep the helper open while users adjust settings; allow close, pin and search. Keyboard navigation and narrow layouts should remain usable.

For every editable property provide: plain-language definition; practical reason to change it; increase/decrease or on/off effects; expected quality/speed/memory tradeoffs; recommended starting values with context; dependencies and disabled states; common mistakes and relevant version/engine limitations. Use diagrams or bundled sample comparisons only where useful. Clearly distinguish illustrative graphics from measured renders. Explanations must be correct for the current engine/version and bundled offline. Do not merely repeat native tooltips. Do not add a network-dependent AI helper or web links to the UI.

Example: Noise Threshold (Cycles adaptive sampling). A smaller threshold generally requires more refinement before stopping; a higher threshold usually allows earlier stopping at greater noise. Maximum samples and time limits can constrain this behavior. Suggested starting values: 0.1 for draft, 0.05 for preview, 0.01 for production, subject to scene complexity and denoising. Quality/time effects vary; do not present invented quantitative benchmarks.

## 8. Proposed modular source structure

The folder name supplied by the owner is the repository workspace, not a runtime dependency. Suggested internal structure (lowercase package and filenames):

```text
CINAEDVS Render Profiles/
  render-profiles-development-plan.md
  README.md
  CHANGELOG.md
  LICENSE
  extension/
    blender_manifest.toml
    __init__.py
    registration.py
    properties.py
    ui/
      __init__.py
      render_panel.py
      profile_manager.py
      settings_editor.py
      helper_panel.py
    operators/
      __init__.py
      profile_actions.py
      apply_profile.py
      import_export.py
      compare.py
    core/
      __init__.py
      models.py
      storage.py
      schema.py
      compatibility.py
      capture.py
      apply.py
      changes.py
    engines/
      __init__.py
      common.py
      cycles.py
      eevee.py
      workbench.py
    data/
      presets/
        cycles_cpu.json
        cycles_gpu.json
        eevee.json
      help/
        common.json
        cycles.json
        eevee.json
  tests/
    test_schema.py
    test_storage.py
    test_roundtrip.py
    test_registration.py
    fixtures/
```

This is a proposed tree; create modules only as needed and keep each responsibility separate. Build the distributable from `extension/`, not the entire workspace. Registration order must be deterministic and reversible; unregister classes, properties, handlers and timers cleanly. Avoid expensive disk or scene scanning during UI draw; use explicit refresh and lightweight main-thread checks. No threads, queue, external dependencies or background process are needed for the initial product.

## 9. Manifest and submission preparation

Proposed metadata (not a generated manifest): schema version 1.0.0, ID `cinaedvs_render_profiles`, name CINAEDVS Render Profiles, type `add-on`, tagline `Save, edit and reuse render profiles in Blender`, first development version `0.0.1`, proposed GPL-3.0-or-later license subject to owner approval and asset-license audit. Minimum Blender version is the lowest version actually tested; do not claim 4.5 compatibility before testing. Use only allowed relevant tags and verify exact spelling before build; never use Import-Export or Pipeline. Specify only tested platforms. Use the version-appropriate public support/website metadata and listing fields; verify URLs in a logged-out session. Use only required permissions, e.g. files for local profile import/export if needed; no network, clipboard, camera or microphone permission by default. Confirm maintainer identity before packaging.

Use Blender's extension CLI to build and validate the package, then install from disk in a clean Blender configuration. Test enable, disable, reload, uninstall and reinstall. Ensure the archive contains no development notes, tests, personal data, unlicensed assets, caches or unwanted files. Public submission requires final review of current terms and guidelines.

## 10. Implementation phases and tracking

### Phase 0 — foundation and review safeguards
- [ ] P00.1 Confirm name, license, maintainer, minimum Blender version and target platforms.
- [ ] P00.2 Establish and anonymously verify a public bug tracker.
- [x] P00.3 Create modular package skeleton, versioning and changelog; establish development manifest and archive rules. Python compilation and TOML parsing verified; Blender CLI validation remains P04.5.
- [ ] P00.4 Establish allowlisted engine/version property inventory from actual Blender RNA and screenshots; include platform-independent storage design.
- [ ] P00.5 Prototype native profile-editor layout and contextual help interaction.

### Phase 1 — functional profile manager
- [ ] P01.1 Implement versioned profile schema and atomic storage, backup and migration handling.
- [ ] P01.2 Implement engine/device tabs, category filter, search, favorites and nickname library.
- [ ] P01.3 Implement capture, load, reload and rollback, with compatibility checks and explicit results.
- [ ] P01.4 Implement clone, rename, delete, staged edit/save and cancel.
- [ ] P01.5 Implement local JSON import/export with validation and duplicate handling.
- [ ] P01.6 Test basic Cycles and EEVEE capture/apply across multiple scenes and restarts.

### Phase 2 — full editor and presets
- [ ] P02.1 Implement native-style collapsible settings groups with correct dependency states.
- [ ] P02.2 Complete Cycles coverage registry, including explicit treatment of nested curves and nonportable references.
- [ ] P02.3 Build and verify EEVEE-specific inventory and editor.
- [ ] P02.4 Define and test immutable General factory profiles separately for CPU/GPU/EEVEE.
- [ ] P02.5 Define specialist and performance profiles where appropriate.
- [ ] P02.6 Implement selective group application, comparison and modified-state indicator, including native-panel edits.
- [ ] P02.7 Verify that output paths, hardware preferences and excluded settings remain unchanged.

### Phase 3 — contextual helper
- [ ] P03.1 Implement open/close/pin and selected-setting behavior in profile edit mode.
- [ ] P03.2 Author and review common, Cycles and EEVEE explanations keyed to supported property IDs.
- [ ] P03.3 Add dependency-aware warnings and qualitative speed/quality/memory guidance.
- [ ] P03.4 Add useful offline illustrations where licensed and accurate.
- [ ] P03.5 Verify every editable setting has appropriate helper coverage. No missing or wrong-engine explanations.

### Phase 4 — hardening and publication
- [ ] P04.1 Execute capture/apply round-trip tests, invalid JSON tests, duplicate/conflict tests, missing property and failed-write tests.
- [ ] P04.2 Test switching scenes/files, restarting Blender, upgrades, native manual edits and registration lifecycle.
- [ ] P04.3 Test Blender 5.2.x on Windows x64; test other platform/version combinations before expanding manifest support.
- [ ] P04.4 Audit all R01–R06 requirements, dependency imports, UI links, packaging, licenses, permissions and tags.
- [ ] P04.5 Validate and build ZIP with Blender CLI; install and smoke-test final ZIP independently.
- [ ] P04.6 Prepare listing documentation and public bug tracker; submit only after owner approves release. Record reviewer feedback and update checklist.

### Phase 5 — optional future enhancements (not a first-release dependency)
- [ ] P05.1 Evaluate Workbench profiles.
- [ ] P05.2 Evaluate benchmark mode: same scene/frame, actual elapsed render time, side-by-side image output, optional isolated subprocess, user-controlled cancellation and cleanup. No thread/queue use.
- [ ] P05.3 Consider profile portability improvements, custom factory packs and version migration expansion.

## 11. Acceptance criteria and release gate

A release candidate must demonstrate: a profile captured from actual scene settings round-trips correctly after deliberate modifications; no scene changes happen from filter selection or staged editing; factory presets cannot be overwritten; reload restores saved values; imports reject malformed/unsupported data; custom profiles survive restarts and upgrades; applying one engine's profile never writes incompatible properties without validation; rollback succeeds or clearly reports failures; incompatible hardware is handled without modifying global preferences; UI works at practical Blender panel widths; helper is offline and appropriate for every editable property. Complex supported settings require explicit tests; unsupported or excluded values must be clearly disclosed.

All six prior review requirements must pass. Tests are recorded by Blender version, operating system, engine and device with actual results, not inferred compatibility. For future changes, increment the plan revision, update completed tasks only after verification, preserve working functionality and record any decisions or blockers. Review policy changes before every public release.

## 12. Sources and open decisions

Source basis: project owner requirements from this conversation, the eight Cycles Render Properties screenshots, and the six reviewer comments from another extension. Official references checked during planning (policy details should be rechecked at submission):

- Blender Extensions Terms of Service: https://extensions.blender.org/terms-of-service/
- Blender Python API, threading limitations: https://docs.blender.org/api/main/info_gotchas_threading.html
- Blender extension creation and manifest guidance: https://docs.blender.org/manual/en/latest/advanced/extensions/getting_started.html
- Blender extension tag list: https://docs.blender.org/manual/en/latest/advanced/extensions/tags.html
- Blender 5.2 `bpy.utils` (extension user directory): https://docs.blender.org/api/5.2/bpy.utils.html
- Blender extensions CLI: https://docs.blender.org/manual/en/latest/advanced/command_line/extension_arguments.html

Open decisions: exact public issue tracker URL and whether parent repository is public; final license/maintainer; lowest supported Blender version and tested platforms; practical editor/helper placement; complete EEVEE setting inventory; final preset values after testing; whether Workbench and benchmark mode ship later. Proposed JSON schema, module layout, immutable factory profiles, rollback and opt-in groups are design decisions to review, not completed implementation. The first development build is now implemented; see the implementation record below. No Blender runtime test has been performed.

### Revision history

| Revision | Date | Changes |
|---|---|---|
| 0.01 | 2026-12-02 | Initial master plan; branding, filters, profile workflow, settings inventory, helper, modular architecture and mandatory six-point review checklist. |
| 0.02 | 2026-12-02 | Approved three-tier profile hierarchy and first development build 0.0.1; static and pure-Python verification recorded. |
| 0.03 | 2026-12-02 | Shared guide adopted; original archives transferred, public tracker repository verified, website integration committed and source re-read. See section 14 for current status. |

## 13. Development build 0.0.1 — implementation record

Implemented in the development package, pending native Blender testing:

| Requirement | Status / verification |
|---|---|
| Modular package and manifest | Python syntax compilation and TOML parse passed; seven Python modules, two JSON data files and manifest. |
| Factory library | 38 records: five Cycles and five EEVEE standard profiles; 20 Cycles and eight EEVEE specialists. Cycles neutral profiles appear for CPU/GPU; CPU-guiding interior is CPU-specific. Schema test passed. |
| User storage | Atomic JSON replacement, last-good backup, duplicate-name rejection, immutable factory records, persistent favourites, corrupt-library write protection. Pure Python tests passed. Schema v1 only; migrations/recovery UI not implemented. |
| UI | Native Render Properties panel, engine and device filters, five standard profiles, collapsible searchable/category-filtered specialists, collapsible custom profiles, pinned favourites. Implemented; Blender runtime pending. |
| Profile operations | Capture, clone, edit nickname/description/category/settings, delete, import/export, load/reload, restore previous. Apply/rollback tested with mock RNA only; actual RNA availability, dynamic enum options and GPU preferences need native validation. |
| Coverage | 62 explicit scalar/enum field definitions with per-field offline help and practical-impact text. Not full screenshot coverage; color curves, referenced objects, additional render and output properties and dependency-specific widgets remain outstanding. |
| Editor/helper | Staged custom-only editing. Click label or question icon for explanation; wide panel uses side-by-side help, narrow panel stacks help above fields. Enum controls are identifier text fields for now, not native dropdowns. Native UI testing and dependency warnings remain pending. |
| Optional scope and modified count | Output, color and performance switches; baseline count and rollback in current Blender session. No persistent loaded-profile baseline across file reloads; no full comparison view yet. |
| Automated tests | 10/10 passed: preset validation, storage persistence, duplicates, immutability, deletion, corrupt data protection, invalid values, forbidden direct imports, mock apply/restore and failed-apply rollback. All Python modules compiled. |

### Review safeguards status

R01 remains blocked: public tracker is not verified; no URL invented or inserted. R02 modular source structure implemented and statically inspected. R03 no direct threading/queue/concurrent imports detected by AST test; dependency audit remains. R04 manifest uses proposed Render tag only (Blender CLI validation pending). R05 no external UI links or advertisements in source. R06 platform-neutral Python paths and Blender extension user storage; development manifest conservatively limits to windows-x64, **not a claim of tested Windows compatibility**. Release is blocked until Windows Blender smoke testing and policy/metadata confirmation.

### Known limitations and next steps

No Blender executable or bpy runtime was available in the build environment. Installation, registration, exact RNA property names/ranges, helper layout, actual rendering, cross-engine capture/reload and all GPU behavior need verification on Blender 5.2. The source schema contains proposed ranges and enum identifiers; these must be cross-checked against actual installed Blender. Capture currently skips unknown/unavailable values with a count; detailed reporting remains to be implemented. Factory profiles are partial configurations (not comprehensive snapshots); values are research-informed candidates, not validated optimizations. Performance and output settings are opt-in. The default profile can preserve some scene settings by design. More granular group scopes, dedicated resolution profiles, richer editor widgets, full setting inventory, benchmark scenes and release review remain pending. No new public tracker was created. Confirm license and maintainer before submission. No write to the requested F: drive or GitHub repository was performed.

Next action: install development archive via Blender Preferences > Get Extensions > Install from Disk, verify registration and panel in Render Properties, then execute native round-trip tests before marking P01/P02/P03 tasks complete.

## 14. Shared CINAEDVS ecosystem integration — revision 0.03

Read the authoritative shared guide at `F:\GITHUB\cinaedvs-blender\CINAEDVS_EXTENSION_DEVELOPMENT_GUIDE.md` before changing, packaging or promoting this extension. It complements this product plan. The shared public tracker is https://github.com/cinaedvsstudios/cinaedvs-blender/issues (repository public visibility confirmed; anonymous endpoint verification unavailable). Use [Render Profiles] issue prefixes. No new tracker is needed. R01 remains partially complete pending anonymous reachability, manifest website field and official listing configuration. The original 0.0.1 ZIP remains unchanged.

- [x] Read shared guide and inspect existing website source.
- [x] Confirm unique manifest ID cinaedvs_render_profiles and crp.* namespace from initial package.
- [x] Transfer original installation ZIP, source ZIP and plan to the independent F: project folder; archive hashes verified by transfer tool.
- [x] Add dedicated website page, existing portfolio card and sitemap entry; commit and re-read all changed files. Existing File Rescue page blob unchanged. Website is explicitly development-stage, uses studio crest and shared official author page. No private source pushed to public issue tracker.
- [ ] Verify live GitHub Pages deployment and mobile/desktop rendering. Web fetch unavailable at integration time.
- [ ] Extract source archive into independent current_version working folder before next source edit. Original source ZIP and installation ZIP stay in archives/ and are never overwritten.
- [ ] Add support URL to manifest in next version; confirm license/maintainer and current official moderation rules, accurate tags and supported platforms.
- [ ] Add separate native CINAEDVS sidebar launcher, native Info/Help, action-specific tooltips and consider local-only Install Update from ZIP shortcut invoking native Blender installer. Preserve Render Properties panel, avoid File Rescue identifiers, test coexistence. No promotional links.
- [ ] Maintain product-specific README, CHANGELOG, DEVELOPMENT_NOTES.md, RELEASE_CHECKLIST.md and BLENDER_LISTING.md. Do not claim approval or native testing until verified.

Website: https://cinaedvsstudios.github.io/cinaedvs/render-profiles.html. Commits: 378e3b7a225b365ced13ea0167332f6f3f238b98; aabe7a084534f487ba227ea4b8ffcfe9eec5d5b6; 3f01c4e59dcd8bba73b31a83956f2860bacb6a19. Preserve existing File Rescue and general author cards.
## 15. Development build 0.0.2 — revision 0.04


## 2026-12-02 — v0.0.2 / shared sidebar
- Added native VIEW_3D/UI panel in shared CINAEDVS category, unique CRP_PT_sidebar and crp.launch/crp.info, no dependency on File Rescue. Launch toggles the inline manager; both entry points reuse the same draw_manager function and staged state. Added offline Info / Help quick-start and action-specific tooltips for all 16 operators. Manifest support website set to shared public tracker, maintainer CINAEDVS Studios.
- 13/13 Python tests passed (10 core, 3 static integration); source compilation, TOML and ZIP integrity checks passed. Native Blender runtime/CLI, UI and coexistence untested. 38 profiles and 62 field definitions unchanged.
- Both 0.0.2 archives saved directly to F: and transfer SHA-256 verified. Installation: 5f567890efda683e7b738ac8c9585b317f68f2ccb848f0502e965a6b0eadabd1; source: dca785daa552ab5382d29822092706eb361951edff39407e0e43bdfbcbabb636. Prior 0.0.1 archives preserved. Individual source transfer was incomplete (Python/manifest/license rejected), so the verified complete source ZIP is authoritative; extract to current_version before next local source edit. Partial transfer isolated as staged_partial_0.0.2. Native local ZIP update shortcut remains pending. No public release or website change.

- [x] Implement the shared sidebar launcher, native Info/Help, shared UI state and manifest support URL (static verification).
- [ ] Native registration, interaction, UI widths, coexistence with File Rescue, local ZIP installer shortcut and full settings coverage.
