// Copyright (c) 2026, Thinkspedia and contributors
// For license information, please see license.txt

frappe.ui.form.on("Indonesia Geo Import", {
    refresh(frm) {

        if (frm.doc.status !== "Running") {
            frm.add_custom_button("Start Import", function() {
                frappe.call({
                    method: "start_import",
                    doc: frm.doc,
                    callback: function() {
                        frm.reload_doc();
                    }
                });
            });
        }

        frappe.realtime.on("region_import_progress", function(data) {
            if (frm.doc.status === "Running") {
                frm.set_value("progress", data.percent || 0);
                frm.refresh_field("progress");
            }
        });
    }
});