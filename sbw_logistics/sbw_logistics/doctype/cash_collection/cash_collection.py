# Copyright (c) 2024, Sanskar Technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document



class CashCollection(Document):
    pass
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



        