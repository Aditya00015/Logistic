import frappe
from erpnext.accounts.doctype.pricing_rule.pricing_rule import PricingRule

class customPricingRule(PricingRule):
    def validate(self):
        pricing_rule_docs = frappe.get_list(
            "Pricing Rule", 
            filters={"price_or_product_discount": "Product"},
            fields=["name"]
        )
        for doc in pricing_rule_docs:
            detailed_record = frappe.get_doc("Pricing Rule", doc.get("name"))
            if detailed_record.name == self.name:
                continue
            for self_item in self.get("items", []):
                for existing_item in detailed_record.get("items", []):
                    if self_item.item_code == existing_item.item_code:
                        self.coupon_code_based = 1
                        detailed_record.coupon_code_based = 1
                        detailed_record.flags.ignore_validate = True  
                        detailed_record.save()
                        frappe.msgprint(
                            f"Matching item code '{self_item.item_code}' found in Pricing Rule '{detailed_record.name}'."
                        )
        super().validate()
