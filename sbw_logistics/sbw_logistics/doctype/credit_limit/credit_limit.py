# Copyright (c) 2024, Sanskar Technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CreditLimit(Document):
    def after_insert(self):
        self.totalRemaininglimt()

    def on_update(self):
        self.totalRemaininglimt()

    def totalRemaininglimt(self):
        used_limit = int(self.used_limit) if self.used_limit else 0
        
        difference = int(self.credit_limit) - used_limit
        
        self.db_set("remaining_limit", difference)
        
        # frappe.msgprint(f"Remaining Limit: {difference}")



		# pass
