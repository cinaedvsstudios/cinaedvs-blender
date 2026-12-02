# SPDX-FileCopyrightText: 2026 Chris
# SPDX-License-Identifier: GPL-3.0-or-later

"""Blender lists, menus, dialogs, and launcher panel for CINAEDVS File Rescue."""

from .core import *
from .properties import *
from .operators import *
from .wizard import draw_simple

# -----------------------------------------------------------------------------
# Scene list widgets
# -----------------------------------------------------------------------------

class CFR_UL_missing_files(UIList):
    bl_idname = "CFR_UL_missing_files"

    def filter_items(self, context, data, propname):
        """Hide only staged rows when requested.

        In Blender UILists, bitflag_filter_item marks a row as visible.
        v0.9 inverted this flag, which hid every valid row. This explicit
        implementation keeps all normal rows visible and only removes staged
        rows when the user chooses Hide Staged.
        """
        items = getattr(data, propname)
        settings = context.scene.cfr_settings
        visible_flag = self.bitflag_filter_item
        flags = [
            visible_flag
            if settings.show_staged_matches or item.status != "PENDING"
            else 0
            for item in items
        ]
        return flags, []

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if self.layout_type in {"DEFAULT", "COMPACT"}:
            row = layout.row(align=True)
            row.label(text=_status_text(item), icon=_status_icon(item))
            row.label(text=item.match_name or "Blank / unnamed reference")
            kind = row.row(align=True)
            kind.alignment = "RIGHT"
            kind.label(text=KIND_LABELS.get(item.kind, item.kind))
        else:
            layout.label(text=item.match_name or "Blank / unnamed reference", icon=_status_icon(item))


class CFR_UL_candidates(UIList):
    bl_idname = "CFR_UL_candidates"

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if self.layout_type in {"DEFAULT", "COMPACT"}:
            row = layout.row(align=True)
            row.label(text=f"[{item.score}%]", icon="FILE")
            row.label(text=item.name or _display_path(item.path, 66))
            state = row.row(align=True)
            state.alignment = "RIGHT"
            state.label(text=item.match_type)
        else:
            layout.label(text=item.name or _display_path(item.path, 66), icon="FILE")


class CFR_UL_staged_preview(UIList):
    bl_idname = "CFR_UL_staged_preview"

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        row.label(text="[~] Match Found", icon=ICON_MATCH_FOUND)
        row.label(text=_display_path(item.name or _match_name(item.path), 34), icon="FILE")
        tail = row.row(align=True)
        tail.alignment = "RIGHT"
        tail.label(text=_display_path(item.kind, 24))


class CFR_UL_browser_folders(UIList):
    bl_idname = "CFR_UL_browser_folders"

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        layout.label(text=item.name or item.path, icon="FILE_FOLDER")


class CFR_UL_drive_results(UIList):
    bl_idname = "CFR_UL_drive_results"

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        row = layout.row(align=True)
        row.label(text=f"[{item.score}%]", icon="FILE")
        row.label(text=item.name or _display_path(item.path, 52))
        label = row.row(align=True)
        label.alignment = "RIGHT"
        label.label(text=item.match_type)


class CFR_UL_linked_objects(UIList):
    bl_idname = "CFR_UL_linked_objects"

    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        if self.layout_type in {"DEFAULT", "COMPACT"}:
            row = layout.row(align=True)
            row.label(text=item.object_name, icon="OBJECT_DATA")
            row.label(text=item.object_type)
            detail = item.material_name or item.usage or "Direct object use"
            row.label(text=_display_path(detail, 38))
            tail = row.row(align=True)
            tail.alignment = "RIGHT"
            tail.label(text=_display_path(item.collection_name, 28))
        else:
            layout.label(text=item.object_name, icon="OBJECT_DATA")

# -----------------------------------------------------------------------------
# File-type menu and launch popup
# -----------------------------------------------------------------------------

