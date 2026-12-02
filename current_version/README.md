# CINAEDVS File Rescue 0.21.6 — release candidate

Recover missing external references in Blender after moving projects, assets or drives. Windows x64, Blender 5.0 or later; user testing on Blender 5.2.1. GPL-3.0-or-later.

Open the 3D View sidebar (N), choose CINAEDVS, and click Launch. Simple mode: Detect checks supported project references, including packed/internal assets; Search selects a source folder and configurable filename matching; Review displays status tabs, automatic and manual selections, image previews and linked objects; Recover applies selected replacements and saves the entire project. Advanced mode exposes the same session through manual tools.

Unique exact names and fuzzy filename suggestions are supported. The initial automatic threshold is 80%; equal scores require review unless explicitly allowed. Scores are filename similarity, not image identity. Lowering the threshold below the retained candidate minimum requires a new search. Packed assets need no external search. Pattern paths and non-image dependencies need care.

Close/Cancel and mode changes keep the live session; loading a new project or disabling the extension ends it. Recover & Save is the only recovery commit; optional backup copies the last on-disk blend, not unsaved edits. Save As first if necessary. Check recovered materials and render. Ignore and selections are reversible before commit.

Linked-object lookup is scene-specific. Object previews render a temporary scene; memory-intensive operations warn but may still crash Blender. Save before previewing complex assets.

Settings: default folder depth six, file cap 100,000, candidate floor 56%, eight candidates, drive cap 32. Search limits may exclude matches. Run Test checks scanner fixtures; Copy Test Log can contain local paths. File and clipboard operations are local. Local installs offer Install Update from ZIP, which invokes Blender's own installer and warns before losing pending selections. Repository installations use Blender's native Extensions preferences.

The official release package uses separate scanner subprocesses and native Blender UI, without custom download/update mechanisms or promotional links. Public issue tracker: https://github.com/cinaedvsstudios/cinaedvs-blender/issues

See CHANGELOG.md for history. Submission text and validation checklist are maintained alongside the working folder.
