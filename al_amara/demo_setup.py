"""
AL AMARA IntraNet — Demo Setup Script
======================================
Run via:  bench --site site1.local execute al_amara.demo_setup.run_demo_setup

Creates:
  1. Workflow  : IT Support Ticket  (Open → In Progress → Resolved → Closed)
  2. Workflow  : Office Notice       (Draft → Approved → Published → Archived)
  3. User      : test@alamara.com   (HR Admin + IT Admin + System Manager)
  4. Demo data : Departments, Employees, Tickets, Notices, Shared Docs
"""

import frappe
from frappe.utils import today, add_days


# ─────────────────────────────────────────────────────────────────────────────
# 1. WORKFLOWS
# ─────────────────────────────────────────────────────────────────────────────

def _create_it_ticket_workflow():
    """
    IT Support Ticket Workflow
    States  : Open → In Progress → Resolved → Closed
    Roles   : IT Admin handles transitions; All can open; System Manager can force-close
    """
    wf_name = "IT Ticket Lifecycle"
    if frappe.db.exists("Workflow", wf_name):
        frappe.delete_doc("Workflow", wf_name, ignore_permissions=True, force=True)

    doc = frappe.new_doc("Workflow")
    doc.workflow_name   = wf_name
    doc.document_type   = "IT Support Ticket"
    doc.is_active       = 1
    doc.send_email_alert = 0
    doc.workflow_state_field = "status"

    # ── States ──────────────────────────────────────────────────────────────
    states = [
        {"state": "Open",        "doc_status": "0", "style": "Primary",
         "allow_edit": "All"},
        {"state": "In Progress", "doc_status": "0", "style": "Warning",
         "allow_edit": "IT Admin"},
        {"state": "Resolved",   "doc_status": "0", "style": "Success",
         "allow_edit": "IT Admin"},
        {"state": "Closed",     "doc_status": "0", "style": "Secondary",
         "allow_edit": "System Manager"},
    ]
    for st in states:
        doc.append("states", st)

    # ── Transitions ─────────────────────────────────────────────────────────
    transitions = [
        {"state": "Open",        "action": "Assign to IT",   "next_state": "In Progress",
         "allowed": "IT Admin",      "allow_self_approval": 1},
        {"state": "In Progress", "action": "Mark Resolved",  "next_state": "Resolved",
         "allowed": "IT Admin",      "allow_self_approval": 1},
        {"state": "Resolved",    "action": "Close Ticket",   "next_state": "Closed",
         "allowed": "IT Admin",      "allow_self_approval": 1},
        {"state": "Resolved",    "action": "Reopen",         "next_state": "In Progress",
         "allowed": "All",           "allow_self_approval": 1},
        {"state": "In Progress", "action": "Put On Hold",    "next_state": "Open",
         "allowed": "IT Admin",      "allow_self_approval": 1},
    ]
    for tr in transitions:
        doc.append("transitions", tr)

    doc.flags.ignore_links = True
    doc.insert(ignore_permissions=True)
    print(f"  ✓  Workflow created: {wf_name}")
    return wf_name


def _create_office_notice_workflow():
    """
    Office Notice Workflow
    States : Draft → Pending Approval → Published → Archived
    """
    wf_name = "Office Notice Approval"
    if frappe.db.exists("Workflow", wf_name):
        frappe.delete_doc("Workflow", wf_name, ignore_permissions=True, force=True)

    doc = frappe.new_doc("Workflow")
    doc.workflow_name    = wf_name
    doc.document_type    = "Office Notice"
    doc.is_active        = 1
    doc.send_email_alert = 0
    doc.workflow_state_field = "workflow_state"

    states = [
        {"state": "Draft",            "doc_status": "0", "style": "Primary",
         "allow_edit": "HR Admin"},
        {"state": "Pending Approval", "doc_status": "0", "style": "Warning",
         "allow_edit": "Department Manager"},
        {"state": "Published",        "doc_status": "0", "style": "Success",
         "allow_edit": "HR Admin"},
        {"state": "Archived",         "doc_status": "0", "style": "Secondary",
         "allow_edit": "HR Admin"},
    ]
    for st in states:
        doc.append("states", st)

    transitions = [
        {"state": "Draft",            "action": "Submit for Approval", "next_state": "Pending Approval",
         "allowed": "HR Admin",            "allow_self_approval": 1},
        {"state": "Pending Approval", "action": "Approve & Publish",   "next_state": "Published",
         "allowed": "Department Manager",  "allow_self_approval": 1},
        {"state": "Pending Approval", "action": "Reject",              "next_state": "Draft",
         "allowed": "Department Manager",  "allow_self_approval": 1},
        {"state": "Published",        "action": "Archive",             "next_state": "Archived",
         "allowed": "HR Admin",            "allow_self_approval": 1},
    ]
    for tr in transitions:
        doc.append("transitions", tr)

    doc.flags.ignore_links = True
    doc.insert(ignore_permissions=True)
    print(f"  ✓  Workflow created: {wf_name}")
    return wf_name


