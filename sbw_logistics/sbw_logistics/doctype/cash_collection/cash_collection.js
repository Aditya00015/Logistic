// Copyright (c) 2024, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Cash Collection", {
    refresh: function(frm) {
        frm.set_query('party_type', () => ({
            filters: [
                ['name', 'in', ['','Driver', 'Customer', 'Supplier', 'Sales Person']]
            ]
        }));

        frm.set_query('paid_to', () => ({
            filters: [
                ['name', 'in', ['Driver', 'Supplier', 'Sales Person']]
            ]
        }));

        frm.fields_dict['advance_entry_history'].grid.get_field('reference_doctype').get_query = () => ({
            filters: [
                ['name', 'in', ['Sales Order', 'Delivery Note', 'Sales Invoice']]
            ]
        });
        frm.add_custom_button(__('Create Cash Collection'), function () {
            frm.call("shareAmount").then((r) => {
                console.log("New Cash Collection record created:", r.message);
        
                // Open the newly created Cash Collection record in the form view
                frappe.set_route("Form", "Cash Collection", r.message);
            })
        }, __("Utilities"));
        
    },

    receiver: function(frm) {
        if (frm.doc.receiver && frm.doc.paid_to) {
            frappe.call({
                method: "frappe.client.get_value",
                args: {
                    doctype: frm.doc.paid_to,
                    fieldname: "employee",
                    filters: { name: frm.doc.receiver }
                },
                callback: function(r) {
                    frm.set_value('employee_id', r.message ? r.message.employee : null);
                }
            });
        } else {
            frm.set_value('employee_id', null); 
        }
    },

    paid_to: function(frm) {
        frm.set_value('receiver', null);
        frm.set_value('employee_id', null);
    },

    party: function(frm) {
        if (frm.doc.party && frm.doc.party_type) {
            const field_to_fetch = frm.doc.party_type === "Customer" ? "customer_name" : "employee";
            frappe.call({
                method: "frappe.client.get_value",
                args: {
                    doctype: frm.doc.party_type,
                    fieldname: field_to_fetch,
                    filters: { name: frm.doc.party }
                },
                callback: function(r) {
                    const field_to_set = frm.doc.party_type === "Customer" ? 'customer_name' : 'party_name';
                    frm.set_value(field_to_set, r.message ? r.message[field_to_fetch] : null);
                }
            });
        } else {
            frm.set_value('party_name', null);
            frm.set_value('customer_name', null);
        }
    }
});
