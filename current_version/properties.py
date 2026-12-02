# SPDX-FileCopyrightText: 2026 Chris
# SPDX-License-Identifier: GPL-3.0-or-later

"""Blender scene properties and data rows used by CINAEDVS File Rescue."""

from .core import *
from bpy.types import AddonPreferences


class CFR_AddonPreferences(AddonPreferences):
    bl_idname = __package__

    scan_depth: IntProperty(name="Child-folder depth", default=HARD_MAX_DEPTH, min=0, max=32,
        description="0 searches only the selected folder; higher values include deeper child folders")
    scan_file_limit: IntProperty(name="Maximum files", default=HARD_MAX_FILES, min=1, max=1000000,
        description="Stop a source-folder scan after this many files; larger scans may take longer")
    fuzzy_similarity: IntProperty(name="Minimum similarity (%)", default=round(FUZZY_MIN_SCORE * 100), min=1, max=100,
        description="Minimum fuzzy filename similarity; exact matches are always considered")
    candidate_limit: IntProperty(name="Suggested matches per file", default=MAX_FUZZY_CANDIDATES, min=2, max=100,
        description="At least two results are required to distinguish duplicate exact filenames")
    drive_result_limit: IntProperty(name="Whole-drive results", default=MAX_DRIVE_RESULTS, min=1, max=200,
        description="Maximum number of ranked results returned by a whole-drive search")

    def draw(self, context):
        _draw_scan_preferences(self.layout, self)


def _draw_scan_preferences(layout, prefs):
    layout.use_property_split = True
    layout.use_property_decorate = False
    col = layout.column(align=True)
    col.label(text="Source-folder scan")
    col.prop(prefs, "scan_depth")
    col.prop(prefs, "scan_file_limit")
    col.separator()
    col.label(text="Filename matching")
    col.prop(prefs, "fuzzy_similarity")
    col.prop(prefs, "candidate_limit")
    col.separator()
    col.label(text="Whole-drive search")
    col.prop(prefs, "drive_result_limit")
    layout.label(text="Larger limits may increase scan time and memory use.", icon="INFO")
    layout.label(text="Changes apply to the next scan.")
    layout.operator("cfr.restore_scan_defaults", text="Restore Defaults", icon="LOOP_BACK")
    box = layout.box()
    box.label(text="Diagnostics", icon="INFO")
    status = _DIAGNOSTICS["test_status"]
    if status.startswith("Passed"):
        box.label(text="Testing complete — " + status, icon="CHECKMARK")
    elif status.startswith("Failed"):
        box.label(text="Testing complete — " + status, icon="ERROR")
    else:
        box.label(text="Self-test: " + status)
    row = box.row(align=True)
    run = row.row(align=True)
    run.enabled = not _RUNTIME["running"]
    run.operator("cfr.run_diagnostic_test", text="Run Test", icon="PLAY")
    row.operator("cfr.copy_test_log", text="Copy Test Log", icon="COPYDOWN")
    box.label(text="Log may contain file paths in error messages.")

    update_box = layout.box()
    update_box.label(text=f"Installed version: {APP_VERSION}", icon="INFO")
    package_parts = __package__.split(".")
    repo_module = package_parts[1] if len(package_parts) >= 3 and package_parts[0] == "bl_ext" else ""
    repo = next((item for item in bpy.context.preferences.extensions.repos if item.module == repo_module), None)
    if repo is None or repo.use_remote_url:
        update_box.label(text="Use Blender's Extensions preferences for updates.")
    else:
        row = update_box.row()
        row.enabled = not _RUNTIME["running"]
        row.operator_context = "INVOKE_DEFAULT"
        row.operator("cfr.install_update", icon="FILEBROWSER").repo_module = repo_module
        update_box.label(text="An installed update clears the temporary recovery session.")



class CFR_CandidateItem(PropertyGroup):
    path: StringProperty()
    name: StringProperty()
    score: IntProperty(default=0)
    match_type: StringProperty()


class CFR_MissingFileItem(PropertyGroup):
    kind: StringProperty()
    datablock_name: StringProperty()
    original_path: StringProperty()
    match_name: StringProperty()
    ref_key: StringProperty()
    source_label: StringProperty()
    status: StringProperty(default="MISSING")
    resolved_path: StringProperty()
    candidate_count: IntProperty(default=0)
    note: StringProperty()
    pre_pending_status: StringProperty()
    pre_pending_note: StringProperty()
    match_origin: StringProperty()
    pre_skip_status: StringProperty()
    pre_skip_note: StringProperty()
    candidates: CollectionProperty(type=CFR_CandidateItem)
    active_candidate_index: IntProperty(default=-1)


class CFR_BrowserFolderItem(PropertyGroup):
    name: StringProperty()
    path: StringProperty()


class CFR_DriveResultItem(PropertyGroup):
    path: StringProperty()
    name: StringProperty()
    score: IntProperty(default=0)
    match_type: StringProperty()


class CFR_StagedPreviewItem(PropertyGroup):
    ref_key: StringProperty()
    name: StringProperty()
    kind: StringProperty()
    path: StringProperty()


class CFR_LinkedObjectItem(PropertyGroup):
    object_name: StringProperty()
    object_type: StringProperty()
    collection_name: StringProperty()
    material_name: StringProperty()
    node_name: StringProperty()
    usage: StringProperty()


