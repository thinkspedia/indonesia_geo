import frappe


def get_region_by_kemendagri_code(code):

    result = frappe.db.sql("""
        SELECT parent
        FROM `tabRegion Code Mapping`
        WHERE code_type = 'Kemendagri Code'
        AND code_value = %s
        LIMIT 1
    """, (code,), as_dict=True)

    if result:
        return frappe.get_doc("Administrative Region", result[0]["parent"])

    return None


def get_parent_code_from_kemendagri(code):

    length = len(code)

    if length == 2:
        return None  # Province level

    if length == 4:
        return code[:2]  # Regency → Province

    if length == 6:
        return code[:4]  # District → Regency

    if length == 10:
        return code[:6]  # Village → District

    return None


def get_region_name_by_kemendagri_code(code):

    result = frappe.db.sql("""
        SELECT parent
        FROM `tabRegion Code Mapping`
        WHERE code_type = 'Kemendagri Code'
        AND code_value = %s
        LIMIT 1
    """, (code,), as_dict=True)

    if result:
        return result[0]["parent"]

    return None