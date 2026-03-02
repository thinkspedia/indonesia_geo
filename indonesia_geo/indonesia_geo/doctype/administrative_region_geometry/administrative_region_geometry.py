# Copyright (c) 2026, Thinkspedia and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class AdministrativeRegionGeometry(Document):

	def validate(self):

		if self.is_active:

			frappe.db.sql("""
				UPDATE `tabAdministrative Region Geometry`
				SET is_active = 0,
					effective_to = %s
				WHERE administrative_region = %s
				AND name != %s
			""", (
				self.effective_from,
				self.administrative_region,
				self.name
			))