frappe.ui.form.on("Vehicle Log", {

    refresh: function (frm) {
        toggle_sections(frm);
    },

    custom_type: function (frm) {
        toggle_sections(frm);
    },
    fuel_qty: function (frm) {
        calculate_fuel_price(frm);
    },
    custom_fuel_rate: function (frm) {
        calculate_fuel_price(frm);
    }
});

function calculate_fuel_price(frm) {
    const qty = flt(frm.doc.fuel_qty);
    const rate = flt(frm.doc.custom_fuel_rate);

    if (qty && rate) {
        frm.set_value("price", qty * rate);
    } else {
        frm.set_value("price", 0);
    }
}


function toggle_sections(frm) {
    const customType = frm.doc.custom_type;
    
    frm.set_df_property("refuelling_details", "hidden", 0);
    frm.set_df_property("service_details", "hidden", 0);

    
    if (customType === "Service Vehicle") {
        frm.set_df_property("refuelling_details", "hidden", 1);
    } else if (customType === "Fuel Type") {
        frm.set_df_property("service_details", "hidden", 1);
    } else if (customType === "Odometer") {
        frm.set_df_property("refuelling_details", "hidden", 1);
        frm.set_df_property("service_details", "hidden", 1);
    }
}
