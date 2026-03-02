import frappe


def execute():

    # ===============================
    # Helper
    # ===============================

    def drop_index_if_exists(table, index_name):
        exists = frappe.db.sql(f"""
            SHOW INDEX FROM `{table}`
            WHERE Key_name = '{index_name}'
        """)
        if exists:
            frappe.db.sql(f"DROP INDEX {index_name} ON `{table}`")
            frappe.logger().info(f"Dropped index: {index_name}")

    def create_index_if_not_exists(table, index_name, sql):
        exists = frappe.db.sql(f"""
            SHOW INDEX FROM `{table}`
            WHERE Key_name = '{index_name}'
        """)
        if not exists:
            frappe.db.sql(sql)
            frappe.logger().info(f"Created index: {index_name}")

    # ===============================
    # Administrative Region
    # ===============================

    ar_table = "tabAdministrative Region"

    # Drop old indexes
    drop_index_if_exists(ar_table, "idx_parent_level")
    drop_index_if_exists(ar_table, "idx_hierarchy_parent")
    drop_index_if_exists(ar_table, "idx_lat_long")

    # Recreate optimal composite indexes
    create_index_if_not_exists(
        ar_table,
        "idx_parent_level",
        """
        CREATE INDEX idx_parent_level
        ON `tabAdministrative Region`
        (parent_administrative_region, level_type)
        """
    )

    create_index_if_not_exists(
        ar_table,
        "idx_hierarchy_parent",
        """
        CREATE INDEX idx_hierarchy_parent
        ON `tabAdministrative Region`
        (hierarchy_level, parent_administrative_region)
        """
    )

    create_index_if_not_exists(
        ar_table,
        "idx_lat_long",
        """
        CREATE INDEX idx_lat_long
        ON `tabAdministrative Region`
        (latitude, longitude)
        """
    )

    # ===============================
    # Region Code Mapping
    # ===============================

    rcm_table = "tabRegion Code Mapping"

    drop_index_if_exists(rcm_table, "idx_region")
    drop_index_if_exists(rcm_table, "idx_institution_code")

    create_index_if_not_exists(
        rcm_table,
        "idx_region",
        """
        CREATE INDEX idx_region
        ON `tabRegion Code Mapping`
        (region)
        """
    )

    create_index_if_not_exists(
        rcm_table,
        "idx_institution_code",
        """
        CREATE UNIQUE INDEX idx_institution_code
        ON `tabRegion Code Mapping`
        (institution, code_value)
        """
    )

    frappe.db.commit()
    frappe.logger().info("Index reset and recreation completed.")