app_name = "al_amara"
app_title = "AL AMARA"
app_publisher = "ABHAY"
app_description = "ENTERPRISE"
app_email = "abhaysajeev32@gmail.com"
app_license = "mit"

# Vue SPA catch-all — serves intranet.html for all /intranet/* routes
website_route_rules = [
	{"from_route": "/intranet/<path:path>", "to_route": "intranet"},
]

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "al_amara",
# 		"logo": "/assets/al_amara/logo.png",
# 		"title": "AL AMARA",
# 		"route": "/al_amara",
# 		"has_permission": "al_amara.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/al_amara/css/al_amara_theme.css"
app_include_js = "/assets/al_amara/js/al_amara.js"

# include js, css files in header of web template
web_include_css = "/assets/al_amara/css/al_amara_theme.css"
# web_include_js = "/assets/al_amara/js/al_amara.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "al_amara/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "al_amara/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "al_amara.utils.jinja_methods",
# 	"filters": "al_amara.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "al_amara.install.before_install"
after_install = "al_amara.setup.after_migrate"
after_migrate = "al_amara.setup.after_migrate"

# Fixtures
# --------
fixtures = [
    {"dt": "Role", "filters": [["name", "in", ["Department Manager", "HR Admin", "IT Admin", "System Admin"]]]},
    {"dt": "Role Profile", "filters": [["name", "in", ["Employee Profile", "Department Manager Profile", "HR Admin Profile", "IT Admin Profile", "System Admin Profile"]]]},
    # Module Profile removed from fixtures — managed by setup.py to avoid DocumentLockedError during migrate
]

# Uninstallation
# ------------

# before_uninstall = "al_amara.uninstall.before_uninstall"
# after_uninstall = "al_amara.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "al_amara.utils.before_app_install"
# after_app_install = "al_amara.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "al_amara.utils.before_app_uninstall"
# after_app_uninstall = "al_amara.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "al_amara.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"Shared Document": "al_amara.employee_management.doctype.shared_document.shared_document.get_permission_query_conditions",
}
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
	"Asset": "al_amara.al_amara.overrides.asset.Asset"
}

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"al_amara.tasks.all"
# 	],
# 	"daily": [
# 		"al_amara.tasks.daily"
# 	],
# 	"hourly": [
# 		"al_amara.tasks.hourly"
# 	],
# 	"weekly": [
# 		"al_amara.tasks.weekly"
# 	],
# 	"monthly": [
# 		"al_amara.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "al_amara.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "al_amara.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "al_amara.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
before_request = ["al_amara.patches.apply_patches"]
# after_request = ["al_amara.utils.after_request"]

# Job Events
# ----------
# before_job = ["al_amara.utils.before_job"]
# after_job = ["al_amara.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"al_amara.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

