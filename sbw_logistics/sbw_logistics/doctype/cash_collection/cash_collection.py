# Copyright (c) 2024, Sanskar Technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, nowdate, getdate, now, today



class CashCollection(Document):
    def on_submit(self):
        frappe.enqueue("sbw_logistics.sbw_logistics.doctype.cash_collection.cash_collection.update_cash_collected",
        queue='default',
        timeout=100,
        is_async=True,
        receiver=self.receiver,
        party_type=self.party_type,
        party=self.party
    )
        
        # """Update Sales Order's custom_advance_amount based on all related Cash Collection records."""
        # if not self.reference_docname:
        #     return  
        
        # total_advance_amount = frappe.db.sql("""
        #     SELECT SUM(amount) 
        #     FROM `tabCash Collection` 
        #     WHERE reference_docname = %s 
        #     AND docstatus = 1
        # """, (self.reference_docname), as_list=True)[0][0] or 0
        
        # if self.reference_doctype == "Sales Order":
        #     sales_order = frappe.get_doc("Sales Order", self.reference_docname)
        #     sales_order.custom_advance_amount = total_advance_amount
        #     sales_order.save(ignore_permissions=True)
        # elif self.reference_doctype == "Delivery Note":
        #     delivery_note = frappe.get_doc("Delivery Note", self.reference_docname)
        #     total_amount = delivery_note.custom_advance_amount + float(self.amount)
        #     delivery_note.custom_advance_amount = total_amount
        #     delivery_note.save()


        #     new_cash_collected = self.amount
        #     employee = frappe.get_value ("Sales Person", {"name": delivery_note.custom_sales_person}, "employee")
            
        #     employee_data = frappe.get_doc("Employee", employee)
        #     updated_credit = employee_data.custom_credit_limit + float(new_cash_collected)


        #     create_credit_limit_entry(
        #             employee_data.name,
        #             self.reference_docname,
        #             self.party,
        #             entry_type="Adjusted",
        #             returned_credit=new_cash_collected,
        #         )

        #     frappe.db.set_value(
        #         "Employee", employee_data.name, "custom_credit_limit", updated_credit
        #     )
        # update_cash_collected(self.receiver,self.party_type,self.party)
        

# def update_cash_collected(receiver):
#     employee_id = frappe.get_value("Employee", {"user_id": receiver})
#     if not employee_id:
#         return
#     if employee_id:
#         sales_person=frappe.db.get_value("Sales Person",{"employee":employee_id},"name")
#     total_received = frappe.db.sql("""
#         SELECT SUM(amount)
#         FROM `tabCash Collection`
#         WHERE receiver = %s AND collection_type = 'Received' AND docstatus = 1
#     """, receiver)[0][0] or 0

    # total_transferred = frappe.db.sql("""
    #     SELECT SUM(amount)
    #     FROM `tabCash Collection`
    #     WHERE collection_type = 'Internal Transfer'
    #     AND party = %s AND docstatus = 1
    # """, sales_person)[0][0] or 0

    # print("\n\n\nTotal Received:", total_received)
    # print("Total Transferred:", total_transferred)

#     total_cash_collected = total_received - total_transferred

    # print("Total Cash Collected:", total_cash_collected)

#     frappe.db.set_value("Employee", employee_id, "custom_cash_colleted", total_cash_collected)

# def update_cash_collected(receiver, party_type, party):
#     sender_emp_id = frappe.get_value("Employee", {"user_id": receiver})
    
#     if not sender_emp_id:
#         return

#     if party_type == "Sales Person":
#         receiver_emp_id = frappe.db.get_value("Sales Person", {"name": party}, "employee")
#         user_email=frappe.db.get_value("Employee",{"name":x},"user_id")
#     elif party_type == "Driver":
#         receiver_emp_id = frappe.db.get_value("Driver", {"name": party}, "employee")
#         x=frappe.db.get_value("Employee",{"name":receiver_emp_id},"user_id")

#     else:
#         receiver_emp_id = None

#     total_received = frappe.db.sql("""
#         SELECT SUM(amount)
#         FROM `tabCash Collection`
#         WHERE receiver = %s AND collection_type = 'Received' AND docstatus = 1 AND settled = 0
#     """, receiver)[0][0] or 0

#     total_transferred = frappe.db.sql("""
#         SELECT SUM(amount)
#         FROM `tabCash Collection`
#         WHERE collection_type = 'Received' AND receiver = %s AND docstatus = 1 AND settled = 1
#     """, receiver)[0][0] or 0
#     net_cash_sender = total_received - total_transferred
#     frappe.db.set_value("Employee", sender_emp_id, "custom_cash_colleted", net_cash_sender)

#     if receiver_emp_id:
#         total_received_from_transfers = frappe.db.sql("""
#             SELECT SUM(amount)
#             FROM `tabCash Collection`
#             WHERE collection_type = 'Internal Transfer' AND receiver = %s AND docstatus = 1 AND settled = 1
#         """, party)[0][0] or 0

#         direct_received = frappe.db.sql("""
#             SELECT SUM(amount)
#             FROM `tabCash Collection`
#             WHERE receiver = %s AND collection_type = 'Received' AND docstatus = 1 AND settled = 0
#         """, party)[0][0] or 0

