// Copyright (c) 2025, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.query_reports["Cash Collection Analytics"] = {
"filters": [
			{
				fieldname: "person_type",
				label: "Person Type",
				fieldtype: "Select",
				options: "\nSales Person\nDriver\nCustomer",
				default: "Customer",
			},
			
			{
				fieldname: "employee",
				label: "Employee",
				fieldtype: "Link",
				options: "Employee",
				reqd: 0
			},
			{
				fieldname: "customer",
				label: "Customer",
				fieldtype: "Link",
				options: "Customer",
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
