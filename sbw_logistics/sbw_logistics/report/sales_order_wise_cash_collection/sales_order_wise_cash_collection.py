# Copyright (c) 2025, Sanskar Technolab and contributors
# For license information, please see license.txt

# import frappe


# Copyright (c) 2025, Sanskar Technolab
# For license information, please see license.txt

import frappe


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        # {
        #     "label": "Employee",
        #     "fieldname": "employee",
        #     "fieldtype": "Data",
        #     "width": 150,
        # },
        {
            "label": "Sales Person Name",
            "fieldname": "sales_person_name",
            "fieldtype": "Data",
            "width": 150,
        },
        # {
        #     "label": "Reference Doctype",
        #     "fieldname": "reference_doctype",
        #     "fieldtype": "Data",
        #     "width": 150,
        # },
        {
            "label": "Reference Docname",
            "fieldname": "reference_docname",
            "fieldtype": "Dynamic Link",
            "options": "reference_doctype",
            "width": 150,
        },
        {
            "label": "Posting Date",
            "fieldname": "posting_date",
            "fieldtype": "Date",
            "width": 120,
        },
        {
            "label": "Customer",
            "fieldname": "customer",
            "fieldtype": "Link",
            "options": "Customer",
            "width": 180,
        },
        {
            "label": "Collected Amount",
            "fieldname": "total_amount",
            "fieldtype": "Currency",
            "width": 120,
        },
        {
            "label": "Sales Order Amount",
            "fieldname": "grand_total",
            "fieldtype": "Currency",
            "width": 120,
        },
        {
            "label": "Outstanding Amount",
            "fieldname": "outstanding_amount",
            "fieldtype": "Currency",
            "width": 130,
        },
  
        {
            "label": "Mode of Payment",
            "fieldname": "mode_of_payment",
            "fieldtype": "Link",
            "options": "Mode of Payment",
            "width": 150,
        },
         {
            "label": "Aging",
            "fieldname": "aging_days",
            "fieldtype": "dara",
            "options": "Mode of Payment",
            "width": 150,
        },
    ]


def get_data(filters):
    conditions = ""

    if filters:
        if filters.get("company"):
            conditions += " AND so.company = %(company)s"
        if filters.get("employee"):
            conditions += " AND emp.name = %(employee)s"
        if filters.get("from_date") and filters.get("to_date"):
            conditions += " AND cc.posting_date BETWEEN %(from_date)s AND %(to_date)s"
        if filters.get("reference_doctype"):
            conditions += " AND cc.reference_doctype = %(reference_doctype)s"
        if filters.get("sales_order"):
            conditions += " AND cc.reference_docname = %(sales_order)s"

    query = f"""
        SELECT
            MAX(so.transaction_date) as posting_date,
            MAX(cc.party) as customer,
            cc.reference_doctype,
            cc.reference_docname,
            emp.name as employee,
            emp.employee_name as sales_person_name,
            MAX(cc.mode_of_collection) as mode_of_payment,
            SUM(cc.amount) as total_amount,
            so.grand_total,
            (so.grand_total - SUM(cc.amount)) as outstanding_amount,
            DATEDIFF(CURDATE(), so.transaction_date) as aging_days
        FROM `tabCash Collection` cc
        LEFT JOIN `tabSales Order` so
            ON cc.reference_doctype = 'Sales Order' AND cc.reference_docname = so.name
        LEFT JOIN `tabSales Person` sp on sp.name = so.custom_sales_person
        LEFT JOIN `tabEmployee` emp on emp.name = sp.employee

        WHERE 1=1 AND cc.reference_doctype="Sales Order" {conditions}
        GROUP BY cc.reference_docname, cc.reference_doctype, so.grand_total
        ORDER BY MAX(cc.posting_date) DESC
    """
    return frappe.db.sql(query, filters, as_dict=True)
