import frappe
from frappe.utils.nestedset import rebuild_tree

def execute():    
    print("Deleting Region Code Mapping...")
    frappe.db.sql("DELETE FROM `tabRegion Code Mapping`")

    print("Deleting Administrative Region...")
    frappe.db.sql("DELETE FROM `tabAdministrative Region`")

    print("Deleting Administrative Data Source...")
    frappe.db.sql("DELETE FROM `tabAdministrative Data Source`")

    print("Deleting indonesia_geo patch logs...")
    frappe.db.sql("""
        DELETE FROM `tabPatch Log`
        WHERE patch LIKE 'indonesia_geo.%'
    """)

    frappe.db.commit()

    print("Administrative reset completed.")