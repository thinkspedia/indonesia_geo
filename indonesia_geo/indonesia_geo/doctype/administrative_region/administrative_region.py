# Copyright (c) 2026, Thinkspedia and contributors
# For license information, please see license.txt

import frappe
from frappe.utils.nestedset import NestedSet


class AdministrativeRegion(NestedSet):
	
    # =========================================
    # Main Validation Entry
    # =========================================

    def validate(self):
        self.normalize_code()
        self.validate_level_depth()
        self.validate_parent_presence()
        self.validate_parent_depth()
        self.validate_prefix_consistency()

    # =========================================
    # Utilities
    # =========================================

    def normalize_code(self):
        if self.region_code:
            self.region_code = str(self.region_code).strip()

    def get_segment_depth(self):
        if self.region_code == "ID":
            return 0
        return len(self.region_code.split("."))

    # =========================================
    # Level Validation
    # =========================================

    def validate_level_depth(self):
        """
        hierarchy_level harus konsisten dengan segment depth.
        Country (ID) = level 1
        Province (11) = level 2
        Regency (11.06) = level 3
        District (11.06.19) = level 4
        Village (11.06.19.2002) = level 5
        """

        if self.region_code == "ID":
            if self.hierarchy_level != 1:
                frappe.throw("Country must have hierarchy_level = 1")
            return

        expected_level = self.get_segment_depth() + 1

        if self.hierarchy_level != expected_level:
            frappe.throw(
                f"Hierarchy level mismatch for code {self.region_code}. "
                f"Expected {expected_level}"
            )

    # =========================================
    # Parent Validation
    # =========================================

    def validate_parent_presence(self):
        """
        Semua selain Country wajib punya parent.
        """

        if self.region_code == "ID":
            if self.parent_administrative_region:
                frappe.throw("Country must not have a parent.")
            return

        if not self.parent_administrative_region:
            frappe.throw("Parent Administrative Region is required.")

    def validate_parent_depth(self):
        """
        Parent harus level di atasnya.
        """

        if self.region_code == "ID":
            return

        parent = frappe.get_doc(
            "Administrative Region",
            self.parent_administrative_region
        )

        if parent.hierarchy_level != self.hierarchy_level - 1:
            frappe.throw(
                f"Invalid hierarchy: parent level must be "
                f"{self.hierarchy_level - 1}"
            )

    def validate_prefix_consistency(self):
        """
        Parent code harus sesuai prefix region_code.
        """

        if self.region_code == "ID":
            return

        if self.hierarchy_level == 2:
            # Province → parent harus ID
            if self.parent_administrative_region != "ID":
                frappe.throw("Province parent must be 'ID'")
            return

        expected_parent = ".".join(self.region_code.split(".")[:-1])

        if self.parent_administrative_region != expected_parent:
            frappe.throw(
                f"Parent code mismatch. Expected {expected_parent}"
            )

    # =========================================
    # Optional: Prefix Naming Validation (Level 2 Only)
    # =========================================

    def validate_prefix_naming(self):
        """
        Prefix Kota/Kabupaten hanya divalidasi untuk level 3 (Regency/City).
        Tidak berlaku untuk District/Village.
        """

        if self.hierarchy_level != 3:
            return

        if self.level_type == "City":
            if not self.region_name.startswith("Kota "):
                frappe.throw("City must start with 'Kota '")

        if self.level_type == "Regency":
            if not self.region_name.startswith("Kabupaten "):
                frappe.throw("Regency must start with 'Kabupaten '")