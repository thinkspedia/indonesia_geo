import frappe


def execute():
    if not frappe.db.exists("Administrative Region", "Indonesia"):
        return  # safety check, root must exist

    provinces = [
        "Aceh","Sumatera Utara","Sumatera Barat","Riau","Jambi",
        "Sumatera Selatan","Bengkulu","Lampung",
        "Kepulauan Bangka Belitung","Kepulauan Riau",
        "DKI Jakarta","Jawa Barat","Jawa Tengah","DI Yogyakarta",
        "Jawa Timur","Banten","Bali",
        "Nusa Tenggara Barat","Nusa Tenggara Timur",
        "Kalimantan Barat","Kalimantan Tengah","Kalimantan Selatan",
        "Kalimantan Timur","Kalimantan Utara",
        "Sulawesi Utara","Sulawesi Tengah","Sulawesi Selatan",
        "Sulawesi Tenggara","Gorontalo","Sulawesi Barat",
        "Maluku","Maluku Utara",
        "Papua","Papua Barat","Papua Selatan",
        "Papua Tengah","Papua Pegunungan","Papua Barat Daya"
    ]

    for province in provinces:
        if not frappe.db.exists("Administrative Region", province):
            doc = frappe.get_doc({
                "doctype": "Administrative Region",
                "region_name": province,
                "level_type": "Province",
                "parent_administrative_region": "Indonesia",
                "effective_date": "2024-01-01",
                "is_active": 1,
                "is_group": 1
            })
            doc.insert(ignore_permissions=True)

    frappe.db.commit()