# Copyright (c) 2024, Sanskar Technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CashCollection(Document):
    def after_insert(self):
        self.totalAdvanceAmount()

    def on_update(self):
        self.totalAdvanceAmount()

    def totalAdvanceAmount(self):
        total_amount = 0
        for data in self.advance_entry_history:
            total_amount += int(data.amount)
        self.db_set("advance_amount", total_amount)
        if self.sales_person:
            credit_limit = frappe.get_doc("Credit Limit", {"reference_name": self.sales_person})
            if credit_limit:
                credit_limit.used_limit = total_amount
                credit_limit.save()
