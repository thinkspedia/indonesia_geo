import frappe


def execute():
    if not frappe.db.exists("Administrative Region", "Indonesia"):
        doc = frappe.get_doc({
            "doctype": "Administrative Region",
            "region_name": "Indonesia",
            "level_type": "Country",
            "is_active": 1,
            "effective_date": "1945-08-17",
            "is_group": 1
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()