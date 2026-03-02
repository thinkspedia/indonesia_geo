# Copyright (c) 2026, Thinkspedia and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class IndonesiaGeoImport(Document):
	
	def start_import(self):

		self.status = "Queued"
		self.progress = 0
		self.save(ignore_permissions=True)

		frappe.enqueue(
			"indonesia_geo.scripts.import_engine.import_reference_large",
			filename="nk_desa_kelurahan.csv",
			queue="long",
			timeout=7200,
			job_name=f"Geo Import {self.name}",
			kwargs={"import_docname": self.name}
		)
