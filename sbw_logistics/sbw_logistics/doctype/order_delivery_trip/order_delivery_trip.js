// Copyright (c) 2024, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on("Order Delivery Trip", {
	refresh(frm) {
		if (frm.doc.docstatus === 0) {
			frm.add_custom_button(
				__("Sales Order"),
				() => {
					erpnext.utils.map_current_doc({
						method: "sbw_logistics.sbw_logistics.doctype.order_delivery_trip.order_delivery_trip.fetch_sales_order",
						source_doctype: "Sales Order",
						target: frm,
						date_field: "posting_date",
						setters: {
							company: frm.doc.company,
							set_warehouse: frm.doc.warehouse

						},
						get_query_filters: {
							docstatus: 1,
							company: frm.doc.company,
							set_warehouse: frm.doc.warehouse,
						},
					});
				},
				__("Get Orders from")
			);
		}
	},
	company(frm) {
		if (frm.doc.company.length > 0) {
			frm.set_query("warehouse", function () {
				return {
					filters: {
						company: frm.doc.company,
						warehouse_type: ["not in", "Transit", "Manufacturing"]
					}
				};
			})
		}
	}
});
