import frappe
from indonesia_geo.scripts.import_engine import enqueue_large_import

@frappe.whitelist()
def seed_village_dataset():
    enqueue_large_import("nk_desa_kelurahan.csv")
    return "Village import job enqueued."