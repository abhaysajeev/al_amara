"""
AL AMARA — Post-install / Post-migrate Setup
=============================================
Ensures:
  - Amara IntraNet workspace hierarchy exists (main + child workspaces)
  - Custom DocPerm entries for our roles on Employee, Department, Designation
  - Module Profile "System Admin Modules" blocks out-of-scope modules
  - System Admin users get the Module Profile assigned

Workspaces created (matching Amara IntraNet requirements from PDF):
  1. Amara IntraNet  (landing hub)
     ├── HRMS           (Employee Management)
     ├── IT Department  (Assets & Support)
     ├── Document Control (Shared Docs)
     ├── Administration  (Users & Roles)
     ├── HSE & Safety   (Reports placeholder)
     └── Project Tracker
"""

import json
import frappe
from al_amara.patches import apply_patches

# ---------------------------------------------------------------------------
# Module-level constants
# ---------------------------------------------------------------------------

OUT_OF_SCOPE_MODULES = [
    "Accounts", "Buying", "CRM", "Selling", "Manufacturing", "Stock",
    "Subcontracting", "Maintenance", "ERPNext Integrations", "Integrations",
    "Website", "Portal", "Telephony", "Regional", "EDI",
    "Bulk Transaction", "Social", "Quality Management",
]

CUSTOM_PERMISSIONS = [
    {"parent": "Employee", "role": "HR Admin",            "read": 1, "write": 1, "create": 1, "delete": 1, "select": 1, "report": 1, "export": 1, "import": 1, "share": 1, "print": 1, "email": 1},
    {"parent": "Employee", "role": "Department Manager",  "read": 1, "select": 1, "report": 1, "export": 1, "print": 1, "email": 1},
    {"parent": "Employee", "role": "IT Admin",            "read": 1, "select": 1, "report": 1, "export": 1, "print": 1, "email": 1},
    {"parent": "Department", "role": "HR Admin",           "read": 1, "write": 1, "create": 1, "delete": 1, "select": 1},
    {"parent": "Department", "role": "Department Manager", "read": 1, "select": 1},
    {"parent": "Department", "role": "IT Admin",           "read": 1, "select": 1},
    {"parent": "Designation", "role": "HR Admin",           "read": 1, "write": 1, "create": 1, "delete": 1, "select": 1},
    {"parent": "Designation", "role": "Department Manager", "read": 1, "select": 1},
    {"parent": "Designation", "role": "IT Admin",           "read": 1, "select": 1},
]

# ---------------------------------------------------------------------------
# Workspace definitions
# ---------------------------------------------------------------------------

def _make_content(*blocks):
    """Serialise EditorJS workspace content blocks to JSON string."""
    return json.dumps(list(blocks))


# ── 1. Amara IntraNet (landing hub) ────────────────────────────────────────
# No shortcut blocks — sidebar handles workspace navigation.
# Show only quick-access DocType cards.
_MAIN_CONTENT = _make_content(
    {"id": "aa_hdr_welcome", "type": "header",
     "data": {"text": "<span class='h4'><b>Amara IntraNet Portal</b></span>", "col": 12}},
    {"id": "aa_spacer_1",    "type": "spacer",  "data": {"col": 12}},
    {"id": "aa_hdr_quick",   "type": "header",
     "data": {"text": "<span class='h4'><b>Quick Access</b></span>", "col": 12}},
    {"id": "aa_card_emp",    "type": "card", "data": {"card_name": "Employees",        "col": 4}},
    {"id": "aa_card_notice", "type": "card", "data": {"card_name": "Office Notices",   "col": 4}},
    {"id": "aa_card_it_tkt", "type": "card", "data": {"card_name": "IT Tickets",       "col": 4}},
    {"id": "aa_spacer_2",    "type": "spacer",  "data": {"col": 12}},
    {"id": "aa_hdr_docs",    "type": "header",
     "data": {"text": "<span class='h4'><b>Documents & Projects</b></span>", "col": 12}},
    {"id": "aa_card_share",  "type": "card", "data": {"card_name": "Shared Documents", "col": 4}},
    {"id": "aa_card_proj",   "type": "card", "data": {"card_name": "Projects",         "col": 4}},
    {"id": "aa_card_assets", "type": "card", "data": {"card_name": "Assets",           "col": 4}},
)

