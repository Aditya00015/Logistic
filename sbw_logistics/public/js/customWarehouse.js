frappe.ui.form.on("Warehouse", {
    
    refresh: function (frm) {
        if (frm.doc.custom_latitude && frm.doc.custom_longitude) {
            const latlng = [frm.doc.custom_latitude, frm.doc.custom_longitude]; 
            const map = frm.fields_dict["custom_warehouse_location"].map;
            if (map) {
                map.setView(latlng, 16);
                const marker = L.marker(latlng, {
                    draggable: false, 
                }).addTo(map);
                marker.bindPopup(frm.doc.name).openPopup();
                marker.on("click", function () {
                    map.setZoom(8); 
                    map.panTo(latlng); 
                });
            } else {
                console.log("Map is not initialized yet.");
            }
        } else {
            console.log("Latitude and longitude are not available.");
        }
        frm.trigger("toggle_user_field");
        console.log("Form refreshed");

    },
    custom_fetch_location: function(frm) {
        frm.call("getLatLng")
        frm.refresh_field("custom_warehouse_location")
    },
    warehouse_type: function(frm) {
        frm.trigger("toggle_user_field");
    },
        toggle_user_field: function(frm) {
            console.log("Fetching Warehouse Type:", frm.doc.warehouse_type);

        if (frm.doc.warehouse_type) {
            frappe.db.get_doc("Warehouse Type", frm.doc.warehouse_type)
                .then(doc => {
                    let is_sample = doc.custom_is_sample_warehouse_ === 1;

                    // Show/Hide user field
                    frm.toggle_display("custom_user", is_sample);

                    // Make mandatory or not
                    frm.set_df_property("custom_user", "reqd", is_sample);

                    if (!is_sample) {
                        frm.set_value("custom_user", null);
                    }
                });
        } else {
            frm.toggle_display("custom_user", false);
            frm.set_df_property("custom_user", "reqd", false);
            frm.set_value("custom_user", null);
        }
    }
    
});
