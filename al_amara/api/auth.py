import frappe


@frappe.whitelist()
def get_user_info():
    """
    Returns current user's roles, full name, and basic profile info.
    Called by the Vue auth store on app init.
    """
    user = frappe.session.user
    roles = frappe.get_roles(user)
    full_name = frappe.db.get_value("User", user, "full_name") or user

    # Determine permission flags based on roles
    is_admin = "Administrator" in roles or "System Admin" in roles
    is_hr = "HR Admin" in roles
    is_it = "IT Admin" in roles
    is_dept_mgr = "Department Manager" in roles

    return {
        "user": user,
        "full_name": full_name,
        "roles": roles,
        "is_admin": is_admin,
        "is_hr": is_hr,
        "is_it": is_it,
        "is_dept_mgr": is_dept_mgr,
    }
