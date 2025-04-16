import frappe
from datetime import datetime


def execute(filters=None):
    fiscal_start, fiscal_end = get_current_fiscal_year_range()
    columns = get_columns(filters)
    data = get_data(filters, fiscal_start, fiscal_end)
    return columns, data


def get_columns(filters):
    fiscal_months = [
        ("Apr", 4),
        ("May", 5),
        ("Jun", 6),
        ("Jul", 7),
        ("Aug", 8),
        ("Sep", 9),
        ("Oct", 10),
        ("Nov", 11),
        ("Dec", 12),
        ("Jan", 1),
        ("Feb", 2),
        ("Mar", 3),
    ]

    columns = []

    if filters.get("person_type") == "Sales Person":
        columns.extend(
            [
                {
                    "label": "Employee ID",
                    "fieldname": "employee_id",
                    "fieldtype": "Link",
                    "options": "Employee",
                    "width": 130,
                },
                {
                    "label": "Person Name",
                    "fieldname": "sales_person_name",
                    "fieldtype": "Link",
                    "options": "Sales Person",
                    "width": 200,
                },
                {
                    "label": "Company",
                    "fieldname": "company",
                    "fieldtype": "Link",
                    "options": "Company",
                    "width": 180,
                },
            ]
        )
    elif filters.get("person_type") == "Driver":
        columns.extend(
            [
                {
                    "label": "Employee ID",
                    "fieldname": "employee_id",
                    "fieldtype": "Link",
                    "options": "Employee",
                    "width": 130,
                },
                {
                    "label": "Driver Name",
                    "fieldname": "sales_person_name",  # Reusing same fieldname for simplicity
                    "fieldtype": "Data",
                    "width": 200,
                },
                {
                    "label": "Company",
                    "fieldname": "company",
                    "fieldtype": "Link",
                    "options": "Company",
                    "width": 180,
                },
            ]
        )
    else:
        columns.append(
            {
                "label": "Customer",
                "fieldname": "party",
                "fieldtype": "Link",
                "options": "Customer",
                "width": 200,
            }
        )
        columns.append(
            {
                "label": "Company",
                "fieldname": "company",
                "fieldtype": "Link",
                "options": "Company",
                "width": 180,
            }
        )

    for label, _ in fiscal_months:
        columns.append(
            {
                "label": label,
                "fieldname": label.lower(),
                "fieldtype": "Currency",
                "width": 80,
            }
        )

    return columns



def get_data(filters, fiscal_start, fiscal_end):
    conditions = ["cc.creation BETWEEN %(start_date)s AND %(end_date)s"]
    values = {"start_date": fiscal_start, "end_date": fiscal_end}

    if filters.get("person_type") == "Customer":
        conditions.append("cc.party_type = 'Customer'")
        if filters.get("customer"):
            conditions.append("cc.party = %(customer)s")
            values["customer"] = filters["customer"]
        group_by = (
            "cc.party, MONTH(cc.creation), cc.reference_doctype, cc.reference_docname"
        )
        select_fields = "cc.party, cc.reference_doctype, cc.reference_docname"

    elif filters.get("person_type") == "Sales Person":
        conditions.append("cc.receiver = emp.user_id")
        conditions.append("emp.name = sp.employee")
        if filters.get("company"):
            conditions.append("emp.company = %(company)s")
            values["company"] = filters["company"]
        group_by = "emp.name, sp.name"
        select_fields = (
            "emp.name AS employee_id, emp.employee_name AS sales_person_name, emp.company"
        )

    elif filters.get("person_type") == "Driver":
        conditions.append("cc.receiver = emp.user_id")
        conditions.append("emp.name = driver.employee")
        if filters.get("employee"):
            conditions.append("emp.name = %(employee)s")
            values["employee"] = filters["employee"]
        if filters.get("company"):
            conditions.append("emp.company = %(company)s")
            values["company"] = filters["company"]
        group_by = "cc.party, emp.company, emp.name, emp.employee_name"

        select_fields = "cc.party, emp.company,emp.name AS employee_id, emp.employee_name AS driver_name"

    where_clause = "WHERE " + " AND ".join(conditions)

    raw_data = frappe.db.sql(
        f"""
        SELECT
            {select_fields},
            MONTH(cc.creation) AS month,
            SUM(cc.amount) AS total
        FROM `tabCash Collection` cc
        LEFT JOIN `tabEmployee` emp ON emp.user_id = cc.receiver
        LEFT JOIN `tabSales Person` sp ON sp.employee = emp.name
        LEFT JOIN `tabDriver` driver ON driver.employee = emp.name
        {where_clause}
        GROUP BY {group_by}, MONTH(cc.creation)
        """,
        values,
        as_dict=True,
    )

    fiscal_month_map = {
        4: "apr",
        5: "may",
        6: "jun",
        7: "jul",
        8: "aug",
        9: "sep",
        10: "oct",
        11: "nov",
        12: "dec",
        1: "jan",
        2: "feb",
        3: "mar",
    }

    result = {}

    for row in raw_data:
        month = fiscal_month_map.get(row["month"])

        if filters.get("person_type") == "Customer":
            key = row["party"]

            if "company" not in row or not row["company"]:
                company = None
                if row.get("reference_doctype") and row.get("reference_docname"):
                    try:
                        ref_doc = frappe.get_doc(
                            row["reference_doctype"], row["reference_docname"]
                        )
                        company = getattr(ref_doc, "company", None)
                    except Exception as e:
                        frappe.log_error(
                            f"Error fetching company from {row['reference_doctype']} {row['reference_docname']}: {e}"
                        )
                row["company"] = company or "Unknown"

            if filters.get("company") and row["company"] != filters["company"]:
                continue

            if key not in result:
                result[key] = {
                    "party": key,
                    "company": row["company"],
                    **{m: 0 for m in fiscal_month_map.values()},
                }

            result[key][month] = row["total"]

        elif filters.get("person_type") == "Sales Person":
            key = (row["employee_id"], row["sales_person_name"])
            if key not in result:
                result[key] = {
                    "employee_id": row["employee_id"],
                    "sales_person_name": row["sales_person_name"],
                    "company": row.get("company", "Unknown"),
                    **{m: 0 for m in fiscal_month_map.values()},
                }
            result[key][month] = row["total"]

        elif filters.get("person_type") == "Driver":
            key = (row["employee_id"], row["driver_name"])
            if key not in result:
                result[key] = {
                    "employee_id": row["employee_id"],
                    "sales_person_name": row["driver_name"],
                    "company": row.get("company", "Unknown"),
                    **{m: 0 for m in fiscal_month_map.values()},
                }
            result[key][month] = row["total"]

        else:  # Driver
            key = row["party"]
            if key not in result:
                result[key] = {
                    "party": key,
                    "company": row.get("company", "Unknown"),
                    **{m: 0 for m in fiscal_month_map.values()},
                }
            result[key][month] = row["total"]

    return list(result.values())


def get_current_fiscal_year_range():
    today = datetime.today().date()
    print(today)

    fiscal_year = frappe.get_value(
        "Fiscal Year",
        filters={"year_start_date": ["<=", today], "year_end_date": [">=", today]},
        fieldname=["year_start_date", "year_end_date"],
        as_dict=True,
    )

    if not fiscal_year:
        frappe.throw("No Fiscal Year found for today")

    return fiscal_year.year_start_date, fiscal_year.year_end_date
