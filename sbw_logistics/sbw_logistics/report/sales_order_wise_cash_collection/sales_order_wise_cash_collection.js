// Copyright (c) 2025, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.query_reports["Sales Order WIse Cash Collection"] = {
	"filters": [
			{
				fieldname: "employee",
				label: "Employee",
				fieldtype: "Link",
				options: "Employee",
				reqd: 0
			},
			{
				fieldname: "sales_order",
				label: "Sales Order",
				fieldtype: "Link",
				options: "Sales Order",
				reqd: 0
			},
			{
				fieldname: "company",
				label: __("Company"),
				fieldtype: "Link",
				options: "Company",
				default: frappe.defaults.get_user_default("Company"),
				reqd: 1,
			},
    ],
};
