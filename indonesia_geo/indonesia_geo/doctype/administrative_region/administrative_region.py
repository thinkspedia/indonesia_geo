# Copyright (c) 2026, Thinkspedia and contributors
# For license information, please see license.txt

import frappe
from frappe.utils.nestedset import NestedSet


class AdministrativeRegion(NestedSet):
	
    def validate(self):
        self.set_group_flag()
        self.validate_region_codes()
        self.validate_group_logic()
        
    # ----------------------------------------
    # AUTO GROUP LOGIC
    # ----------------------------------------
    def set_group_flag(self):
        leaf_levels = ["Village"]

        if self.level_type in leaf_levels:
            self.is_group = 0
        else:
            self.is_group = 1

    # ----------------------------------------
    # REGION CODE VALIDATION (Overlap Check)
    # ----------------------------------------
    def validate_region_codes(self):
        seen = {}

        for row in self.region_codes:
            key = (row.institution, row.code_type)

            if key not in seen:
                seen[key] = []

            seen[key].append(row)

        for key, rows in seen.items():
            for i in range(len(rows)):
                for j in range(i + 1, len(rows)):
                    r1 = rows[i]
                    r2 = rows[j]

                    if self.date_overlap(r1, r2):
                        frappe.throw(
                            _("Overlapping active codes detected for Institution: {0}, Code Type: {1}")
                            .format(key[0], key[1])
                        )

    def date_overlap(self, r1, r2):
        start1 = r1.effective_date
        end1 = r1.end_date or frappe.utils.nowdate()

        start2 = r2.effective_date
        end2 = r2.end_date or frappe.utils.nowdate()

        if not start1 or not start2:
            return False

        return start1 <= end2 and start2 <= end1
    
    def validate_group_logic(self):
        leaf_levels = ["Village"]

        if self.level_type in leaf_levels and self.is_group:
            frappe.throw("Village level cannot be marked as Group.")

        if self.level_type not in leaf_levels and not self.is_group:
            frappe.throw("Non-leaf levels must be marked as Group.")