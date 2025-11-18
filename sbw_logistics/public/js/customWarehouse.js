// frappe.ui.form.on("Warehouse", {
    
//     refresh: function (frm) {
//         if (frm.doc.custom_latitude && frm.doc.custom_longitude) {
//             const latlng = [frm.doc.custom_latitude, frm.doc.custom_longitude]; 
//             const map = frm.fields_dict["custom_warehouse_location"].map;
//             if (map) {
//                 map.setView(latlng, 16);
//                 const marker = L.marker(latlng, {
//                     draggable: false, 
//                 }).addTo(map);
//                 marker.bindPopup(frm.doc.name).openPopup();
//                 marker.on("click", function () {
//                     map.setZoom(8); 
//                     map.panTo(latlng); 
//                 });
//             } else {
//                 console.log("Map is not initialized yet.");
//             }
//         } else {
//             console.log("Latitude and longitude are not available.");
//         }
//         // frm.trigger("toggle_user_field");
//         // console.log("Form refreshed");

//     },
//     custom_fetch_location: function(frm) {
//         frm.call("getLatLng")
//         frm.refresh_field("custom_warehouse_location")
//     },
//     warehouse_type: function(frm) {
//         frm.trigger("toggle_user_field");
//     },
//         toggle_user_field: function(frm) {
//             console.log("Fetching Warehouse Type:", frm.doc.warehouse_type);

//         if (frm.doc.warehouse_type) {
//             frappe.db.get_doc("Warehouse Type", frm.doc.warehouse_type)
//                 .then(doc => {
//                     let is_sample = doc.custom_is_sample_warehouse_ === 1;

//                     // Show/Hide user field
//                     frm.toggle_display("custom_user", is_sample);

//                     // Make mandatory or not
//                     frm.set_df_property("custom_user", "reqd", is_sample);

//                     if (!is_sample) {
//                         frm.set_value("custom_user", null);
//                     }
//                 });
//         } else {
//             frm.toggle_display("custom_user", false);
//             frm.set_df_property("custom_user", "reqd", false);
//             frm.set_value("custom_user", null);
//         }
//     }
    
// });


frappe.ui.form.on("Warehouse", {
    refresh: function (frm) {
        // set map view if lat/lng present
        if (frm.doc.custom_latitude && frm.doc.custom_longitude) {
            const latlng = [frm.doc.custom_latitude, frm.doc.custom_longitude];
            const map = frm.fields_dict["custom_warehouse_location"] && frm.fields_dict["custom_warehouse_location"].map;
            if (map) {
                map.setView(latlng, 16);
                // remove previous marker if present
                if (frm._custom_marker) {
                    try { map.removeLayer(frm._custom_marker); } catch (e) {}
                }
                frm._custom_marker = L.marker(latlng, { draggable: false }).addTo(map);
                frm._custom_marker.bindPopup(frm.doc.name || frm.doc.warehouse_name || "Warehouse").openPopup();
                frm._custom_marker.on("click", function () {
                    map.setZoom(8);
                    map.panTo(latlng);
                });
            } else {
                console.log("Map is not initialized yet.");
            }
        } else {
            console.log("Latitude and longitude are not available.");
        }

        // frm.trigger("toggle_user_field");
    },

    custom_fetch_location: function(frm) {
        // call server function (path must match where you placed python code)
        frappe.call({
            method: "sbw_logistics.public.py.customWarehouse.geocode_warehouse_address",
            args: {
                address_line_1: frm.doc.address_line_1,
                address_line_2: frm.doc.address_line_2,
                city: frm.doc.city,
                state: frm.doc.state,
                pin: frm.doc.pin
            },
            freeze: true,
            freeze_message: "Fetching coordinates...",
            callback: function(r) {
                if (!r || !r.message) {
                    frappe.msgprint("No response from geocode service.");
                    return;
                }
                const lat = r.message.latitude;
                const lng = r.message.longitude;

                // set fields on form but do not save
                frm.set_value("custom_latitude", lat);
                frm.set_value("custom_longitude", lng);
                frm.refresh_field("custom_latitude");
                frm.refresh_field("custom_longitude");

                // update map immediately if present
                const mapField = frm.fields_dict["custom_warehouse_location"];
                const map = mapField && mapField.map;
                if (map) {
                    const latlng = [lat, lng];
                    map.setView(latlng, 16);

                    // remove old marker if exists
                    if (frm._custom_marker) {
                        try { map.removeLayer(frm._custom_marker); } catch (e) {}
                    }

                    frm._custom_marker = L.marker(latlng, { draggable: false }).addTo(map);
                    frm._custom_marker.bindPopup(frm.doc.name || r.message.address || "Warehouse").openPopup();
                } else {
                    console.log("Map not ready — coordinates set on form.");
                }

                frappe.show_alert({ message: __("Coordinates found. Save the document to persist them."), indicator: "green" });
            },
            error: function(err) {
                // optional: show a friendly message
                console.error(err);
                frappe.msgprint("Unable to fetch coordinates");
            }
        });
    },

    // rest of your code unchanged...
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
