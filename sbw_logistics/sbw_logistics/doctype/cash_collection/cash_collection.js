// Copyright (c) 2024, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Cash Collection", {
    refresh: function(frm) {
        frm.set_query('party_type', function() {
            return {
                filters: [
                    ['name', 'in', ['Driver', 'Customer', 'Supplier',"Sales Person"]]
                ]
            };
        });
        frm.set_query('paid_to', function() {
            return {
                filters: [
                    ['name', 'in', ['Driver',  'Supplier',"Sales Person"]]
                ]
            };
        });

        frm.fields_dict['advance_entry_history'].grid.get_field('reference_doctype').get_query = function() {
            return {
                filters: [
                    ['name', 'in', ['Sales Order', 'Delivery Note', 'Sales Invoice']]
                ]
            };
        };
    }
    
});
