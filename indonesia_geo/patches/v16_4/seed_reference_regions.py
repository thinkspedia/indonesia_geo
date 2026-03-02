import frappe


def execute():

    from indonesia_geo.scripts.import_engine import (
        import_reference_small,
        enqueue_large_import
    )

    frappe.logger().info("Starting national region seed...")

    # ==========================
    # SMALL MODE
    # ==========================

    frappe.logger().info("Seeding Provinces...")
    import_reference_small("nk_provinsi.csv")

    frappe.logger().info("Seeding Regency/City...")
    import_reference_small("nk_kabupaten_kota.csv")
    
    frappe.logger().info("Seeding District...")
    import_reference_small("nk_kecamatan.csv")

    # ==========================
    # LARGE MODE (Village)
    # Uncomment when ready
    # ==========================
    
    # frappe.logger().info("Seeding Village (Large Mode)...")
    # enqueue_large_import("nk_desa_kelurahan.csv")
    

    frappe.logger().info("National region seed completed.")