class CFR_Settings(PropertyGroup):
    scan_root: StringProperty(name="Source folder", subtype="DIR_PATH")
    ui_mode: EnumProperty(items=(("SIMPLE", "Simple", "Guided automatic recovery"),
                                ("ADVANCED", "Advanced", "Manual recovery workspace")), default="SIMPLE")
    wizard_step: IntProperty(default=1, min=1, max=4)
    review_group: StringProperty(default="REVIEW")
    auto_exact: BoolProperty(name="Select unique exact filenames", default=True, description="Automatically select a unique exact filename; no paths change until recovery")
    auto_fuzzy: BoolProperty(name="Automatically select similar filenames", default=True, description="Automatically select similar filenames at the chosen threshold after search")
    auto_ties: BoolProperty(name="Allow equally ranked matches", default=False,
        description="Select the first equally ranked candidate; check previews if uncertain")
    backup_before_save: BoolProperty(name="Back up the existing .blend before saving", default=True, description="Copy the last saved blend file before applying selections; unsaved edits are not in the backup")
    detection_totals: StringProperty(default="{}")
    scan_complete: BoolProperty(default=False)
    scan_minimum: IntProperty(default=56, min=1, max=100)
    scan_elapsed: FloatProperty(default=0)
    scan_current_folder: StringProperty()
    last_scanned_root: StringProperty()
    recovery_summary: StringProperty()
    backup_path: StringProperty()
    adv_missing: BoolProperty(default=True, description="Show or hide the missing-file list")
    adv_source: BoolProperty(default=True, description="Show or hide source-folder browsing")
    adv_details: BoolProperty(default=True, description="Show or hide selected-file details")
    adv_drive: BoolProperty(default=False, description="Show or hide source or drive-search details")
    missing_files: CollectionProperty(type=CFR_MissingFileItem)
    active_missing_index: IntProperty(default=-1)
    browser_folders: CollectionProperty(type=CFR_BrowserFolderItem)
    active_browser_index: IntProperty(default=-1)
    drive_results: CollectionProperty(type=CFR_DriveResultItem)
    active_drive_result_index: IntProperty(default=-1)
    linked_objects: CollectionProperty(type=CFR_LinkedObjectItem)
    active_linked_object_index: IntProperty(default=-1, update=_update_linked_object_active)
    linked_preview_object: PointerProperty(type=bpy.types.Object)
    linked_ref_key: StringProperty()
    linked_file_label: StringProperty()
    linked_preview_image: PointerProperty(type=bpy.types.Image)
    linked_preview_texture: PointerProperty(type=bpy.types.Texture)
    linked_preview_mode: EnumProperty(
        items=(("SOLID", "Solid", "Low-quality solid viewport-style render"),
               ("MATERIAL", "Material Preview", "Low-quality rendered material preview")),
        default="SOLID",
    )
    linked_preview_azimuth: FloatProperty(default=38.0)
    linked_preview_elevation: FloatProperty(default=21.0)
    linked_preview_zoom: FloatProperty(default=1.0, min=0.55, max=3.2)
    linked_preview_status: StringProperty(default="Choose Preview Selected Object to open an isolated preview window.")
    drive_search_ref_key: StringProperty()
    drive_search_target: StringProperty()
    drive_search_root: StringProperty()
    drive_search_denied: IntProperty(default=0)
    preview_image: PointerProperty(type=bpy.types.Image)
    preview_status: StringProperty(default="Select a possible match, then use Preview / Stage Match.")
    staged_preview_items: CollectionProperty(type=CFR_StagedPreviewItem)
    active_staged_preview_index: IntProperty(default=-1, update=_update_staged_preview_active)
    staged_preview_image: PointerProperty(type=bpy.types.Image)
    staged_preview_status: StringProperty(default="Select a staged match to preview it.")
    scan_status: StringProperty(default="Ready")
    last_action: StringProperty(default="Press Scan Missing Files to build the list.")
    scanned_folders: IntProperty(default=0)
    scanned_files: IntProperty(default=0)
    stage_threshold: IntProperty(
        name="Minimum match %",
        default=80,
        min=1,
        max=100,
        description="Minimum filename similarity for automatic selection",
    )
    show_staged_matches: BoolProperty(
        name="Show Staged Matches",
        default=True,
        description="Show or hide Match Found rows in the main missing-file list without discarding them",
    )
    filter_materials: BoolProperty(name="Textures / Materials", default=True, description="Include Textures / Materials in the repair list")
    filter_models: BoolProperty(name="Models / Libraries", default=True, description="Include Models / Libraries in the repair list")
    filter_video: BoolProperty(name="Video", default=True, description="Include Video in the repair list")
    filter_audio: BoolProperty(name="Audio", default=True, description="Include Audio in the repair list")
    filter_fonts: BoolProperty(name="Fonts", default=True, description="Include Fonts in the repair list")
    filter_caches: BoolProperty(name="Volumes / Caches", default=True, description="Include Volumes / Caches in the repair list")
    filter_other: BoolProperty(name="Text / Sequencer / IES", default=True, description="Include Text / Sequencer / IES in the repair list")
    hide_intro: BoolProperty(
        name="Don't show this again",
        default=False,
        description="Skip the CINAEDVS File Rescue introduction when launching this tool",
    )
    mappings_changed: BoolProperty(
        default=False,
        description="True when CINAEDVS has staged mappings that have not yet been applied to Blender",
    )

__all__ = [
    "CFR_AddonPreferences",
    "_draw_scan_preferences",
    "CFR_CandidateItem",
    "CFR_MissingFileItem",
    "CFR_BrowserFolderItem",
    "CFR_DriveResultItem",
    "CFR_StagedPreviewItem",
    "CFR_LinkedObjectItem",
    "CFR_Settings",
]
