frappe.ui.form.on("Sales Order", {
    customer: function (frm) {
        if (frm.doc.customer.length > 0) {
            frm.call("customerBasedWarehouse").then((r) => {
                if (r.message.filters) {
                    frm.set_query("set_warehouse", function () {
                        return {
                            filters: r.message.filters
                        };
                    });
                }
                else {
                    return
                }
            })
        }
        else {
            return
        }
    },
    refresh: function (frm) {
        frm.call("updateAdvanceHistory");
        frm.add_custom_button(__('Advance Entry'), function () {
            frappe.call({
                method: "sbw_logistics.public.py.salesOrder.get_advance_details",
                args: {
                    "name": frm.doc.name 
                },
                callback: function (response) {
                    const advance_amount = response.message || 0; 
                    
                    let d = new frappe.ui.Dialog({
                        title: 'Enter details',
                        fields: [
                           
                            {
                                label: 'Customer',
                                fieldname: 'customer',
                                fieldtype: 'Link',
                                options: 'Customer',
                                default: frm.doc.customer,
                                read_only: 1
                            },
                            {
                                label: 'Sales Person',
                                fieldname: 'sales_person',
                                fieldtype: 'Link',
                                options: 'Sales Person',
                                default: frm.doc.custom_sales_person,
                                read_only: 1
                            },
                            {
                                label: 'Mode Of Payment',
                                fieldname: 'mode_of_payment',
                                fieldtype: 'Link',
                                options: 'Mode of Payment'
                            },
                            {
                                label: 'Till Date Advance Amount',
                                fieldname: 'advance_amount',
                                fieldtype: 'Currency',
                                default: advance_amount, 
                                read_only: 1 
                            },
                            {
                                label: 'Amount',
                                fieldname: 'amount',
                                fieldtype: 'Currency',
                            }
                        ],
                        size: 'small',
                        primary_action_label: 'Make',
                        primary_action(values) {
                            if (values.amount > frm.doc.rounded_total) {
                                frappe.msgprint(__('The advance amount cannot more then grand total of the Sales Order.'));
                                return;
                            }
                            frappe.call({
                                method: "sbw_logistics.public.py.salesOrder.create_advance_entry",
                                args: {
                                    "doctype": frm.doc.doctype,
                                    "name": frm.doc.name,
                                    "grand_total": frm.doc.rounded_total,
                                    "sales_person": values.sales_person,
                                    "customer": values.customer,
                                    "mode_of_payment": values.mode_of_payment,
                                    "advance_amount": values.amount,
                                    "customer_name": frm.doc.customer_name
                                },
                                callback: (r) => frappe.msgprint(r.message)
                            });
                            d.hide();
                        }
                    });
                    d.show();
                }
            });
        }, __("Utilities"));
    }
    
})