class CFR_MT_file_type_filters(Menu):
    bl_idname = "CFR_MT_file_type_filters"
    bl_label = "File Types"
    bl_description = "Choose which asset types to include in the repair list"

    def draw(self, context):
        settings = context.scene.cfr_settings
        layout = self.layout
        row = layout.row(align=True)
        row.operator("cfr.set_all_filters", text="All", icon="CHECKMARK")
        row.operator("cfr.clear_all_filters", text="Clear All", icon="X")
        layout.separator()
        layout.prop(settings, "filter_materials")
        layout.prop(settings, "filter_models")
        layout.prop(settings, "filter_video")
        layout.prop(settings, "filter_audio")
        layout.prop(settings, "filter_fonts")
        layout.prop(settings, "filter_caches")
        layout.prop(settings, "filter_other")



def _filter_button_text(settings):
    """Return compact text for the File Types menu button."""
    filter_names = (
        ("Textures", settings.filter_materials),
        ("Models", settings.filter_models),
        ("Video", settings.filter_video),
        ("Audio", settings.filter_audio),
        ("Fonts", settings.filter_fonts),
        ("Caches", settings.filter_caches),
        ("Other", settings.filter_other),
    )
    selected = [name for name, enabled in filter_names if enabled]
    if len(selected) == len(filter_names):
        return "All File Types"
    if not selected:
        return "No File Types"
    if len(selected) == 1:
        return selected[0]
    return f"{len(selected)} Types Selected"


def _status_counts(settings):
    """Count the stored rows without changing the displayed list."""
    counts = {"FIXED": 0, "PENDING": 0, "REVIEW": 0, "MISSING": 0, "SKIPPED": 0}
    for item in settings.missing_files:
        counts[item.status] = counts.get(item.status, 0) + 1
    return counts