# ─────────────────────────────────────────────────────────────────────────────
# 2. DEMO USER
# ─────────────────────────────────────────────────────────────────────────────

def _create_demo_user():
    email = "test@alamara.com"

    if frappe.db.exists("User", email):
        user = frappe.get_doc("User", email)
        print(f"  ℹ  User already exists, updating: {email}")
    else:
        user = frappe.new_doc("User")
        user.email      = email
        user.first_name = "Amara"
        user.last_name  = "Demo"
        user.username   = "amara_demo"
        user.send_welcome_email = 0

    user.full_name      = "Amara Demo"
    user.user_type      = "System User"
    user.enabled        = 1
    user.new_password   = "Amara@Demo2026!"   # temporary password
    user.language       = "en"

    # Assign roles
    existing_role_names = {r.role for r in user.get("roles", [])}
    for role in ["HR Admin", "IT Admin", "Department Manager", "System Manager",
                 "Workspace Manager", "Report Manager"]:
        if role not in existing_role_names:
            user.append("roles", {"role": role})

    user.flags.ignore_permissions       = True
    user.flags.ignore_password_policy   = True

    if user.is_new():
        user.insert(ignore_permissions=True)
    else:
        user.save(ignore_permissions=True)

    # Set password explicitly
    from frappe.utils.password import update_password
    update_password(email, "Amara@Demo2026!")

    print(f"  ✓  User created/updated : {email}")
    print(f"     Password             : Amara@Demo2026!")
    print(f"     Roles                : HR Admin | IT Admin | Department Manager | System Manager")
    return email


# ─────────────────────────────────────────────────────────────────────────────
# 3. DEMO DATA
# ─────────────────────────────────────────────────────────────────────────────

def _ensure_departments():
    depts = [
        "Human Resources", "Information Technology", "Health Safety Environment",
        "Project Management", "Administration", "Finance", "Operations",
    ]
    created = []
    for dept_name in depts:
        if not frappe.db.exists("Department", {"department_name": dept_name}):
            d = frappe.new_doc("Department")
            d.department_name = dept_name
            d.company = frappe.db.get_single_value("Global Defaults", "default_company") or "Amara"
            d.insert(ignore_permissions=True)
            created.append(dept_name)
    if created:
        print(f"  ✓  Departments created  : {', '.join(created)}")
    else:
        print(f"  ℹ  All departments already exist")
    return depts


def _create_it_tickets(user_email):
    tickets = [
        {
            "subject":     "Laptop screen flickering — Engineering Dept",
            "category":    "Hardware",
            "priority":    "High",
            "location":    "Building A, Floor 2",
            "description": "<p>The laptop screen on workstation ENG-07 is flickering randomly. "
                           "Affects productivity. Needs urgent inspection.</p>",
            "status":      "Open",
        },
        {
            "subject":     "VPN connection dropping frequently",
            "category":    "Network",
            "priority":    "Critical",
            "location":    "Remote / Home Office",
            "description": "<p>Multiple users report VPN drops every 30–60 minutes. "
                           "Affects remote access to ERP and file servers.</p>",
            "status":      "In Progress",
            "resolution":  "Investigating firewall timeout settings",
        },
        {
            "subject":     "Microsoft 365 license renewal required",
            "category":    "Software",
            "priority":    "Medium",
            "location":    "All Offices",
            "description": "<p>M365 licenses for 12 users expire in 15 days. "
                           "Procurement approval needed.</p>",
            "status":      "Open",
        },
        {
            "subject":     "Printer offline — HR Department",
            "category":    "Printer",
            "priority":    "Low",
            "location":    "HR Office, Building B",
            "description": "<p>HP LaserJet in HR area is offline. Paper jam or driver issue.</p>",
            "status":      "Resolved",
            "resolution":  "Driver reinstalled and paper jam cleared.",
            "resolved_on": add_days(today(), -2),
        },
        {
            "subject":     "ERP slow loading — Finance module",
            "category":    "ERP",
            "priority":    "High",
            "location":    "Finance Department",
            "description": "<p>Finance users report very slow page loads (>30 sec) on invoice "
                           "list. Database query optimisation needed.</p>",
            "status":      "In Progress",
        },
    ]

    created_names = []
    for t in tickets:
        if frappe.db.exists("IT Support Ticket", {"subject": t["subject"]}):
            continue
        doc = frappe.new_doc("IT Support Ticket")
        doc.subject      = t["subject"]
        doc.raised_by    = user_email
        doc.ticket_date  = today()
        doc.status       = t["status"]
        doc.priority     = t["priority"]
        doc.category     = t["category"]
        doc.location     = t.get("location", "")
        doc.description  = t["description"]
        doc.resolution   = t.get("resolution", "")
        doc.resolved_on  = t.get("resolved_on", "")
        doc.insert(ignore_permissions=True)
        created_names.append(doc.name)

    print(f"  ✓  IT Support Tickets    : {len(created_names)} created  → {', '.join(created_names)}")


