import frappe
from frappe.utils import now_datetime, add_days


def _safe_count(doctype, filters=None):
    """Count records, returning 0 if the DocType doesn't exist."""
    try:
        return frappe.db.count(doctype, filters=filters or {})
    except Exception:
        return 0


@frappe.whitelist()
def get_dashboard_data():
    """
    Returns role-filtered summary metrics for the Vue dashboard.
    Single endpoint — the frontend reads what it needs.
    """
    user = frappe.session.user
    roles = frappe.get_roles(user)
    is_admin = "Administrator" in roles or "System Admin" in roles
    is_it = "IT Admin" in roles
    is_hr = "HR Admin" in roles

    data = {}

    # ── Employee metrics ──────────────────────────────────────────────────
    data["employees"] = {
        "total": _safe_count("Employee"),
        "active": _safe_count("Employee", {"status": "Active"}),
    }

    data["departments"] = {
        "total": _safe_count("Department"),
    }

    data["designations"] = {
        "total": _safe_count("Designation"),
    }

    # ── IT Support Ticket metrics ─────────────────────────────────────────
    ticket_filters = {}
    if not (is_admin or is_it):
        ticket_filters["raised_by"] = user

    data["tickets"] = {
        "open": _safe_count("IT Support Ticket", {**ticket_filters, "status": "Open"}),
        "in_progress": _safe_count("IT Support Ticket", {**ticket_filters, "status": "In Progress"}),
        "resolved": _safe_count("IT Support Ticket", {**ticket_filters, "status": "Resolved"}),
        "closed": _safe_count("IT Support Ticket", {**ticket_filters, "status": "Closed"}),
        "total": _safe_count("IT Support Ticket", ticket_filters),
    }

    # ── Asset metrics ─────────────────────────────────────────────────────
    data["assets"] = {
        "total": _safe_count("Asset"),
    }

    # ── Office Notice metrics ─────────────────────────────────────────────
    data["notices"] = {
        "total": _safe_count("Office Notice"),
        "active": _safe_count("Office Notice", {"status": "Active"}),
    }

    # ── Shared Documents ──────────────────────────────────────────────────
    data["documents"] = {
        "total": _safe_count("Shared Document"),
    }

    # ── Ticket breakdown for charts ───────────────────────────────────────
    try:
        data["ticket_by_status"] = frappe.get_all(
            "IT Support Ticket",
            filters=ticket_filters,
            fields=["status", "count(name) as count"],
            group_by="status",
            order_by="count desc",
        )
    except Exception:
        data["ticket_by_status"] = []

    # ── Employee by department for charts ─────────────────────────────────
    try:
        data["emp_by_department"] = frappe.get_all(
            "Employee",
            fields=["department", "count(name) as count"],
            group_by="department",
            order_by="count desc",
            limit_page_length=10,
        )
    except Exception:
        data["emp_by_department"] = []

    # ── Recent activity (last 7 days) ─────────────────────────────────────
    try:
        seven_days_ago = add_days(now_datetime(), -7)
        data["recent_tickets"] = frappe.get_all(
            "IT Support Ticket",
            filters={**ticket_filters, "creation": [">=", seven_days_ago]},
            fields=["name", "subject", "status", "creation", "raised_by"],
            order_by="creation desc",
            limit_page_length=5,
        )
    except Exception:
        data["recent_tickets"] = []

    return data
