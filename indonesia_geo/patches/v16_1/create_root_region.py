import frappe


def execute():
    if not frappe.db.exists("Administrative Region", "ID"):
        frappe.get_doc({
            "doctype": "Administrative Region",
            "region_code": "ID",
            "region_name": "Indonesia",
            "level_type": "Country",
            "hierarchy_level": 1,
            "parent_administrative_region": None,
            "effective_date": "1945-08-17",
            "is_active": 1,
            "latitude": -0.7893,
            "longitude": 113.9213,
        }).insert(ignore_permissions=True)
        frappe.db.commit()