def _draw_advanced_ui(layout, context, in_popup=True):
    """A mirrored two-column workspace for missing and source files.

    Both top cards have the same sequence: header, two concise information rows,
    a toolbar, then a ten-row file list. The two lower cards are both Details
    cards and retain a consistent minimum visual height.
    """
    settings = context.scene.cfr_settings
    layout.use_property_split = False
    layout.use_property_decorate = False

    split = layout.split(factor=0.50)
    left = split.column(align=False)
    right = split.column(align=False)
    counts = _status_counts(settings)

    # ------------------------------------------------------------------
    # TOP LEFT — MISSING FILES
    # ------------------------------------------------------------------
    missing_card = left.box()
    missing_header = missing_card.row(align=True)
    missing_header.scale_y = 1.35
    missing_header.prop(settings, "adv_missing", text="MISSING FILES",
                        icon="TRIA_DOWN" if settings.adv_missing else "TRIA_RIGHT", emboss=False)
    missing_total = missing_header.row(align=True)
    missing_total.alignment = "RIGHT"
    visible_count = _visible_missing_count(settings)
    if settings.show_staged_matches:
        missing_total.label(text=f"{visible_count} listed")
    else:
        hidden = _pending_mapping_count(settings)
        missing_total.label(text=f"{visible_count} visible · {hidden} staged hidden")

    if settings.adv_missing:
        missing_summary = missing_card.row(align=True)
        missing_summary.label(
            text=(
                f"{counts.get('FIXED', 0)} saved · "
                f"{counts.get('PENDING', 0)} matches found · "
                f"{counts.get('REVIEW', 0)} need review · "
                f"{counts.get('MISSING', 0) + counts.get('NOT_FOUND', 0)} unresolved"
            ),
            icon="INFO",
        )
        linked_button = missing_summary.row(align=True)
        linked_button.alignment = "RIGHT"
        linked_button.enabled = _active_item(settings) is not None
        linked_button.operator("cfr.show_linked_objects", text="Show All Linked Objects", icon="OUTLINER_OB_GROUP_INSTANCE")
        missing_card.label(
            text="Exact names are staged · nothing changes until Recover & Save",
            icon=ICON_MATCH_FOUND,
        )

        missing_toolbar = missing_card.row(align=True)
        missing_toolbar.scale_y = 1.14
        missing_toolbar.menu(
            "CFR_MT_file_type_filters",
            text=_filter_button_text(settings),
            icon="DOWNARROW_HLT",
        )
        visibility = missing_toolbar.operator(
            "cfr.toggle_staged_visibility",
            text="Hide Staged" if settings.show_staged_matches else "Show Staged",
            icon="HIDE_ON" if settings.show_staged_matches else "HIDE_OFF",
        )
        missing_toolbar.operator(
            "cfr.scan_missing_files",
            text="Rescan Missing Files",
            icon="VIEWZOOM",
            depress=True,
        )

        missing_card.template_list(
            "CFR_UL_missing_files", "", settings, "missing_files", settings,
            "active_missing_index", rows=10,
        )

    # ------------------------------------------------------------------
    # TOP RIGHT — SOURCE FILES
    # ------------------------------------------------------------------
    source_card = right.box()
    source_header = source_card.row(align=True)
    source_header.scale_y = 1.35
    source_header.prop(settings, "adv_source", text="SOURCE FILES",
                       icon="TRIA_DOWN" if settings.adv_source else "TRIA_RIGHT", emboss=False)
    source_index = source_header.row(align=True)
    source_index.alignment = "RIGHT"
    source_index.label(
        text=(
            f"{settings.scanned_folders:,} folders · {settings.scanned_files:,} files"
            if settings.scanned_folders or settings.scanned_files
            else "Not indexed"
        ),
        icon="INFO",
    )

    if settings.adv_source:
        source_path_row = source_card.row(align=True)
        source_path_row.enabled = not _RUNTIME["running"]
        source_path_row.label(
            text=_display_path(settings.scan_root or "No source folder selected", 38),
            icon="FILE_FOLDER",
        )
        source_path_row.operator(
            "cfr.choose_scan_folder",
            text="Choose Source Folder",
            icon="FILEBROWSER",
            depress=True,
        )
        source_card.label(
            text=f"Controlled recursive scan: selected folder plus {_display_scan_depth()} child levels.",
            icon="LOCKED",
        )

        source_toolbar = source_card.row(align=True)
        source_toolbar.scale_y = 1.14
        source_toolbar.enabled = not _RUNTIME["running"]
        source_toolbar.operator("cfr.up_folder", text="Up", icon="TRIA_UP")
        source_toolbar.operator("cfr.refresh_folders", text="Refresh", icon="FILE_REFRESH")
        source_toolbar.operator("cfr.open_selected_folder", text="Open", icon="TRIA_RIGHT")
        scan_row = source_card.row(align=True)
        scan_row.enabled = not _RUNTIME["running"]
        scan_row.operator("cfr.start_folder_scan", text="Search Folder", icon="VIEWZOOM")

        source_card.template_list(
            "CFR_UL_browser_folders", "", settings, "browser_folders", settings,
            "active_browser_index", rows=10,
        )

    # ------------------------------------------------------------------
    # LOWER LEFT — DETAILS
    # ------------------------------------------------------------------
    missing_details = left.box()
    missing_details_header = missing_details.row(align=True)
    missing_details_header.scale_y = 1.18
    missing_details_header.prop(settings, "adv_details", text="DETAILS",
        icon="TRIA_DOWN" if settings.adv_details else "TRIA_RIGHT", emboss=False)

    item = _active_item(settings)
    if settings.adv_details:
        if item is None:
            missing_details.label(text="Select a missing file to inspect it.", icon="INFO")
            missing_details.label(text="Exact filename matches are mapped automatically.")
            missing_details.label(text="Possible fuzzy matches stay here for review.")
            missing_details.label(text="")
            missing_details.label(text="")
            missing_details.label(text="")
        else:
            if item.status != "REVIEW":
                missing_details.label(
                    text=f"{_status_text(item)}  {_display_path(item.match_name or 'Blank / unnamed reference', 54)}",
                    icon=_status_icon(item),
                )
            else:
                missing_details.label(
                    text=_display_path(item.match_name or "Blank / unnamed reference", 62),
                    icon=ICON_POSSIBLE_MATCH,
                )
            missing_details.label(text=_display_path(KIND_LABELS.get(item.kind, item.kind), 54))

            # Tooltip and Copy preserve the full path.
            original_row = missing_details.row(align=True)
            original_row.label(text="Original:")
            hover_path = original_row.operator(
                "cfr.copy_path",
                text=_display_path(item.original_path or "No stored path", 42),
                icon="FILE",
            )
            hover_path.full_path = item.original_path
            copy_path = original_row.operator("cfr.copy_path", text="Copy", icon="COPYDOWN")
            copy_path.full_path = item.original_path

            if item.status == "PENDING":
                staged = missing_details.box()
                staged.label(text="MATCH FOUND — NOT APPLIED YET", icon=ICON_MATCH_FOUND)
                staged.label(text=_display_path(item.resolved_path, 68), icon="FILE")
                staged.label(text="Recover & Save applies this path to Blender and saves the .blend file.", icon="INFO")
                staged_actions = staged.row(align=True)
                staged_actions.operator("cfr.choose_any_replacement", text="Browse for Replacement", icon="FILEBROWSER")
                staged_actions.operator("cfr.remove_pending_mapping", text="Remove Match", icon="X")
            elif item.status == "REVIEW" and item.candidates:
                candidate_header = missing_details.row(align=True)
                candidate_header.label(
                    text=(
                        f"Possible Matches — {len(item.candidates)} for "
                        f"{_display_path(item.match_name, 44)}"
                    ),
                    icon=ICON_POSSIBLE_MATCH,
                )
                missing_details.template_list(
                    "CFR_UL_candidates", "", item, "candidates", item,
                    "active_candidate_index", rows=2,
                )
                candidate_actions = missing_details.row(align=True)
                candidate_actions.operator("cfr.preview_candidate", text="Preview / Stage Match", icon="HIDE_OFF")
                threshold = candidate_actions.row(align=True)
                threshold.scale_x = 0.42
                threshold.prop(settings, "stage_threshold", text="")
                candidate_actions.operator(
                    "cfr.stage_matches_above_threshold",
                    text=f"Stage ≥ {settings.stage_threshold}%",
                    icon=ICON_MATCH_FOUND,
                    depress=True,
                )
                candidate_actions.operator("cfr.choose_any_replacement", text="Browse for Replacement", icon="FILEBROWSER")
                missing_details.prop(settings, "auto_ties")
                missing_details.operator("cfr.ignore_selected", text="Ignore", icon="REMOVE")
                candidate = _active_candidate(item)
                if candidate:
                    missing_details.label(text=_display_path(candidate.path, 85), icon="FILE_FOLDER")
            elif item.status == "FIXED":
                missing_details.label(text="Recovered and saved.", icon=ICON_SAVED)
            else:
                missing_details.label(text=item.note or "No candidate needs review.")
                missing_details.label(text="")
                missing_details.label(text="")
                manual = missing_details.row(align=True)
                manual.operator("cfr.choose_any_replacement", text="Browse for Replacement", icon="FILEBROWSER")
                manual.operator("cfr.search_drive_for_file", text="Search HDD for This File", icon="DISK_DRIVE")
                manual.operator("cfr.ignore_selected", text="Restore" if item.status == "SKIPPED" else "Ignore", icon="REMOVE")

    # ------------------------------------------------------------------
    # LOWER RIGHT — SOURCE DETAILS / FULL-DRIVE RESULTS
    # ------------------------------------------------------------------
    drive_for_active = bool(item and settings.drive_search_ref_key == item.ref_key)
    source_details = right.box()
    source_details_header = source_details.row(align=True)
    source_details_header.scale_y = 1.18
    source_details_header.prop(settings, "adv_drive",
        text="DRIVE SEARCH RESULTS" if drive_for_active else "SOURCE SCAN DETAILS",
        icon="TRIA_DOWN" if settings.adv_drive else "TRIA_RIGHT", emboss=False)

    if settings.adv_drive:
        if drive_for_active:
            source_details.label(text=f"Target: {settings.drive_search_target}", icon="FILE")
            source_details.label(
                text=_display_path(settings.drive_search_root or "No drive selected", 70),
                icon="DISK_DRIVE",
            )
            if _RUNTIME["running"] and _RUNTIME.get("mode") == "drive":
                source_details.label(
                    text=f"Searching {settings.scanned_folders:,} folders · {settings.scanned_files:,} files",
                    icon="TIME",
                )
            elif settings.drive_results:
                source_details.label(
                    text=f"{len(settings.drive_results)} result(s) · {settings.drive_search_denied:,} inaccessible folder(s) skipped",
                    icon="INFO",
                )
                source_details.template_list(
                    "CFR_UL_drive_results", "", settings, "drive_results", settings,
                    "active_drive_result_index", rows=4,
                )
                drive_actions = source_details.row(align=True)
                drive_actions.operator(
                    "cfr.review_drive_result",
                    text="Preview / Stage Match Result",
                    icon="HIDE_OFF",
                )
            else:
                source_details.label(text="No usable filename match found on this drive.", icon="ERROR")
                source_details.label(text=f"{settings.drive_search_denied:,} inaccessible folder(s) were skipped.")
                source_details.label(text="Browse for Replacement lets you select a local file.")

            drive_scan = source_details.row(align=True)
            drive_scan.scale_y = 1.14
            if _RUNTIME["running"] and _RUNTIME.get("mode") == "drive":
                drive_scan.enabled = True
                drive_scan.operator("cfr.cancel_scan", text="Cancel Drive Search", icon="CANCEL")
            else:
                drive_scan.operator("cfr.search_drive_for_file", text="Search Another Drive", icon="DISK_DRIVE")
        else:
            source_details.label(text="Selected source folder", icon="FILE_FOLDER")
            source_details.label(text=_display_path(settings.scan_root or "No source folder selected", 70))
            source_details.label(text=f"Scope: selected folder plus up to {_display_scan_depth()} child levels.", icon="LOCKED")
            source_details.label(text="Exact filenames map automatically; fuzzy names remain for review.")
            source_details.label(text="")
            source_details.label(text="")

            source_scan = source_details.row(align=True)
            source_scan.scale_y = 1.14
            source_scan.operator(
                "cfr.start_folder_scan",
                text="Rescan Folder + Children",
                icon="VIEWZOOM",
                depress=True,
            )
            cancel = source_scan.row(align=True)
            cancel.enabled = _RUNTIME["running"]
            cancel.operator("cfr.cancel_scan", text="Cancel", icon="CANCEL")

    # One compact full-width status strip at the very bottom.
    footer = layout.box()
    status_text = _display_path(settings.scan_status, 82)
    action_text = _display_path(settings.last_action, 120)
    footer_row = footer.row(align=True)
    footer_row.label(text=status_text, icon="TIME" if _RUNTIME["running"] else "INFO")
    if action_text:
        footer_row.separator(factor=0.75)
        footer_row.label(text=action_text)

    # Pending mappings require explicit recovery.
    pending = _pending_mapping_count(settings)
    if pending:
        pending_row = layout.row(align=True)
        pending_row.alignment = "CENTER"
        pending_row.enabled = not _RUNTIME["running"]
        pending_row.label(text=f"{pending} match(es) found — not applied to Blender yet", icon=ICON_MATCH_FOUND)
        pending_row.operator("cfr.discard_pending_mappings", text="Discard Staged Matches", icon="TRASH")
        pending_row.operator("cfr.preview_staged_mappings", text="Preview Changes", icon="HIDE_OFF")
        layout.prop(settings, "backup_before_save")
        layout.operator("cfr.recover", text=f"Recover & Save ({pending})", icon="FILE_TICK")

    if _RUNTIME["running"]:
        layout.operator("cfr.cancel_scan", text="Cancel Active Scan", icon="CANCEL")


