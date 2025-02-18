# Copyright (c) 2024, Sanskar Technolab and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class LogisticsSettings(Document):
    def validate(self):
        if self.auto_customer_groups and self.manufacturing_customer_groups:
            for auto_group in self.auto_customer_groups:
                auto_customer_group = auto_group.get("customer_group")

                for manufacturing_group in self.manufacturing_customer_groups:
                    manufacturing_custom_group = manufacturing_group.get(
                        "customer_group"
                    )

                    if auto_customer_group == manufacturing_custom_group:
                        frappe.throw(
                            _(
                                "Customer group '{0}' is present in both Auto Customer Groups and Manufacturing Customer Groups. Please remove duplicates."
                            ).format(auto_customer_group)
                        )
        else:
            pass