_MAIN_SHORTCUTS = []  # No shortcuts — sidebar is the navigator

_MAIN_LINKS = [
    # Employees card
    {"type": "Card Break",  "label": "Employees",         "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Employee",     "link_to": "Employee",     "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Department",   "link_to": "Department",   "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Designation",  "link_to": "Designation",  "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # Office Notices card
    {"type": "Card Break",  "label": "Office Notices",    "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 1},
    {"type": "Link", "label": "Office Notice", "link_to": "Office Notice", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    # IT Tickets card
    {"type": "Card Break",  "label": "IT Tickets",        "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 1},
    {"type": "Link", "label": "IT Support Ticket", "link_to": "IT Support Ticket", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    # Shared Documents card
    {"type": "Card Break",  "label": "Shared Documents",  "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 1},
    {"type": "Link", "label": "Shared Document", "link_to": "Shared Document", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    # Projects card
    {"type": "Card Break",  "label": "Projects",          "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "Project", "link_to": "Project", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Task",    "link_to": "Task",    "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # Assets card
    {"type": "Card Break",  "label": "Assets",            "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "Asset",          "link_to": "Asset",          "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Asset Movement", "link_to": "Asset Movement", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ── 2. HRMS workspace ───────────────────────────────────────────────────────
_HRMS_CONTENT = _make_content(
    {"id": "hrms_hdr", "type": "header",
     "data": {"text": "<span class='h4'><b>HR Management System</b></span>", "col": 12}},
    {"id": "hrms_sp1", "type": "spacer", "data": {"col": 12}},
    {"id": "hrms_hdr_sc", "type": "header",
     "data": {"text": "<span class='h4'><b>Shortcuts</b></span>", "col": 12}},
    {"id": "hrms_sc_emp",   "type": "shortcut", "data": {"shortcut_name": "Employee",    "col": 4}},
    {"id": "hrms_sc_dept",  "type": "shortcut", "data": {"shortcut_name": "Department",  "col": 4}},
    {"id": "hrms_sc_desig", "type": "shortcut", "data": {"shortcut_name": "Designation", "col": 4}},
    {"id": "hrms_sp2", "type": "spacer", "data": {"col": 12}},
    {"id": "hrms_hdr_rep", "type": "header",
     "data": {"text": "<span class='h4'><b>Masters</b></span>", "col": 12}},
    {"id": "hrms_card_emp",  "type": "card", "data": {"card_name": "HR Employees",     "col": 4}},
    {"id": "hrms_card_dept", "type": "card", "data": {"card_name": "HR Departments",   "col": 4}},
    {"id": "hrms_card_time", "type": "card", "data": {"card_name": "HR Time & Leave",  "col": 4}},
)

_HRMS_SHORTCUTS = [
    {"label": "Employee",    "link_to": "Employee",    "type": "DocType"},
    {"label": "Department",  "link_to": "Department",  "type": "DocType"},
    {"label": "Designation", "link_to": "Designation", "type": "DocType"},
]

_HRMS_LINKS = [
    # HR Employees card
    {"type": "Card Break",  "label": "HR Employees",   "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Employee",      "link_to": "Employee",      "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Employee Group","link_to": "Employee Group","link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Office Notice", "link_to": "Office Notice", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # HR Departments card
    {"type": "Card Break",  "label": "HR Departments", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Department",   "link_to": "Department",   "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Designation",  "link_to": "Designation",  "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Branch",       "link_to": "Branch",       "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # HR Time & Leave card
    {"type": "Card Break",  "label": "HR Time & Leave","hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 1},
    {"type": "Link", "label": "Holiday List",  "link_to": "Holiday List", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ── 3. IT Department workspace ─────────────────────────────────────────────
_IT_CONTENT = _make_content(
    {"id": "it_hdr", "type": "header",
     "data": {"text": "<span class='h4'><b>IT Department</b></span>", "col": 12}},
    {"id": "it_sp1", "type": "spacer", "data": {"col": 12}},
    {"id": "it_hdr_sc", "type": "header",
     "data": {"text": "<span class='h4'><b>Shortcuts</b></span>", "col": 12}},
    {"id": "it_sc_ticket", "type": "shortcut", "data": {"shortcut_name": "IT Support Ticket","col": 4}},
    {"id": "it_sc_asset",  "type": "shortcut", "data": {"shortcut_name": "Asset",            "col": 4}},
    {"id": "it_sc_vendor", "type": "shortcut", "data": {"shortcut_name": "Supplier",         "col": 4}},
    {"id": "it_sp2", "type": "spacer", "data": {"col": 12}},
    {"id": "it_hdr_rep", "type": "header",
     "data": {"text": "<span class='h4'><b>Masters</b></span>", "col": 12}},
    {"id": "it_card_assets",  "type": "card", "data": {"card_name": "IT Assets",    "col": 4}},
    {"id": "it_card_support", "type": "card", "data": {"card_name": "IT Support",   "col": 4}},
    {"id": "it_card_vendors", "type": "card", "data": {"card_name": "IT Vendors",   "col": 4}},
)

_IT_SHORTCUTS = [
    {"label": "IT Support Ticket","link_to": "IT Support Ticket","type": "DocType"},
    {"label": "Asset",            "link_to": "Asset",            "type": "DocType"},
    {"label": "Supplier",         "link_to": "Supplier",         "type": "DocType"},
]

_IT_LINKS = [
    # IT Assets card
    {"type": "Card Break", "label": "IT Assets",  "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Asset",          "link_to": "Asset",          "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Asset Category", "link_to": "Asset Category", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Asset Movement", "link_to": "Asset Movement", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # IT Support card
    {"type": "Card Break", "label": "IT Support", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "IT Support Ticket", "link_to": "IT Support Ticket", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Office Notice",     "link_to": "Office Notice",     "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # IT Vendors card
    {"type": "Card Break", "label": "IT Vendors",  "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "Supplier",          "link_to": "Supplier",          "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Purchase Order",    "link_to": "Purchase Order",    "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ── 4. Document Control workspace ──────────────────────────────────────────
_DOCS_CONTENT = _make_content(
    {"id": "doc_hdr", "type": "header",
     "data": {"text": "<span class='h4'><b>Document Control</b></span>", "col": 12}},
    {"id": "doc_sp1", "type": "spacer", "data": {"col": 12}},
    {"id": "doc_hdr_sc", "type": "header",
     "data": {"text": "<span class='h4'><b>Shortcuts</b></span>", "col": 12}},
    {"id": "doc_sc_shared", "type": "shortcut", "data": {"shortcut_name": "Shared Document", "col": 6}},
    {"id": "doc_sc_notice", "type": "shortcut", "data": {"shortcut_name": "Office Notice",   "col": 6}},
    {"id": "doc_sp2", "type": "spacer", "data": {"col": 12}},
    {"id": "doc_hdr_rep", "type": "header",
     "data": {"text": "<span class='h4'><b>Masters</b></span>", "col": 12}},
    {"id": "doc_card_shared",  "type": "card", "data": {"card_name": "Documents & Notices", "col": 6}},
)

_DOCS_SHORTCUTS = [
    {"label": "Shared Document", "link_to": "Shared Document", "type": "DocType"},
    {"label": "Office Notice",   "link_to": "Office Notice",   "type": "DocType"},
]

_DOCS_LINKS = [
    {"type": "Card Break", "label": "Documents & Notices", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "Shared Document", "link_to": "Shared Document", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Office Notice",   "link_to": "Office Notice",   "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ── 5. Administration workspace ────────────────────────────────────────────
_ADMIN_CONTENT = _make_content(
    {"id": "adm_hdr", "type": "header",
     "data": {"text": "<span class='h4'><b>Administration</b></span>", "col": 12}},
    {"id": "adm_sp1", "type": "spacer", "data": {"col": 12}},
    {"id": "adm_hdr_sc", "type": "header",
     "data": {"text": "<span class='h4'><b>Shortcuts</b></span>", "col": 12}},
    {"id": "adm_sc_user",  "type": "shortcut", "data": {"shortcut_name": "User",       "col": 4}},
    {"id": "adm_sc_role",  "type": "shortcut", "data": {"shortcut_name": "Role",       "col": 4}},
    {"id": "adm_sc_dept",  "type": "shortcut", "data": {"shortcut_name": "Department", "col": 4}},
    {"id": "adm_sp2", "type": "spacer", "data": {"col": 12}},
    {"id": "adm_hdr_rep", "type": "header",
     "data": {"text": "<span class='h4'><b>Masters</b></span>", "col": 12}},
    {"id": "adm_card_users", "type": "card", "data": {"card_name": "System Users",       "col": 4}},
    {"id": "adm_card_roles", "type": "card", "data": {"card_name": "Roles & Permissions","col": 4}},
    {"id": "adm_card_dept",  "type": "card", "data": {"card_name": "Organization",       "col": 4}},
)

_ADMIN_SHORTCUTS = [
    {"label": "User",       "link_to": "User",       "type": "DocType"},
    {"label": "Role",       "link_to": "Role",       "type": "DocType"},
    {"label": "Department", "link_to": "Department", "type": "DocType"},
]

_ADMIN_LINKS = [
    # System Users card
    {"type": "Card Break", "label": "System Users",        "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "User",         "link_to": "User",         "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "User Type",    "link_to": "User Type",    "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Module Profile","link_to": "Module Profile","link_type": "DocType","hidden": 0, "is_query_report": 0, "onboard": 0},
    # Roles & Permissions card
    {"type": "Card Break", "label": "Roles & Permissions", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Role",             "link_to": "Role",             "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Role Profile",     "link_to": "Role Profile",     "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "User Permission",  "link_to": "User Permission",  "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # Organization card
    {"type": "Card Break", "label": "Organization",        "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Department",  "link_to": "Department",  "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Designation", "link_to": "Designation", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Branch",      "link_to": "Branch",      "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ── 6. HSE & Safety workspace ──────────────────────────────────────────────
_HSE_CONTENT = _make_content(
    {"id": "hse_hdr", "type": "header",
     "data": {"text": "<span class='h4'><b>HSE and Safety</b></span>", "col": 12}},
    {"id": "hse_sp1", "type": "spacer", "data": {"col": 12}},
    {"id": "hse_hdr_sc", "type": "header",
     "data": {"text": "<span class='h4'><b>Reports Overview</b></span>", "col": 12}},
    {"id": "hse_card_rep",  "type": "card", "data": {"card_name": "HSE Reports",  "col": 6}},
    {"id": "hse_card_hr",   "type": "card", "data": {"card_name": "HR Records",   "col": 6}},
)

_HSE_SHORTCUTS = []

_HSE_LINKS = [
    # HSE Reports card
    {"type": "Card Break", "label": "HSE Reports",  "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "Employee",      "link_to": "Employee",      "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Office Notice", "link_to": "Office Notice", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    # HR Records card
    {"type": "Card Break", "label": "HR Records",   "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
    {"type": "Link", "label": "Employee",    "link_to": "Employee",    "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Department",  "link_to": "Department",  "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ── 7. Project Tracker workspace ───────────────────────────────────────────
_PROJ_CONTENT = _make_content(
    {"id": "proj_hdr", "type": "header",
     "data": {"text": "<span class='h4'><b>Project Tracker</b></span>", "col": 12}},
    {"id": "proj_sp1", "type": "spacer", "data": {"col": 12}},
    {"id": "proj_hdr_sc", "type": "header",
     "data": {"text": "<span class='h4'><b>Shortcuts</b></span>", "col": 12}},
    {"id": "proj_sc_proj",  "type": "shortcut", "data": {"shortcut_name": "Project",  "col": 6}},
    {"id": "proj_sc_task",  "type": "shortcut", "data": {"shortcut_name": "Task",     "col": 6}},
    {"id": "proj_sp2", "type": "spacer", "data": {"col": 12}},
    {"id": "proj_hdr_rep", "type": "header",
     "data": {"text": "<span class='h4'><b>Masters</b></span>", "col": 12}},
    {"id": "proj_card_proj", "type": "card", "data": {"card_name": "Projects",        "col": 6}},
)

_PROJ_SHORTCUTS = [
    {"label": "Project", "link_to": "Project", "type": "DocType"},
    {"label": "Task",    "link_to": "Task",    "type": "DocType"},
]

_PROJ_LINKS = [
    {"type": "Card Break", "label": "Projects", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
    {"type": "Link", "label": "Project",   "link_to": "Project",   "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 1},
    {"type": "Link", "label": "Task",      "link_to": "Task",      "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
    {"type": "Link", "label": "Timesheet", "link_to": "Timesheet", "link_type": "DocType", "hidden": 0, "is_query_report": 0, "onboard": 0},
]

# ---------------------------------------------------------------------------
# Master workspace registry
# ---------------------------------------------------------------------------

WORKSPACES = [
    # ── Child workspaces FIRST (so main hub can link to them) ──────────────
    # NOTE: Workspace autoname = "field:label", so `name` == `label` in DB.
    {
        "label":       "HRMS",
        "title":       "HRMS",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "Amara IntraNet",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 1.0,
        "content":     _HRMS_CONTENT,
        "shortcuts":   _HRMS_SHORTCUTS,
        "links":       _HRMS_LINKS,
    },
    {
        "label":       "IT Department",
        "title":       "IT Department",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "Amara IntraNet",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 2.0,
        "content":     _IT_CONTENT,
        "shortcuts":   _IT_SHORTCUTS,
        "links":       _IT_LINKS,
    },
    {
        "label":       "Document Control",
        "title":       "Document Control",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "Amara IntraNet",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 3.0,
        "content":     _DOCS_CONTENT,
        "shortcuts":   _DOCS_SHORTCUTS,
        "links":       _DOCS_LINKS,
    },
    {
        "label":       "Administration",
        "title":       "Administration",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "Amara IntraNet",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 4.0,
        "content":     _ADMIN_CONTENT,
        "shortcuts":   _ADMIN_SHORTCUTS,
        "links":       _ADMIN_LINKS,
    },
    {
        "label":       "HSE & Safety",
        "title":       "HSE & Safety",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "Amara IntraNet",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 5.0,
        "content":     _HSE_CONTENT,
        "shortcuts":   _HSE_SHORTCUTS,
        "links":       _HSE_LINKS,
    },
    {
        "label":       "Project Tracker",
        "title":       "Project Tracker",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "Amara IntraNet",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 6.0,
        "content":     _PROJ_CONTENT,
        "shortcuts":   _PROJ_SHORTCUTS,
        "links":       _PROJ_LINKS,
    },
    # ── Main landing hub LAST (after all child workspaces exist) ───────────
    {
        "label":       "Amara IntraNet",
        "title":       "Amara IntraNet",
        "icon":        "",
        "module":      "AL AMARA",
        "parent_page": "",
        "public":      1,
        "is_hidden":   0,
        "sequence_id": 0.5,
        "content":     _MAIN_CONTENT,
        "shortcuts":   _MAIN_SHORTCUTS,
        "links":       _MAIN_LINKS,
    },
]

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def after_migrate():
    """Called by after_install and after_migrate hooks."""
    apply_patches()  # Apply patches to handle junk DocType references
    _create_or_update_workspaces()
    _setup_custom_permissions()
    _setup_module_profile()
    _assign_module_profile_to_system_admins()
    frappe.clear_cache()


# ---------------------------------------------------------------------------
# Workspace helpers
# ---------------------------------------------------------------------------

def _create_or_update_workspaces():
    # Delete legacy workspace created by old setup.py
    for legacy in ("AL AMARA",):
        if frappe.db.exists("Workspace", legacy):
            frappe.delete_doc("Workspace", legacy, ignore_permissions=True, force=True)

    for ws in WORKSPACES:
        _upsert_workspace(ws)
    frappe.db.commit()


def _upsert_workspace(ws_def):
    # Since Workspace autoname = "field:label", name == label in DB.
    label = ws_def["label"]

    if frappe.db.exists("Workspace", label):
        doc = frappe.get_doc("Workspace", label)
    else:
        doc = frappe.new_doc("Workspace")

    # Core scalar fields
    doc.label       = label
    doc.title       = ws_def.get("title", label)
    doc.icon        = ws_def.get("icon", "")
    doc.module      = ws_def.get("module", "AL AMARA")
    doc.parent_page = ws_def.get("parent_page", "")
    doc.public      = ws_def.get("public", 1)
    doc.is_hidden   = ws_def.get("is_hidden", 0)
    doc.sequence_id = ws_def.get("sequence_id", 1.0)
    doc.content     = ws_def.get("content", "[]")

    # Rebuild shortcuts child table
    doc.set("shortcuts", [])
    for sc in ws_def.get("shortcuts", []):
        doc.append("shortcuts", sc)

    # Rebuild links child table
    doc.set("links", [])
    for lk in ws_def.get("links", []):
        row = {
            "type":            lk.get("type", "Link"),
            "label":           lk.get("label", ""),
            "link_to":         lk.get("link_to", ""),
            "link_type":       lk.get("link_type", "DocType"),
            "is_query_report": lk.get("is_query_report", 0),
            "hidden":          lk.get("hidden", 0),
            "onboard":         lk.get("onboard", 0),
            "dependencies":    lk.get("dependencies", ""),
            "link_count":      lk.get("link_count", 0),
        }
        doc.append("links", row)

    doc.flags.ignore_links = True
    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Permission helpers
# ---------------------------------------------------------------------------

def _setup_custom_permissions():
    for perm in CUSTOM_PERMISSIONS:
        exists = frappe.db.exists("Custom DocPerm", {"parent": perm["parent"], "role": perm["role"]})
        if not exists:
            doc = frappe.new_doc("Custom DocPerm")
            doc.update(perm)
            doc.insert(ignore_permissions=True)
    frappe.db.commit()


def _setup_module_profile():
    profile_name = "System Admin Modules"
    if frappe.db.exists("Module Profile", profile_name):
        doc = frappe.get_doc("Module Profile", profile_name)
        existing = {bm.module for bm in doc.block_modules}
        changed = False
        for module in OUT_OF_SCOPE_MODULES:
            if module not in existing and frappe.db.exists("Module Def", module):
                doc.append("block_modules", {"module": module})
                changed = True
        if changed:
            doc.save(ignore_permissions=True)
    else:
        doc = frappe.new_doc("Module Profile")
        doc.module_profile_name = profile_name
        for module in OUT_OF_SCOPE_MODULES:
            if frappe.db.exists("Module Def", module):
                doc.append("block_modules", {"module": module})
        doc.insert(ignore_permissions=True)
    frappe.db.commit()


def _assign_module_profile_to_system_admins():
    system_admins = frappe.get_all(
        "Has Role",
        filters={"role": "System Admin", "parenttype": "User"},
        fields=["parent"],
    )
    for row in system_admins:
        user = row.parent
        if user in ("Administrator", "Guest"):
            continue
        current = frappe.db.get_value("User", user, "module_profile")
        if current != "System Admin Modules":
            frappe.db.set_value("User", user, "module_profile", "System Admin Modules", update_modified=False)
    frappe.db.commit()
