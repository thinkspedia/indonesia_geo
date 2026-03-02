import frappe
import json
from pathlib import Path


def import_geojson_folder(folder_path):

    folder = Path(folder_path)
    files = list(folder.glob("*.geojson"))

    total = len(files)
    counter = 0

    frappe.logger().info(f"Importing {total} geojson files")

    for file in files:

        code = file.stem.strip()

        with open(file) as f:
            geojson_data = json.load(f)

        region_name = frappe.db.sql("""
            SELECT parent
            FROM `tabRegion Code Mapping`
            WHERE code_type = 'Kemendagri Code'
            AND code_value = %s
            LIMIT 1
        """, (code,), as_dict=True)

        if not region_name:
            frappe.logger().warning(
                f"Region not found for code {code}"
            )
            continue

        region_name = region_name[0]["parent"]

        existing = frappe.db.exists(
            "Administrative Region Geometry",
            {"administrative_region": region_name}
        )

        if existing:
            doc = frappe.get_doc(
                "Administrative Region Geometry",
                existing
            )
        else:
            doc = frappe.get_doc({
                "doctype": "Administrative Region Geometry",
                "administrative_region": region_name,
                "kemendagri_code": code,
                "geometry_type": geojson_data.get("type"),
            })

        doc.geojson = json.dumps(geojson_data)

        if existing:
            doc.save(ignore_permissions=True)
        else:
            doc.insert(ignore_permissions=True)

        counter += 1

        if counter % 200 == 0:
            frappe.logger().info(f"Processed {counter}/{total}")

    frappe.db.commit()
    frappe.logger().info("Geometry import completed.")