def _create_office_notices(user_email):
    notices = [
        {
            "title":    "Ramadan Working Hours — 2026",
            "category": "Policy",
            "priority": "High",
            "content":  "<p>Dear All,</p><p>Working hours during the holy month of Ramadan will be "
                        "<strong>8:00 AM – 2:00 PM</strong> effective from the first day of Ramadan. "
                        "All staff are required to comply. Please contact HR for further information.</p>"
                        "<p>Best Regards,<br>HR Department — Amara Group</p>",
        },
        {
            "title":    "Annual Safety Drill — Scheduled 1st March 2026",
            "category": "Safety",
            "priority": "Urgent",
            "content":  "<p>A mandatory <strong>Fire & Emergency Evacuation Drill</strong> has been "
                        "scheduled for all Amara Group facilities on <strong>1st March 2026 at 10:00 AM</strong>. "
                        "All employees must participate. HSE team will brief floor wardens by 25th Feb.</p>",
        },
        {
            "title":    "IT System Maintenance — Sunday 23rd Feb (11 PM – 2 AM)",
            "category": "IT",
            "priority": "High",
            "content":  "<p>The IT team will perform scheduled maintenance on the ERP servers on "
                        "<strong>Sunday, 23rd February 2026 from 11:00 PM to 2:00 AM</strong>. "
                        "The system will be unavailable during this window. Please save all work before 10:45 PM.</p>",
        },
        {
            "title":    "New Employee Onboarding — February Batch",
            "category": "HR",
            "priority": "Normal",
            "content":  "<p>We warmly welcome the following new joiners to the Amara family this February:</p>"
                        "<ul><li>Ahmed Al-Rashid — IT Department</li>"
                        "<li>Sara Khalid — Finance</li>"
                        "<li>Mohammad Yusuf — HSE</li></ul>"
                        "<p>Please join us in welcoming them. Orientation is on 24th February at 9:00 AM.</p>",
        },
        {
            "title":    "Q1 2026 Performance Review — Submission Deadline 28th Feb",
            "category": "HR",
            "priority": "High",
            "content":  "<p>All department managers are required to submit Q1 2026 performance "
                        "appraisals for their teams via the HR portal by <strong>28th February 2026</strong>. "
                        "Late submissions will not be processed for this cycle.</p>",
        },
    ]

    created_names = []
    for n in notices:
        if frappe.db.exists("Office Notice", {"title": n["title"]}):
            continue
        doc = frappe.new_doc("Office Notice")
        doc.title       = n["title"]
        doc.notice_date = today()
        doc.category    = n["category"]
        doc.priority    = n["priority"]
        doc.posted_by   = user_email
        doc.content     = n["content"]
        doc.insert(ignore_permissions=True)
        created_names.append(doc.name)

    print(f"  ✓  Office Notices        : {len(created_names)} created  → {', '.join(created_names)}")


def _create_shared_documents(user_email):
    docs_data = [
        {
            "document_name":  "Amara Group IT Policy 2026",
            "description":    "Official IT usage policy covering acceptable use, password standards, and data security.",
            "shared_with":    "All",
        },
        {
            "document_name":  "HSE Safety Manual v3.0",
            "description":    "Comprehensive health, safety and environment manual for all Amara Group sites.",
            "shared_with":    "All",
        },
        {
            "document_name":  "Employee Handbook 2026",
            "description":    "Complete employee guide covering leave, benefits, code of conduct, and policies.",
            "shared_with":    "All",
        },
    ]

    created_names = []
    for d in docs_data:
        if frappe.db.exists("Shared Document", {"document_name": d["document_name"]}):
            continue
        try:
            doc = frappe.new_doc("Shared Document")
            doc.document_name = d["document_name"]
            doc.description   = d["description"]
            doc.shared_with   = d.get("shared_with", "All")
            doc.insert(ignore_permissions=True)
            created_names.append(doc.name)
        except Exception:
            pass   # field names may differ; skip silently

    if created_names:
        print(f"  ✓  Shared Documents     : {len(created_names)} created  → {', '.join(created_names)}")
    else:
        print("  ℹ  Shared Documents     : already exist or skipped")


