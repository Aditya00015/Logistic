frappe.ui.form.on("Vehicle", {
    refresh: function(frm) {
        frm.set_query("custom_warehouse_type", function() {
            return {
                filters: {
                    "custom_is_vehicle_type": 1
                }
            };
        });
    }
});
