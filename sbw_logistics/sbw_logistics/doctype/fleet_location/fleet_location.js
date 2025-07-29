// Copyright (c) 2025, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Fleet Location", {
    refresh: function (frm) {
        if (frm.doc.latitude && frm.doc.longitude) {
            const latlng = [frm.doc.latitude, frm.doc.longitude]
            const map = frm.fields_dict['location'].map
            if (map) {
                console.log("object");
                map.setView(latlng, 16)
                const marker = L.marker(latlng, {
                    draggable: false
                }).addTo(map)
                marker.bindPopup(frm.doc.name).openPopup()
                marker.on('click', function () {
                    map.setZoom(8)
                    map.panTo(latlng)
                })
            } else {
                console.log('Map is not initialized yet.')
            }
        } else {
            console.log('Latitude and longitude are not available.')
        }

        console.log("Fetching states for India");
        frappe.call({
            method: "sbw_logistics.sbw_logistics.doctype.fleet_location.fleet_location.get_states",
            callback: function (r) {
                if (r.message) {
                    console.log(r.message);
                    frm.set_df_property("state", "options", r.message);
                }
            }
        });

    },
    update_coordinates: function (frm) {
        frm.call('getLatLng')
        frm.refresh_field('location')
    },
});
