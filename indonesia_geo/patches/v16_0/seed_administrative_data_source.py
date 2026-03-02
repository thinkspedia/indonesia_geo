import frappe


def execute():

    if not frappe.db.exists(
        "Administrative Data Source",
        "Kemendagri Reference Dataset"
    ):

        doc = frappe.get_doc({
            "doctype": "Administrative Data Source",
            "source_name": "Kemendagri Reference Dataset",
            "description": "Kemendagri administrative reference dataset",
            "institution": "Kementerian Dalam Negeri",
            "source_type": "Government Dataset",
            "publication_date": "2024-01-01",
            "verification_status": "Verified",
            "is_active": 1
        })

        doc.insert(ignore_permissions=True)
        frappe.db.commit()