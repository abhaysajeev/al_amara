import frappe
import os


def get_context(context):
    """
    Serve the Vue SPA for authenticated users.
    Reads the Vite-built index.html and injects it into the page.
    """
    # Must be logged in
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/intranet/dashboard"
        raise frappe.Redirect

    context.no_cache = 1

    # Read the Vite-built index.html and inject into page
    built_index = os.path.join(
        frappe.get_app_path("al_amara"),
        "public", "frontend", "index.html"
    )
    if os.path.exists(built_index):
        with open(built_index) as f:
            context.vite_html = f.read()
    else:
        context.vite_html = (
            "<div style='padding:2rem;text-align:center;color:#c92a2a;font-family:Inter,sans-serif'>"
            "<h2>Frontend not built</h2>"
            "<p>Run: <code>cd apps/al_amara/frontend && npm install && npm run build</code></p>"
            "</div>"
        )
