import frappe
import csv
import time

from pathlib import Path
from frappe.utils.nestedset import rebuild_tree
from frappe.utils import getdate, now

BATCH_SIZE = 2000
DATA_VERSION = "v2024"
INSTITUTION = "Kemendagri"

# =====================================================
# UTILITIES
# =====================================================

def normalize_code(code):
    return str(code).replace('"', '').strip()


def map_row(row):
    return {
        "name": (row.get("region_name") or row.get("nama") or "").strip(),
        "code": normalize_code(row.get("kemendagri_code") or row.get("kode")),
        "latitude": row.get("latitude") or row.get("lat"),
        "longitude": row.get("longitude") or row.get("lng"),
        "effective_date": row.get("effective_date") or "2024-01-01"
    }


def detect_level(code):
    return len(code.split("."))


def get_parent_code(code):
    segments = code.split(".")
    return "ID" if len(segments) == 1 else ".".join(segments[:-1])


def get_level_type(name, code):
    level = detect_level(code)

    if level == 1:
        return "Province"
    if level == 2:
        return "City" if name.startswith("Kota ") else "Regency"
    if level == 3:
        return "District"
    if level == 4:
        return "Village"

    frappe.throw(f"Invalid region code format: {code}")


def get_hierarchy_level(code):
    return detect_level(code) + 1


def get_is_group(hierarchy_level):
    return 0 if hierarchy_level == 5 else 1


# =====================================================
# COUNTRY ROOT
# =====================================================

def ensure_country_root():
    if frappe.db.exists("Administrative Region", "ID"):
        return

    frappe.get_doc({
        "doctype": "Administrative Region",
        "region_code": "ID",
        "region_name": "Indonesia",
        "level_type": "Country",
        "hierarchy_level": 1,
        "parent_administrative_region": None,
        "effective_date": getdate("1945-08-17"),
        "is_group": 1,
        "is_active": 1,
        "latitude": -0.7893,
        "longitude": 113.9213,
    }).insert(ignore_permissions=True)

    frappe.db.commit()


# =====================================================
# GENERIC BULK WRITER
# =====================================================

def bulk_insert_regions(batch):

    if not batch:
        return

    fields = [
        "name",
        "region_code",
        "region_name",
        "level_type",
        "hierarchy_level",
        "parent_administrative_region",
        "is_group",
        "is_active",
        "effective_date",
        "latitude",
        "longitude",
    ]

    values = [
        (
            r["name"],
            r["region_code"],
            r["region_name"],
            r["level_type"],
            r["hierarchy_level"],
            r["parent_administrative_region"],
            r["is_group"],
            r["is_active"],
            r["effective_date"],
            r["latitude"],
            r["longitude"],
        )
        for r in batch
    ]

    frappe.db.bulk_insert("Administrative Region", fields=fields, values=values)
    frappe.db.commit()


def bulk_insert_mappings(codes, effective_date="2024-01-01"):

    existing = set(
        frappe.get_all(
            "Region Code Mapping",
            filters={"institution": INSTITUTION},
            pluck="code_value"
        )
    )

    to_insert = []

    for code in codes:
        if code in existing:
            continue

        to_insert.append({
            "name": f"{INSTITUTION}-{code}",
            "region": code,
            "institution": INSTITUTION,
            "code_type": INSTITUTION,
            "code_value": code,
            "effective_date": effective_date,
            "is_active": 1
        })

    if not to_insert:
        return

    fields = [
        "name",
        "region",
        "institution",
        "code_type",
        "code_value",
        "effective_date",
        "is_active",
    ]

    for i in range(0, len(to_insert), 2000):
        chunk = to_insert[i:i+2000]

        values = [
            (
                m["name"],
                m["region"],
                m["institution"],
                m["code_type"],
                m["code_value"],
                m["effective_date"],
                m["is_active"],
            )
            for m in chunk
        ]

        try:
            frappe.db.bulk_insert(
                "Region Code Mapping",
                fields=fields,
                values=values
            )
            frappe.db.commit()
        except Exception as e:
            frappe.logger().error(f"Mapping batch failed: {e}")


