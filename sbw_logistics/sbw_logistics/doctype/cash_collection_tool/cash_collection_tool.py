# Copyright (c) 2025, Sanskar Technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import nowdate

class CashCollectionTool(Document):
    @frappe.whitelist()
    def get_employee_id(self):
        user = frappe.session.user  
        employee = frappe.get_value("Employee", {"user_id": user}, ["name","designation"])
        if employee:
            return {
                "employee_id": employee[0],
                "designation": employee[1]
            }
        return None


@frappe.whitelist()
def get_cash_collections(from_employee):
    employee_mail = frappe.db.get_value("Employee", from_employee, "user_id")
    cash_collections = frappe.get_all(
        "Cash Collection",
        filters={"receiver": employee_mail,"settled":""},
        fields=[
             
            "receiver",
            "name",
            "posting_date",
            "mode_of_collection",
            "amount",
            "grand_total",
            "settled"
        ],
        limit_page_length=100
    )

    return cash_collections



@frappe.whitelist()
def update_multiple_cash_collections(updates):
    import json
    try:
        updates = json.loads(updates)
        print("\n\n\n\n\n\n\n",updates)  # Convert JSON string to Python list
        for update in updates:
            name = update.get("name")
            settled = int(update.get("settled", 0))
            # partially_settled = int(update.get("partially_settled", 0))

            doc = frappe.get_doc("Cash Collection", name)
            doc.settled = settled
            # doc.partially_settled = partially_settled
            doc.save(ignore_permissions=True)

        frappe.db.commit()
        return "success"
    except Exception as e:
        frappe.log_error(f"Error updating multiple Cash Collections: {e}")
        return "error"



@frappe.whitelist()
def verify_otp(otp, employee):
    if employee:
        employee_email=frappe.db.get_value("Employee", employee, "user_id")
    contact_name = frappe.db.get_value(
            "Contact",
            {
                "user": employee_email
            },
            "name"
        )
    if contact_name:
        mobile_no = frappe.db.get_value(
            "Contact Phone",
            {
                "parent": contact_name,
                "parentfield": "phone_nos",
                "is_primary_mobile_no": 1,
            },
            "phone",
        )
    exists = frappe.db.exists(
        "Login with OTP",
        {
            "otp": int(otp),
            "mobile_no": mobile_no,
            
        },
    )

    if exists:
        return "success"
    else:
        return "failure"
    
@frappe.whitelist()
def create_cash_collection(advance_amount, employee, doctype, name):
    frappe.enqueue("sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.process_cash_collection",
            advance_amount=advance_amount, employee=employee, doctype=doctype, name=name)
    return "success"


frappe.publish_realtime('custom_event', {'message': 'Hello from server!'})



@frappe.whitelist()
def update_employees_data(name, updated_html):
    doc = frappe.get_doc("Cash Collection Tool", name)
    doc.employees_data = updated_html
    doc.save()
    doc.submit()
    frappe.db.commit()
    return "success"


def process_cash_collection(advance_amount, employee, doctype, name):
    party = frappe.db.get_value("Sales Person", {"employee": employee}, "name")
    print("\n\n\n\n\n\n\ntest",party)

    if not party:
        frappe.throw(f"No Sales Person found for employee: {employee}")
    
    try:
        advance_entry = frappe.new_doc("Cash Collection")
        advance_entry.update(
            {
                "reference_doctype": doctype,
                "reference_docname": name,
                "party_type": "Sales Person",
                "party": party,
                "mode_of_collection": "Cash",
                "amount": advance_amount,
                "otp_verified": 1,
            }
        )
        
        advance_entry.insert()
        frappe.db.commit()
        advance_entry.submit()
        advance_entry.db_set("submitted_on", nowdate(), update_modified=False)

        frappe.logger().info(f"New Cash Collection created and submitted for {name}.")
    except Exception as e:
        frappe.logger().error(f"Error creating Cash Collection: {str(e)}")
        frappe.throw(f"An error occurred: {str(e)}")


@frappe.whitelist()
def create_entry_paid_cashdata(updates):
    import json
    import frappe

    updates = json.loads(updates)

    for update in updates:
        receiver = update.get("receiver")
        if receiver:
            empid = frappe.db.get_value("Employee", {"user_id": receiver}, "name")
            if not empid:
                frappe.throw(f"Employee '{receiver}' not found.")

            salesperson_name = frappe.db.get_value("Sales Person", {"employee": empid}, "name")
            if not salesperson_name:
                frappe.throw(f"No Sales Person linked to Employee '{receiver}'.")

            advance_amount = float(update.get("advance_amount", 0))
            pay_amount = float(update.get("pay_amount", 0))
            due_advance_amount = advance_amount - pay_amount
            doc = frappe.get_doc({
                "doctype": "Cash Collection",
                "party_type": "Sales Person",
                "collection_type": "Internal Transfer",
                "party": salesperson_name,
                "posting_date": update.get("posting_date"),
                "mode_of_collection": update.get("mode_of_payment"),
                "advance_amount": advance_amount,
                "grand_total": advance_amount,
                "settled": int(update.get("settled", 0)),
                "reference_doctype": "Cash Collection Tool",
                "reference_docname": update.get("name"),
                "from_doctype": "Cash Collection",
                "docname": update.get("docname"),
                "otp_verified": 1,
                "amount": pay_amount,
                "outstanding_amount":  due_advance_amount,
            })

            doc.insert(ignore_permissions=True)
            doc.submit()
            frappe.db.commit()

    return "Success"



    