import frappe
from frappe.model.document import Document

class SalesOrderDeliverTrip(Document):
    def after_insert(self):
        self.create_material_request()

    def create_material_request(self):
        try:
            material_request = frappe.get_doc({
                "doctype": "Material Request",
                "material_request_type": "Material Transfer", 
                "schedule_date": frappe.utils.nowdate(), 
                "items": self.get_material_request_items()  
            })

            material_request.insert()
            material_request.submit()
            frappe.msgprint("Material Request created successfully: " + material_request.name)
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Material Request Creation Failed")
            frappe.throw(f"Failed to create Material Request: {str(e)}")

    def get_material_request_items(self):
        items = []
        if self.items: 
            for row in self.items:
                items.append({
                    "item_code": row.item_code,
                    "qty": row.qty, 
                    "schedule_date": frappe.utils.nowdate(),
                    "warehouse": row.source_warehouse 
                })
        return items