#         net_cash_receiver = direct_received + total_received_from_transfers
#         frappe.db.set_value("Employee", receiver_emp_id, "custom_cash_colleted", net_cash_receiver)

def update_cash_collected(receiver, party_type, party):
    sender_emp_id = frappe.get_value("Employee", {"user_id": receiver})
    
    if not sender_emp_id:
        return

    receiver_emp_id = None
    receiver_user_email = None

    if party_type == "Sales Person":
        receiver_emp_id = frappe.db.get_value("Sales Person", {"name": party}, "employee")
        if receiver_emp_id:
            receiver_user_email = frappe.db.get_value("Employee", {"name": receiver_emp_id}, "user_id")

    elif party_type == "Driver":
        receiver_emp_id = frappe.db.get_value("Driver", {"name": party}, "employee")
        if receiver_emp_id:
            receiver_user_email = frappe.db.get_value("Employee", {"name": receiver_emp_id}, "user_id")

    # Calculate total received cash for the sender (current receiver argument)
    total_received = frappe.db.sql("""
        SELECT SUM(amount)
        FROM `tabCash Collection`
        WHERE receiver = %s AND collection_type = 'Received' AND docstatus = 1 AND settled = 0
    """, receiver)[0][0] or 0
    print("\n\n\n\ntota",total_received)

    frappe.db.set_value("Employee", sender_emp_id, "custom_cash_colleted", total_received)

    # Update receiver's collected cash if applicable
    if receiver_emp_id and receiver_user_email:
        print("\n\n\n\n\n\n\n\n",receiver_user_email)

        total_received_from_transfers = frappe.db.sql("""
            SELECT SUM(amount)
            FROM `tabCash Collection`
            WHERE collection_type = 'Received'
                AND receiver = %s
                AND docstatus = 1
                AND settled = 0
        """, receiver_user_email)[0][0] or 0

        frappe.db.set_value("Employee", receiver_emp_id, "custom_cash_colleted", total_received_from_transfers)




# def create_credit_limit_entry(
#     employee_data, delivery_name, customername, entry_type, returned_credit=0
# ):
#     """Create an entry in Credit Limit Entry Doctype for credit tracking."""

#     remaining_credit = frappe.db.get_value(
#         "Employee", employee_data, "custom_credit_limit"
#     )

#     entry = frappe.get_doc(
#         {
#             "doctype": "Credit limit Entry",
#             "reference_doctype": "Delivery Note",
#             "reference_docname": delivery_name,
#             "customer": customername,
#             "employee": employee_data,
#             "type": entry_type,
#             "remaining_credit": remaining_credit,
#             "returned_credit": returned_credit,
#             "entry_date": nowdate(),
#         }
#     )
#     entry.insert(ignore_permissions=True)
#     frappe.db.commit()

        
     



#     def after_insert(self):
#         self.totalAdvanceAmount()

#     def on_update(self):
#         self.totalAdvanceAmount()
    

#     def totalAdvanceAmount(self):
#         total_amount = 0
#         for data in self.advance_entry_history:
#             total_amount += int(data.amount)
#         self.db_set("advance_amount", total_amount)
#         if self.receiver:
#             credit_limit = frappe.get_doc("Credit Limit", {"reference_name": self.receiver})
#             if credit_limit:
#                 credit_limit.used_limit = total_amount
#                 credit_limit.save()
#     @frappe.whitelist()
#     def shareAmount(self):
#         user = frappe.session.user
#         user_roles = frappe.get_roles(user)
#         employee=frappe.get_doc("Employee", {"user_id":"deep@gmail.com"})
#         new_cash_collection = frappe.new_doc("Cash Collection")
#         new_cash_collection.reference_name = self.name 
#         new_cash_collection.link_doctype = "Cash Collection" 
#         new_cash_collection.payment_type = "Internal Transfer"
#         new_cash_collection.advance_entry_history = self.advance_entry_history
#         new_cash_collection.paid_persondoc = self.paid_to
#         new_cash_collection.paid_from = self.receiver
#         if is_user_assigned_to_driver(user):
#             new_cash_collection.cash_receiver_doc="Driver"
#             new_cash_collection.cash_receiver_person=employee.name
#         elif is_user_assigned_to_sales_order(user,employee):
#             new_cash_collection.cash_receiver_doc="Sales Person"
#             sales_person=frappe.get_doc("Sales Person",{"employee":employee.name})
#             new_cash_collection.cash_receiver_person=sales_person
#             new_cash_collection.employee_id=sales_person

#         else:
#             pass
        
#         new_cash_collection.insert(ignore_permissions=True)
        
#         return new_cash_collection.name



# def is_user_assigned_to_driver(user):
#     pass
#     # driver_doc = frappe.get_all("Driver", filters={"user": user}, fields=["name"])
#     # return bool(driver_doc)

# def is_user_assigned_to_sales_order(user,employee):
#     # Check if the user is linked to any Sales Order (modify according to your specific logic)
#     sales_order_doc = frappe.get_all("Sales Person", filters={"employee": employee}, fields=["name"])
#     return bool(sales_order_doc)



        