def _draw_rescue_ui(layout, context, in_popup=True):
    settings = context.scene.cfr_settings
    layout.separator()
    mode = layout.row(align=True)
    mode.scale_y = 1.2
    mode.prop(settings, "ui_mode", expand=True)
    layout.separator()
    if settings.ui_mode == "SIMPLE":
        draw_simple(layout, context)
        return
    _draw_advanced_ui(layout, context, in_popup)
    footer_actions = layout.row(align=True)
    footer_actions.alignment = "CENTER"
    show_info = footer_actions.operator("cfr.show_intro", text="Info", icon="INFO")
    show_info.open_main_after = False
    footer_actions.operator("cfr.scan_settings", text="Settings", icon="PREFERENCES")


class CFR_OT_install_update(Operator):
    bl_idname = "cfr.install_update"
    bl_label = "Install Update from ZIP"
    bl_description = "Open Blender's native local ZIP installer; no download or automatic update"
    repo_module: StringProperty()

    def invoke(self, context, event):
        if _RUNTIME["running"]:
            self.report({"WARNING"}, "Finish or cancel the scan first")
            return {"CANCELLED"}
        pending = sum(_pending_mapping_count(scene.cfr_settings) for scene in bpy.data.scenes
                      if _session_valid(scene))
        if pending:
            return context.window_manager.invoke_props_dialog(
                self, width=460, title="Install update and discard previous matches?",
                confirm_text="Continue to ZIP", cancel_default=True)
        return self.execute(context)

    def draw(self, context):
        self.layout.label(text="Installing an update discards the temporary recovery session.", icon="ERROR")
        self.layout.label(text="No selected replacement paths will be applied.")
        self.layout.label(text="Cancel the ZIP picker to keep your current session.")

    def execute(self, context):
        if _RUNTIME["running"]:
            return {"CANCELLED"}
        repo = next((r for r in context.preferences.extensions.repos if r.module == self.repo_module), None)
        if repo is None or repo.use_remote_url:
            self.report({"WARNING"}, "Use Blender's Extensions preferences for repository updates")
            return {"CANCELLED"}
        try:
            result = bpy.ops.extensions.package_install_files("INVOKE_DEFAULT",
                filter_glob="*.zip", repo=self.repo_module, enable_on_install=True, overwrite=True)
        except RuntimeError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"CANCELLED"} if "CANCELLED" in result else {"FINISHED"}