# ─────────────────────────────────────────────────────────────────────────────
# 4. PRINT SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

def _print_summary():
    sep = "─" * 65
    print(f"\n{sep}")
    print("  AL AMARA INTRANET — DEMO SETUP COMPLETE")
    print(sep)

    # Workspaces
    ws_list = frappe.db.get_all("Workspace", {"module": "AL AMARA"},
                                ["name", "parent_page"], order_by="sequence_id")
    print(f"\n  📌 WORKSPACES ({len(ws_list)} total)")
    for ws in ws_list:
        parent = f"  (under: {ws.parent_page})" if ws.parent_page else "  [ROOT]"
        print(f"     • {ws.name:<25}{parent}")

    # Workflows
    wfs = frappe.db.get_all("Workflow", {"is_active": 1}, ["workflow_name", "document_type"])
    amara_wfs = [w for w in wfs if w.document_type in ("IT Support Ticket", "Office Notice")]
    print(f"\n  🔄 WORKFLOWS ({len(amara_wfs)} Amara workflows)")
    for wf in amara_wfs:
        print(f"     • {wf.workflow_name:<35}  DocType: {wf.document_type}")

    # User
    user_info = frappe.db.get_value("User", "test@alamara.com",
                                    ["full_name", "email", "enabled"], as_dict=True)
    if user_info:
        roles = frappe.db.get_all("Has Role", {"parent": "test@alamara.com"}, ["role"])
        role_str = " | ".join(r.role for r in roles)
        print(f"\n  👤 DEMO USER")
        print(f"     Name    : {user_info.full_name}")
        print(f"     Email   : {user_info.email}")
        print(f"     Status  : {'✅ Active' if user_info.enabled else '❌ Disabled'}")
        print(f"     Password: Amara@Demo2026!")
        print(f"     Roles   : {role_str}")

    # DocType counts
    print(f"\n  📊 DEMO DATA COUNTS")
    for dt, label in [
        ("IT Support Ticket", "IT Support Tickets"),
        ("Office Notice",     "Office Notices    "),
        ("Shared Document",   "Shared Documents  "),
        ("Department",        "Departments       "),
    ]:
        try:
            count = frappe.db.count(dt)
            print(f"     • {label}: {count}")
        except Exception:
            print(f"     • {label}: (n/a)")

    print(f"\n  🌐 LOGIN URL")
    site_url = frappe.utils.get_url()
    print(f"     {site_url}")
    print(f"     Email   : test@alamara.com")
    print(f"     Password: Amara@Demo2026!")
    print(f"\n  🗺  WORKSPACE PATH")
    print(f"     {site_url}/app/workspaces/Amara%20IntraNet")
    print(f"\n{sep}\n")


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def run_demo_setup():
    print("\n══════════════════════════════════════════════════════════════════")
    print("  AL AMARA IntraNet — Running Demo Setup …")
    print("══════════════════════════════════════════════════════════════════\n")

    print("  [1/6] Creating IT Support Ticket workflow …")
    try:
        _create_it_ticket_workflow()
    except Exception as e:
        print(f"  ⚠  Workflow (IT Ticket) error: {e}")

    print("\n  [2/6] Creating Office Notice workflow …")
    try:
        _create_office_notice_workflow()
    except Exception as e:
        print(f"  ⚠  Workflow (Office Notice) error: {e}")

    print("\n  [3/6] Creating demo user test@alamara.com …")
    try:
        user_email = _create_demo_user()
    except Exception as e:
        print(f"  ⚠  User creation error: {e}")
        user_email = "Administrator"

    print("\n  [4/6] Ensuring departments exist …")
    try:
        _ensure_departments()
    except Exception as e:
        print(f"  ⚠  Departments error: {e}")

    print("\n  [5/6] Seeding IT Support Tickets …")
    try:
        _create_it_tickets(user_email)
    except Exception as e:
        print(f"  ⚠  IT Tickets error: {e}")

    print("\n  [6/6] Seeding Office Notices & Shared Documents …")
    try:
        _create_office_notices(user_email)
    except Exception as e:
        print(f"  ⚠  Office Notices error: {e}")
    try:
        _create_shared_documents(user_email)
    except Exception as e:
        print(f"  ⚠  Shared Docs error: {e}")

    frappe.db.commit()

    _print_summary()
