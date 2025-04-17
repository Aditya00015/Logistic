# Copyright (c) 2025, Sanskar Technolab and contributors
# For license information, please see license.txt
import frappe
from frappe.utils import nowdate, getdate



def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        {
            "label": "Name of Collector",
            "fieldname": "sales_person_name",
            "fieldtype": "Data",
            "width": 150,
        },
         {
            "label": "Designation",
            "fieldname": "designation",
            "fieldtype": "Data",
            "width": 150,
        },
        {
            "label": "Amount Held",
            "fieldname": "amount_held",
            "fieldtype": "Currency",
            "width": 150,
        },
        {
            "label": "Days Since Collection",
            "fieldname": "day_since_collection",
            "fieldtype": "Int",
            "width": 150,
        },
    ]

from frappe.utils import date_diff, getdate

def get_data(filters=None):
    data = []
    sales_data = {}

    cash_collections = frappe.get_all(
        "Cash Collection",
        filters={"docstatus": 1},
        fields=["name", "receiver", "amount", "posting_date", "settled", "settlement_date"]
    )

    for entry in cash_collections:
        employee = frappe.get_value(
            "Employee",
            {"user_id": entry.receiver},
            ["employee_name", "company", "name", "designation"],
            as_dict=True
        )

        if not employee:
            continue

        if filters and filters.get("company") and employee.company != filters.get("company"):
            continue

        if filters and filters.get("employee") and employee.name != filters.get("employee"):
            continue

        full_name = employee.employee_name

        if entry.settled and entry.settlement_date:
            days = date_diff(getdate(entry.settlement_date), getdate(entry.posting_date))
        else:
            days = date_diff(getdate(), getdate(entry.posting_date))

        if full_name in sales_data:
            sales_data[full_name]["amount_held"] += entry.amount
            sales_data[full_name]["day_since_collection"] = max(
                sales_data[full_name]["day_since_collection"], days
            )
        else:
            sales_data[full_name] = {
                "sales_person_name": full_name,
                "designation": employee.designation,
                "amount_held": entry.amount,
                "day_since_collection": days
            }

    return list(sales_data.values())