class CFR_OT_scan_settings(Operator):
    bl_idname = "cfr.scan_settings"
    bl_label = "File Rescue Settings"
    bl_description = "Adjust source scan limits and filename matching preferences"

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(
            self,
            width=460,
            title="File Rescue Settings",
            confirm_text="Close",
            cancel_default=False,
        )

    def execute(self, context):
        return {"FINISHED"}

    def draw(self, context):
        prefs = _scan_preferences()
        if prefs is None:
            self.layout.label(text="Extension preferences are not available.", icon="ERROR")
            return
        _draw_scan_preferences(self.layout, prefs)
        self.layout.separator()
        self.layout.operator("wm.save_userpref", text="Save Blender Preferences", icon="FILE_TICK")


class CFR_OT_run_diagnostic_test(Operator):
    bl_idname = "cfr.run_diagnostic_test"
    bl_label = "Run File Rescue Test"
    bl_description = "Test the actual scanner process on temporary sample files without changing your project"

    def execute(self, context):
        ok, message = _start_diagnostic_test(context.scene)
        self.report({"INFO"} if ok else {"WARNING"}, message)
        _tag_all_redraws()
        return {"FINISHED"} if ok else {"CANCELLED"}


class CFR_OT_copy_test_log(Operator):
    bl_idname = "cfr.copy_test_log"
    bl_label = "Copy File Rescue Test Log"
    bl_description = "Copy diagnostic results and recent scanner errors to the clipboard"

    def execute(self, context):
        context.window_manager.clipboard = _diagnostic_log()
        self.report({"INFO"}, "File Rescue diagnostic log copied.")
        return {"FINISHED"}