# =====================================================
# SMALL MODE (SYNC)
# =====================================================

def import_reference_small(filename):

    ensure_country_root()

    file_path = _get_file_path(filename)

    with open(file_path, newline='', encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:

            mapped = map_row(row)
            if not mapped["name"] or not mapped["code"]:
                continue

            code = mapped["code"]

            doc = frappe.get_doc({
                "doctype": "Administrative Region",
                "region_code": code,
                "region_name": mapped["name"],
                "level_type": get_level_type(mapped["name"], code),
                "hierarchy_level": get_hierarchy_level(code),
                "parent_administrative_region": get_parent_code(code),
                "is_group": get_is_group(get_hierarchy_level(code)),
                "is_active": 1,
                "effective_date": mapped["effective_date"],
                "latitude": float(mapped["latitude"]) if mapped["latitude"] else None,
                "longitude": float(mapped["longitude"]) if mapped["longitude"] else None,
            })

            if frappe.db.exists("Administrative Region", code):
                existing = frappe.get_doc("Administrative Region", code)
                existing.update(doc.as_dict())
                existing.save(ignore_permissions=True)
            else:
                doc.insert(ignore_permissions=True)

            ensure_region_code_mapping(code, mapped["effective_date"])

    frappe.db.commit()
    frappe.logger().info(f"Small import completed: {filename}")


def smart_import(filename, import_docname=None):

    file_path = _get_file_path(filename)
    total = _count_rows(file_path)

    if total < 10000:
        return import_reference_small(filename)

    return enqueue_large_import(filename)

# =====================================================
# LARGE MODE (ASYNC + STREAMING)
# =====================================================

def enqueue_large_import(filename):
    frappe.enqueue(
        "indonesia_geo.scripts.import_engine.import_reference_large",
        filename=filename,
        queue="long",
        timeout=7200
    )


def import_reference_large(filename, import_docname=None):

    start_time = time.time()

    try:
        _ensure_single_running(import_docname)

        ensure_country_root()

        file_path = _get_file_path(filename)

        total_rows = _count_rows(file_path)

        if import_docname:
            frappe.db.set_value(
                "Indonesia Geo Import",
                import_docname,
                {
                    "status": "Running",
                    "started_at": now(),
                    "total_rows": total_rows,
                    "processed_rows": 0,
                    "progress": 0,
                    "import_locked": 1,
                }
            )
            frappe.db.commit()

        batch = []
        mapping_codes = set()
        processed = 0

        with open(file_path, newline='', encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:

                mapped = map_row(row)

                if not mapped["name"] or not mapped["code"]:
                    continue

                code = mapped["code"]

                # RESUME SUPPORT
                if import_docname:
                    last_code = frappe.db.get_value(
                        "Indonesia Geo Import",
                        import_docname,
                        "last_processed_code"
                    )
                    if last_code and code <= last_code:
                        continue

                if frappe.db.exists("Administrative Region", code):
                    continue

                hierarchy = get_hierarchy_level(code)

                batch.append({
                    "name": code,
                    "region_code": code,
                    "region_name": mapped["name"],
                    "level_type": get_level_type(mapped["name"], code),
                    "hierarchy_level": hierarchy,
                    "parent_administrative_region": get_parent_code(code),
                    "is_group": get_is_group(hierarchy),
                    "is_active": 1,
                    "effective_date": mapped["effective_date"],
                    "latitude": float(mapped["latitude"]) if mapped["latitude"] else None,
                    "longitude": float(mapped["longitude"]) if mapped["longitude"] else None,
                })

                mapping_codes.add(code)

                if len(batch) >= BATCH_SIZE:
                    bulk_insert_regions(batch)
                    processed += len(batch)
                    last_processed = batch[-1]["region_code"]
                    batch = []

                    _update_progress(
                        import_docname,
                        processed,
                        total_rows,
                        start_time,
                        last_processed
                    )

        if batch:
            bulk_insert_regions(batch)
            processed += len(batch)
            last_processed = batch[-1]["region_code"]
            _update_progress(
                import_docname,
                processed,
                total_rows,
                start_time,
                last_processed
            )

        rebuild_tree("Administrative Region")

        bulk_insert_mappings(mapping_codes)

        _run_integrity_audit()

        if import_docname:
            frappe.db.set_value(
                "Indonesia Geo Import",
                import_docname,
                {
                    "status": "Completed",
                    "progress": 100,
                    "finished_at": now(),
                    "import_locked": 0,
                }
            )
            frappe.db.commit()

    except Exception as e:

        if import_docname:
            frappe.db.set_value(
                "Indonesia Geo Import",
                import_docname,
                {
                    "status": "Failed",
                    "last_error": str(e),
                    "finished_at": now(),
                    "import_locked": 0,
                }
            )
            frappe.db.commit()

        frappe.logger().error(str(e))
        raise


# =====================================================
# HELPERS
# =====================================================

def ensure_region_code_mapping(region_code, effective_date):

    if frappe.db.exists(
        "Region Code Mapping",
        {
            "region": region_code,
            "institution": INSTITUTION,
            "code_value": region_code
        }
    ):
        return

    frappe.get_doc({
        "doctype": "Region Code Mapping",
        "region": region_code,
        "institution": INSTITUTION,
        "code_type": INSTITUTION,
        "code_value": region_code,
        "effective_date": effective_date,
        "is_active": 1
    }).insert(ignore_permissions=True)


def _get_file_path(filename):
    return Path(__file__).parent.parent / "data" / DATA_VERSION / filename


def _update_progress(import_docname, total_processed):

    if not import_docname:
        return

    frappe.db.set_value(
        "Indonesia Geo Import",
        import_docname,
        {
            "processed_rows": total_processed
        }
    )

    frappe.publish_realtime(
        "region_import_progress",
        {
            "current": total_processed
        }
    )

    frappe.db.commit()
    
    
def _ensure_single_running(import_docname):
    running = frappe.get_all(
        "Indonesia Geo Import",
        filters={"status": "Running"},
        pluck="name"
    )
    if running and running[0] != import_docname:
        frappe.throw("Another import is currently running.")
        

def _ensure_single_running(import_docname):
    running = frappe.get_all(
        "Indonesia Geo Import",
        filters={"status": "Running"},
        pluck="name"
    )
    if running and running[0] != import_docname:
        frappe.throw("Another import is currently running.")
        
        
def _update_progress(docname, processed, total, start_time, last_code):

    if not docname:
        return

    elapsed = time.time() - start_time
    speed = processed / elapsed if elapsed > 0 else 0
    remaining = total - processed
    eta = remaining / speed if speed > 0 else 0
    percent = round((processed / total) * 100, 2)

    frappe.db.set_value(
        "Indonesia Geo Import",
        docname,
        {
            "processed_rows": processed,
            "progress": percent,
            "speed_per_sec": round(speed, 2),
            "eta_seconds": int(eta),
            "last_processed_code": last_code
        }
    )

    frappe.publish_realtime(
        "region_import_progress",
        {
            "current": processed,
            "percent": percent
        }
    )

    frappe.db.commit()


def _run_integrity_audit():

    orphan = frappe.db.sql("""
        SELECT COUNT(*) FROM `tabAdministrative Region`
        WHERE hierarchy_level > 1
        AND parent_administrative_region IS NULL
    """)[0][0]

    if orphan > 0:
        frappe.logger().error(f"Integrity issue: {orphan} orphan nodes detected")


def _count_rows(path):
    with open(path, encoding="utf-8") as f:
        return sum(1 for _ in f) - 1