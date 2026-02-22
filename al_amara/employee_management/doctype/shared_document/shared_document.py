# Copyright (c) 2026, ABHAY and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today


class SharedDocument(Document):
	def before_save(self):
		if not self.uploaded_by:
			self.uploaded_by = frappe.session.user
		if not self.upload_date:
			self.upload_date = today()


def get_permission_query_conditions(user=None):
	"""Filter Shared Documents based on scope.

	- Company Wide: visible to everyone
	- Department: visible only to employees in that department
	"""
	if not user:
		user = frappe.session.user

	if "Administrator" in frappe.get_roles(user):
		return ""

	if "HR Admin" in frappe.get_roles(user):
		return ""

	# Get the employee's department
	department = frappe.db.get_value("Employee", {"user_id": user}, "department")

	if department:
		return """(
			`tabShared Document`.scope = 'Company Wide'
			OR (`tabShared Document`.scope = 'Department'
				AND `tabShared Document`.department = {dept})
		)""".format(dept=frappe.db.escape(department))
	else:
		# No employee record or no department — only show Company Wide
		return "`tabShared Document`.scope = 'Company Wide'"
