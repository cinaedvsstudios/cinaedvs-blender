# SPDX-FileCopyrightText: 2026 Chris
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native four-step recovery view. Both modes use the same scene state."""

from .core import *

GROUPS = (
    ("PENDING", "Ready to recover", ICON_MATCH_FOUND),
    ("REVIEW", "Possible matches", ICON_POSSIBLE_MATCH),
    ("MISSING", "Still missing", ICON_MISSING),
    ("SKIPPED", "Ignored", ICON_IGNORED),
    ("FIXED", "Recovered and saved", ICON_SAVED),
)


def _group(item):
    return "MISSING" if item.status == "NOT_FOUND" else item.status


def _counts(settings):
    counts = {key: 0 for key, _, _ in GROUPS}
    for item in settings.missing_files:
        key = _group(item)
        counts[key] = counts.get(key, 0) + 1
    return counts


class CFR_UL_review_group(UIList):
    bl_idname = "CFR_UL_review_group"

    def filter_items(self, context, data, propname):
        return [self.bitflag_filter_item if _group(item) == data.review_group else 0
                for item in getattr(data, propname)], []

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        row.label(text=item.match_name or "Unnamed reference", icon=_status_icon(item))


class CFR_OT_review_group(Operator):
    bl_idname = "cfr.review_group"
    bl_label = "Show result category"
    bl_description = "Show one category of recovery results without changing selections"
    group: StringProperty()

    def execute(self, context):
        settings = context.scene.cfr_settings
        settings.review_group = self.group
        active = _active_item(settings)
        if active is None or _group(active) != self.group:
            for index, item in enumerate(settings.missing_files):
                if _group(item) == self.group:
                    settings.active_missing_index = index
                    break
        _tag_all_redraws()
        return {"FINISHED"}


class CFR_OT_wizard_step(Operator):
    bl_idname = "cfr.wizard_step"
    bl_label = "Change recovery step"
    bl_description = "Go to this workflow step without clearing results or starting a search"
    step: IntProperty(min=1, max=4, default=1)

    def execute(self, context):
        settings = context.scene.cfr_settings
        if self.step >= 3 and _RUNTIME["running"]:
            return {"CANCELLED"}
        settings.wizard_step = self.step
        _tag_all_redraws()
        return {"FINISHED"}


class CFR_OT_apply_auto_matching(Operator):
    bl_idname = "cfr.apply_auto_matching"
    bl_label = "Auto-match Now"
    bl_description = "Re-evaluate automatic selections using existing candidates; keep manual selections"

    def execute(self, context):
        settings = context.scene.cfr_settings
        if _RUNTIME["running"] or not _session_valid(context.scene):
            return {"CANCELLED"}
        settings.auto_fuzzy = True
        count, tied = _apply_automatic_matches(context.scene, settings.stage_threshold,
            settings.auto_ties, settings.auto_exact, True, reapply=True)
        settings.last_action = f"Auto-match: {count} selections; {tied} equal-score matches left for review."
        if count:
            settings.review_group = "PENDING"
            settings.active_missing_index = next(
                index for index, item in enumerate(settings.missing_files) if item.status == "PENDING")
        _tag_all_redraws()
        return {"FINISHED"}


class CFR_OT_recover(Operator):
    bl_idname = "cfr.recover"
    bl_label = "Recover & Save"
    bl_description = "Apply the selected replacements and save the entire open Blender project"

    @classmethod
    def poll(cls, context):
        return (context.scene is not None and _session_valid(context.scene)
                and not _RUNTIME["running"] and _pending_mapping_count(context.scene.cfr_settings) > 0)

    def execute(self, context):
        ok, message = _commit_pending_mappings(context.scene)
        context.scene.cfr_settings.last_action = message
        self.report({"INFO"} if ok else {"ERROR"}, message)
        _tag_all_redraws()
        return {"FINISHED"} if ok else {"CANCELLED"}


def _auto_options(layout, settings):
    box = layout.box()
    box.label(text="Automatic matching", icon="PREFERENCES")
    box.prop(settings, "auto_exact")
    box.prop(settings, "auto_fuzzy")
    row = box.row(align=True)
    row.enabled = settings.auto_fuzzy
    row.prop(settings, "stage_threshold", text="Minimum filename similarity (%)")
    row.prop(settings, "auto_ties")
    return box


def _information(layout, settings, step, counts):
    box = layout.box()
    _detection_summary(box, settings, compact=step != 1)
    box.separator()
    messages = {
        1: "Next: choose a search folder." if len(settings.missing_files) else "No missing references in the repair list. You can close File Rescue.",
        2: "Choose a folder and matching settings, then Start Search.",
        3: "Auto-match eligible suggestions now, or inspect a file manually. Next reviews your selections.",
        4: "Recover & Save applies selected replacements only. Close keeps your session.",
    }
    box.label(text=messages[step], icon="INFO")
    if step == 2:
        box.label(text=f"Search depth: {_display_scan_depth()} child-folder levels. Similarity is based on filenames.")
        if settings.scan_complete:
            box.label(text="Previous search retained. Next uses those results without rescanning.")
    elif step == 3:
        box.label(text=f"{counts['PENDING']} selected · {counts['REVIEW'] + counts['MISSING']} unresolved. Next does not select additional matches.")
        if settings.scan_complete and settings.stage_threshold < settings.scan_minimum:
            box.label(text=f"Cached candidates down to {settings.scan_minimum}%; search again for lower scores.", icon="INFO")
    elif step == 4:
        box.label(text=f"{counts['REVIEW'] + counts['MISSING']} unresolved · {counts['SKIPPED']} ignored · {counts['FIXED']} saved")
        if settings.recovery_summary:
            box.label(text=settings.recovery_summary, icon="CHECKMARK")
        if settings.backup_path:
            box.label(text="Backup: " + _display_path(settings.backup_path, 100), icon=ICON_SAVED)
        if counts["PENDING"]:
            box.label(text="Recovery saves the entire .blend, including other unsaved edits.", icon="INFO")
    running = _RUNTIME["running"] and _RUNTIME.get("mode") != "test"
    if running or settings.scan_status != "Ready":
        box.label(text=f"Hard drive search: {settings.scan_status} ({settings.scan_elapsed:.1f} s)",
                  icon="TIME" if running else "INFO")
    if running:
        if settings.scan_current_folder:
            box.label(text=_display_path(settings.scan_current_folder, 100), icon="FILE_FOLDER")
        box.operator("cfr.cancel_scan", text="Cancel Search", icon="CANCEL")
    if settings.last_action:
        import textwrap
        for line in textwrap.wrap(settings.last_action, width=145):
            box.label(text=line)
    if counts["PENDING"]:
        row = box.row(align=False)
        row.enabled = not _RUNTIME["running"]
        row.label(text=f"{counts['PENDING']} replacements selected, not yet applied", icon=ICON_MATCH_FOUND)
        row.operator("cfr.discard_pending_mappings", text="Discard Selections", icon="TRASH")
    return box


class CFR_OT_packed_info(Operator):
    bl_idname = "cfr.packed_info"
    bl_label = "Packed Assets"
    bl_description = "Packed files are included inside the Blender project file. They do not need to be searched for externally"

    def execute(self, context):
        self.report({"INFO"}, self.bl_description)
        return {"FINISHED"}


def _detection_summary(layout, settings, compact=False):
    totals = json.loads(settings.detection_totals or "{}")
    recovered = {}
    for item in settings.missing_files:
        if item.status == "FIXED":
            label = KIND_LABELS.get(item.kind, item.kind)
            recovered[label] = recovered.get(label, 0) + 1
    rows = []
    for label, values in sorted(totals.items()):
        number, found, packed, internal = (values + [0, 0])[:4]
        found += recovered.get(label, 0)
        rows.append((label, number + packed + internal, found, packed, internal, number - found))
    box = layout
    box.label(text="OPEN BLENDER PROJECT — ASSET CHECK", icon="FILE")
    total = sum(row[1] for row in rows)
    available = sum(row[2] + row[3] + row[4] for row in rows)
    missing = sum(row[5] for row in rows)
    packed = sum(row[3] for row in rows)
    row = box.row(align=True)
    row.label(text=f"{total:,} assets checked", icon="FILE")
    row.label(text=f"{available:,} available", icon="CHECKMARK")
    packed_row = row.row(align=True)
    packed_row.alignment = "LEFT"
    packed_row.operator("cfr.packed_info", text=f"{packed:,} packed", icon="INFO", emboss=False)
    row.label(text=f"{missing:,} missing", icon="X")
    if not compact:
        grid = box.column(align=True)
        for values in [("Asset type", "Total", "External OK", "Packed", "Internal", "Missing"), *rows]:
            row = grid.row(align=True)
            for j, value in enumerate(values):
                if j == 3:
                    row.operator("cfr.packed_info", text=str(value), emboss=False)
                else:
                    row.label(text=str(value), icon=("CHECKMARK" if j in {2, 4} else "X" if j == 5 else "NONE") if isinstance(value, int) else "NONE")
        box.label(text="Packed assets are stored inside the .blend; they do not need searching.")
        box.label(text="Internal includes generated images and built-in fonts. File Types filters repairs only.")
    return box


def _review_details(layout, settings):
    item = _active_item(settings)
    if item is None or _group(item) != settings.review_group:
        layout.label(text="Select a file from the list.", icon="INFO")
        return
    layout.label(text="Missing file", icon=_status_icon(item))
    layout.label(text=item.match_name or "Unnamed reference")
    path = layout.row(align=True)
    path.label(text="Original stored path:")
    path.operator("cfr.copy_path", text="Copy", icon="COPYDOWN").full_path = item.original_path
    layout.label(text=_display_path(item.original_path, 72))
    layout.separator()
    actions = layout.column()
    actions.enabled = not _RUNTIME["running"]
    if item.status == "PENDING":
        actions.label(text="Selected replacement", icon=ICON_MATCH_FOUND)
        actions.label(text=_display_path(item.resolved_path, 72))
        if item.candidates:
            actions.operator("cfr.preview_candidate", text="Preview / Change Candidate", icon="HIDE_OFF")
        row = actions.row(align=False)
        row.operator("cfr.choose_any_replacement", text="Browse for Replacement", icon="FILEBROWSER")
        row.operator("cfr.remove_pending_mapping", text="Remove Selection", icon="X")
    elif item.status == "SKIPPED":
        actions.operator("cfr.ignore_selected", text="Restore for Review", icon="LOOP_BACK")
    elif item.status == "FIXED":
        actions.label(text="Saved replacement: " + _display_path(item.resolved_path, 64), icon=ICON_SAVED)
    else:
        candidate = _active_candidate(item)
        if candidate:
            actions.label(text="Suggested replacement", icon=ICON_POSSIBLE_MATCH)
            actions.label(text=candidate.name or os.path.basename(candidate.path))
            actions.label(text=f"Filename similarity: {candidate.score}% — {candidate.match_type}")
            actions.label(text="Found at: " + _display_path(candidate.path, 64))
            row = actions.row(align=False)
            row.scale_y = 1.25
            row.operator("cfr.preview_candidate", text="Preview", icon="HIDE_OFF")
            row.operator("cfr.map_selected_candidate", text="Select Replacement", icon=ICON_MATCH_FOUND)
            if len(item.candidates) > 1:
                actions.label(text="Other suggested replacements (filename similarity)")
                actions.template_list("CFR_UL_candidates", "simple", item, "candidates", item,
                                      "active_candidate_index", rows=2, maxrows=2)
        else:
            actions.label(text="No suggested replacement. Choose a file or search a drive.", icon="INFO")
        actions.separator()
        row = actions.row(align=False)
        row.operator("cfr.choose_any_replacement", text="Browse for Replacement", icon="FILEBROWSER")
        row.separator()
        row.operator("cfr.search_drive_for_file", text="Search Drive", icon="DISK_DRIVE")
        row.separator()
        row.operator("cfr.ignore_selected", text="Ignore", icon="REMOVE")
        if settings.drive_search_ref_key == item.ref_key and settings.drive_results:
            actions.label(text=f"Drive search results ({len(settings.drive_results)})")
            actions.template_list("CFR_UL_drive_results", "simple", settings, "drive_results", settings,
                                  "active_drive_result_index", rows=2, maxrows=2)
            actions.operator("cfr.review_drive_result", text="Use Drive Search Candidates", icon="VIEWZOOM")
    actions.separator()
    actions.operator("cfr.show_linked_objects", text="Show All Linked Objects", icon="OUTLINER_OB_GROUP_INSTANCE")


def draw_simple(layout, context):
    settings = context.scene.cfr_settings
    step = settings.wizard_step
    counts = _counts(settings)
    total = len(settings.missing_files)
    unresolved = counts["REVIEW"] + counts["MISSING"]
    running = _RUNTIME["running"]

    progress = layout.row(align=True)
    steps = (("Detect", "FILE_REFRESH"), ("Search", "VIEWZOOM"),
             ("Review", "HIDE_OFF"), ("Recover", "FILE_TICK"))
    for index, (name, icon) in enumerate(steps, 1):
        button = progress.row(align=True)
        button.enabled = index <= step
        button.operator("cfr.wizard_step", text=f"{index}. {name}", icon=icon,
                        depress=index == step).step = index

    _information(layout, settings, step, counts)
    body = layout.column()
    if step == 1:
        options = body.row(align=True)
        options.enabled = not running
        options.menu("CFR_MT_file_type_filters", text="File Types", icon="DOWNARROW_HLT")
        options.operator("cfr.scan_missing_files", text="Rescan Missing Files", icon="FILE_REFRESH")
        body.template_list("CFR_UL_missing_files", "detect", settings, "missing_files",
                           settings, "active_missing_index", rows=min(5, max(2, total)), maxrows=5)
    elif step == 2:
        config = body.column()
        config.enabled = not running
        _auto_options(config, settings)
        folder = config.box()
        folder.label(text="Source folder", icon="FILE_FOLDER")
        row = folder.row(align=True)
        row.label(text=_display_path(settings.scan_root or "No folder selected", 85))
        row.operator("cfr.choose_scan_folder", text="Choose Folder", icon="FILEBROWSER")
        config.separator()
        search = config.row()
        search.scale_y = 1.4
        search.enabled = bool(settings.scan_root and unresolved)
        search.operator("cfr.start_folder_scan", text="Start Search", icon="VIEWZOOM", depress=True)
        config.separator()
    elif step == 3:
        automatic = body.row(align=False)
        automatic.enabled = not running
        automatic.prop(settings, "stage_threshold", text="Minimum similarity (%)")
        automatic.prop(settings, "auto_ties", text="Allow equal scores")
        automatic.operator("cfr.apply_auto_matching", text=f"Auto-match at {settings.stage_threshold}%+",
                           icon=ICON_MATCH_FOUND, depress=True)
        body.separator()
        tabs = body.row(align=True)
        for key, name, icon in GROUPS:
            tab = tabs.row(align=True)
            tab.enabled = counts[key] > 0
            tab.operator("cfr.review_group", text=f"{name} ({counts[key]})", icon=icon,
                         depress=settings.review_group == key).group = key
        workspace = body.box()
        split = workspace.split(factor=0.40)
        left = split.column()
        right = split.column()
        left.label(text="Files in selected category")
        if counts.get(settings.review_group, 0):
            left.template_list("CFR_UL_review_group", "simple", settings, "missing_files",
                               settings, "active_missing_index", rows=5, maxrows=5)
            _review_details(right, settings)
        else:
            left.label(text="No files in this category.", icon="INFO")
            right.label(text="Choose another category above.")
    else:
        if counts["PENDING"]:
            actions = body.column()
            actions.enabled = not running
            actions.prop(settings, "backup_before_save")
            actions.operator("cfr.preview_staged_mappings", text="Review Changes", icon="HIDE_OFF")
            row = actions.row()
            row.scale_y = 1.4
            row.operator("cfr.recover", text=f"Recover & Save ({counts['PENDING']})", icon="FILE_TICK")
        elif unresolved:
            body.label(text="No replacements selected. Go Back to review.", icon="INFO")

    layout.separator()
    nav = layout.row(align=False)
    back = nav.row()
    back.enabled = step > 1
    back.operator("cfr.wizard_step", text="Back", icon="TRIA_LEFT").step = max(1, step - 1)
    nav.separator()
    center = nav.row(align=False)
    center.scale_x = 0.6
    center.operator("cfr.show_intro", text="Info", icon="INFO").open_main_after = False
    center.separator()
    center.operator("cfr.scan_settings", text="Settings", icon="PREFERENCES")
    nav.separator()
    forward = nav.row()
    forward.enabled = (step == 1 and total > 0) or (step == 2 and not running and (settings.scan_complete or counts["PENDING"] > 0 or counts["REVIEW"] > 0)) or (step == 3 and not running)
    target = 4 if step == 2 and unresolved == 0 else min(4, step + 1)
    forward.operator("cfr.wizard_step", text="Next" if step != 3 else f"Next: Recover ({counts['PENDING']})", icon="TRIA_RIGHT").step = target
