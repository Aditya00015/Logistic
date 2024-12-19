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
    }
})