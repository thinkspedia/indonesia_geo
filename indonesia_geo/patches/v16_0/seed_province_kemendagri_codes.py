import frappe


def execute():

    source_name = "Kemendagri Master Wilayah 2024"

    # Ensure Administrative Data Source exists
    if not frappe.db.exists("Administrative Data Source", source_name):
        source = frappe.get_doc({
            "doctype": "Administrative Data Source",
            "source_name": source_name,
            "institution": "Kementerian Dalam Negeri",
            "source_type": "Government Dataset",
            "publication_date": "2024-01-01",
            "verification_status": "Verified"
        })
        source.insert(ignore_permissions=True)
    else:
        source = frappe.get_doc("Data Source", source_name)

    province_codes = {
        "Aceh": "11",
        "Sumatera Utara": "12",
        "Sumatera Barat": "13",
        "Riau": "14",
        "Jambi": "15",
        "Sumatera Selatan": "16",
        "Bengkulu": "17",
        "Lampung": "18",
        "Kepulauan Bangka Belitung": "19",
        "Kepulauan Riau": "21",
        "DKI Jakarta": "31",
        "Jawa Barat": "32",
        "Jawa Tengah": "33",
        "DI Yogyakarta": "34",
        "Jawa Timur": "35",
        "Banten": "36",
        "Bali": "51",
        "Nusa Tenggara Barat": "52",
        "Nusa Tenggara Timur": "53",
        "Kalimantan Barat": "61",
        "Kalimantan Tengah": "62",
        "Kalimantan Selatan": "63",
        "Kalimantan Timur": "64",
        "Kalimantan Utara": "65",
        "Sulawesi Utara": "71",
        "Sulawesi Tengah": "72",
        "Sulawesi Selatan": "73",
        "Sulawesi Tenggara": "74",
        "Gorontalo": "75",
        "Sulawesi Barat": "76",
        "Maluku": "81",
        "Maluku Utara": "82",
        "Papua": "91",
        "Papua Barat": "92",
        "Papua Selatan": "93",
        "Papua Tengah": "94",
        "Papua Pegunungan": "95",
        "Papua Barat Daya": "96"
    }

    for province, code in province_codes.items():

        if not frappe.db.exists("Administrative Region", province):
            continue

        region = frappe.get_doc("Administrative Region", province)

        # Check if Kemendagri code already exists
        existing = [
            row for row in region.region_codes
            if row.code_type == "Kemendagri Code"
        ]

        if not existing:
            region.append("region_codes", {
                "institution": "Kemendagri",
                "code_type": "Kemendagri Code",
                "code_value": code,
                "effective_date": "2024-01-01",
                "data_source": source.name
            })
            region.save(ignore_permissions=True)

    frappe.db.commit()