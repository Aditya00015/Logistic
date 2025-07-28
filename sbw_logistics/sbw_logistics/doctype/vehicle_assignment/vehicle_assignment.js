// Copyright (c) 2025, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Vehicle Assignment", {
    refresh(frm) {
        frm.set_query("driver", function () {
            return {
                filters: {
                    "status": "Active",
                }
            };
        });

        frm.set_query("vehicle", function () {
            return {
                filters: {
                    "custom_status": "Available",
                    "location": frm.doc.location,
                }
            };
        });
    },
});