class CFR_OT_restore_scan_defaults(Operator):
    bl_idname = "cfr.restore_scan_defaults"
    bl_label = "Restore File Rescue Defaults"
    bl_description = "Reset only File Rescue's five scan preferences"

    def execute(self, context):
        prefs = _scan_preferences()
        if prefs is None:
            return {"CANCELLED"}
        for name in ("scan_depth", "scan_file_limit", "fuzzy_similarity", "candidate_limit", "drive_result_limit"):
            prefs.property_unset(name)
        _tag_all_redraws()
        return {"FINISHED"}


def _update_intro_visibility(self, context):
    """Persist the guide choice immediately, including when the guide is cancelled."""
    try:
        context.scene.cfr_settings.hide_intro = bool(self.dont_show_again)
    except Exception:
        pass


class CFR_OT_show_intro(Operator):
    bl_idname = "cfr.show_intro"
    bl_label = "How CINAEDVS File Rescue Works"
    bl_description = "Show the CINAEDVS File Rescue workflow guide"
    bl_options = {"REGISTER"}

    guide_topic: EnumProperty(items=(
        ("WORKFLOW", "Workflow", "Detection, navigation and session"),
        ("MATCH", "Matching", "Automatic and manual matching"),
        ("SAVE", "Recovery", "Review, backup and save"),
        ("PREVIEW", "Previews", "Linked objects and memory warnings"),
        ("SETTINGS", "Settings", "Limits, diagnostics and compatibility"),
    ), default="WORKFLOW")
    open_main_after: BoolProperty(options={"HIDDEN"}, default=True)
    dont_show_again: BoolProperty(
        name="Don't show this again",
        default=False,
        update=_update_intro_visibility,
        description="Skip this guide next time CINAEDVS File Rescue is launched",
    )

    def invoke(self, context, event):
        self.dont_show_again = context.scene.cfr_settings.hide_intro
        return context.window_manager.invoke_props_dialog(
            self,
            width=820,
            title="CINAEDVS File Rescue — Quick Guide",
            confirm_text="Continue" if self.open_main_after else "Close",
            cancel_default=True,
        )

    def execute(self, context):
        settings = context.scene.cfr_settings
        settings.hide_intro = self.dont_show_again
        if self.open_main_after:
            bpy.ops.cfr.launch("INVOKE_DEFAULT", skip_intro=True)
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = False
        layout.use_property_decorate = False

        layout.label(text=f"File Rescue {APP_VERSION} — User Guide", icon="INFO")
        layout.prop(self, "guide_topic", expand=True)
        box = layout.box()
        topics = {
            "WORKFLOW": (
                "Detect: totals include available external files, packed and internal assets.",
                "Packed files are inside the .blend; they do not need recovery.",
                "File Types filters repairs, not the project inventory.",
                "Rescan Missing Files rechecks references and keeps unchanged matches.",
                "Search: choose a folder, set automatic matching, then Start Search.",
                "Review: use category tabs, Auto-match, or inspect a suggested file.",
                "Recover: review selected mappings and Recover & Save.",
                "Advanced: manual folder browsing, filters, drive search and bulk tools.",
                "Back, Next, Simple/Advanced and Close/Cancel keep the live session.",
                "Loading another file or disabling the extension ends the session.",
            ),
            "MATCH": (
                "Unique exact filenames can be selected automatically.",
                "Similar names use the chosen percentage (80% initially).",
                "Similarity compares filenames, not pixels or file contents.",
                "Equal top scores stay for review unless you explicitly allow ties.",
                "Auto-match reuses candidates and preserves manual selections.",
                "Below the cached minimum, search again to discover more matches.",
                "Preview cycles candidates with Previous/Next; Select Replacement stages one.",
                "Browse for Replacement picks a local file; Search Drive searches one drive.",
                "Ignore is reversible. Remove Selection or Discard clears staged choices.",
                "Pattern paths such as UDIMs and sequences need manual verification.",
            ),
            "SAVE": (
                "Ready to recover means selected, not yet applied.",
                "Recover & Save changes external paths and saves the entire .blend.",
                "Save As first if the project has never been saved.",
                "Backup copies the last saved .blend before recovery; enabled initially.",
                "Unsaved edits are not part of that backup.",
                "Review Changes shows the proposed replacements before saving.",
                "Unresolved and ignored references stay unchanged.",
                "Check the repaired materials and render before trusting fuzzy matches.",
                "Close and Cancel keep selections temporarily; neither applies changes.",
            ),
            "PREVIEW": (
                "Show All Linked Objects lists uses of the selected reference in this scene.",
                "Select a row, then Preview Selected Object.",
                "Solid uses neutral shading; Material Preview attempts to render materials.",
                "Rotate, zoom and reset affect the temporary preview only.",
                "Complex geometry or material mode may need substantial RAM or VRAM.",
                "Save first; a confirmation reduces surprises but cannot prevent crashes.",
                "Missing dependencies, modifiers or unsupported objects may affect previews.",
            ),
            "SETTINGS": (
                "Defaults: six child-folder levels and up to 100,000 files per folder search.",
                "Candidate minimum 56%, up to eight suggestions; drive result cap 32.",
                "Settings changes affect future searches; save Blender preferences to retain them.",
                "Depth/file caps and inaccessible folders can leave files undiscovered.",
                "Run Test checks the scanner on temporary fixtures, not your actual scene.",
                "Copy Test Log may contain private paths; review it before sharing.",
                "Files and clipboard permissions are used locally; no network scanning.",
                "Local installs: Install Update from ZIP opens Blender\'s own installer.",
                "Repository installs: update through Blender Extensions preferences.",
                "Windows x64; Blender 5.0+ (tested on 5.2.1).",
            ),
        }
        for line in topics[self.guide_topic]:
            box.label(text=line)
        if self.open_main_after:
            layout.prop(self, "dont_show_again")


