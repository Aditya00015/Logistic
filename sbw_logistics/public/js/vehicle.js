frappe.ui.form.on("Vehicle", {
    refresh: function(frm) {
        frm.set_query("custom_warehouse_type", function() {
            return {
                filters: {
                    "custom_is_vehicle_type": 1
                }
            };
        });

        frappe.call({
            method: "sbw_logistics.public.py.vehicle.get_driver_employees", 
            callback: function (r) {
                if (r.message) {
                    frm.set_query("employee", function () {
                        return {
                            filters: {
                                name: ["in", r.message]
                            }
                        };
                    });
                }
            }
        });
    },
     before_save: function (frm) {
        if (frm.doc.license_plate) {
            frm.set_value("license_plate", frm.doc.license_plate.toUpperCase());
        }
    }
});