class CFR_OT_launch(Operator):
    bl_idname = "cfr.launch"
    bl_label = "CINAEDVS File Rescue"
    bl_description = "Open CINAEDVS File Rescue"
    bl_options = {"REGISTER"}

    skip_intro: BoolProperty(options={"HIDDEN"}, default=False)

    def invoke(self, context, event):
        settings = context.scene.cfr_settings
        # A live session is shared by both views and can be reopened without rescanning.
        if not _session_valid(context.scene):
            old_scene = next((scene for scene in bpy.data.scenes if _session_valid(scene)), None)
            if _RUNTIME["running"] or (old_scene and _pending_mapping_count(old_scene.cfr_settings)):
                self.report({"WARNING"}, "Return to the active recovery scene and finish or discard its selections first.")
                return {"CANCELLED"}
            scan_missing_references(context.scene)
            if settings.scan_root and os.path.isdir(bpy.path.abspath(settings.scan_root)):
                _refresh_browser_folder_list(settings)

        # Native dialog supports UIList rows.
        return context.window_manager.invoke_props_dialog(
            self,
            width=1180,
            title="CINAEDVS File Rescue",
            confirm_text="Close",
            cancel_default=True,
        )

    def execute(self, context):
        # Closing is not a recovery action. Keep the live session until file load,
        # explicit rescan/discard, or add-on shutdown.
        return {"FINISHED"}

    def cancel(self, context):
        pass

    def draw(self, context):
        _draw_rescue_ui(self.layout, context, in_popup=False)


class CFR_PT_launcher(Panel):
    bl_label = "CINAEDVS File Rescue"
    bl_idname = "CFR_PT_launcher"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CINAEDVS"

    def draw(self, context):
        layout = self.layout
        layout.scale_y = 1.65
        layout.operator("cfr.launch", text="Launch", icon="PLAY")

__all__ = ['CFR_UL_missing_files', 'CFR_UL_candidates', 'CFR_UL_staged_preview', 'CFR_UL_browser_folders', 'CFR_UL_drive_results', 'CFR_UL_linked_objects', 'CFR_MT_file_type_filters', '_filter_button_text', '_status_counts', '_draw_rescue_ui', '_update_intro_visibility', 'CFR_OT_show_intro', 'CFR_OT_scan_settings', 'CFR_OT_run_diagnostic_test', 'CFR_OT_copy_test_log', 'CFR_OT_restore_scan_defaults', 'CFR_OT_launch', 'CFR_PT_launcher']
