import frappe, requests
from datetime import datetime, timedelta
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc


class OrderDeliveryTrip(Document):
    def on_update(self):
        self.departure_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db_set("departure_time", self.departure_time)
        self.create_material_request()
        self.create_delivery_notes_per_customer()

    def create_material_request(self):
        try:
            material_request = frappe.get_doc(
                {
                    "doctype": "Stock Entry",
                    "stock_entry_type": "Material Transfer",
                    "posting_date": frappe.utils.nowdate(),
                    "items": self.get_material_request_items(),
                }
            )

            material_request.insert()
            material_request.submit()

            print(f"Material Request '{material_request.name}' created successfully.")
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Material Request Creation Failed")
            frappe.throw(f"Failed to create Material Request: {str(e)}")

    def create_delivery_notes_per_customer(self):
        try:
            items_by_customer = self.group_items_by_customer()
            for customer, items in items_by_customer.items():
                delivery_note = frappe.get_doc(
                    {
                        "doctype": "Delivery Note",
                        "customer": customer,
                        "posting_date": frappe.utils.nowdate(),
                        "items": items,
                        "vehicle": self.vehicle,
                    }
                )

                delivery_note.insert()
                # delivery_note.submit()

                frappe.msgprint(
                    f"Delivery Note '{delivery_note.name}' created for customer '{customer}' successfully."
                )
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Delivery Note Creation Failed")
            frappe.throw(f"Failed to create Delivery Notes: {str(e)}")

    def group_items_by_customer(self):
        items_by_customer = {}
        if self.delivery_order:
            for row in self.delivery_order:
                sales_order_doc = frappe.get_doc("Sales Order", row.sales_order)
                customer = sales_order_doc.customer

                if customer not in items_by_customer:
                    items_by_customer[customer] = []

                for item_row in sales_order_doc.items:
                    items_by_customer[customer].append(
                        {
                            "item_code": item_row.item_code,
                            "qty": item_row.qty,
                            "warehouse": item_row.warehouse,
                            "rate": item_row.rate,
                            "sales_order": row.sales_order,
                            "warehouse": f"{self.vehicle} - SPOSPL",
                        }
                    )
        return items_by_customer

    def get_material_request_items(self):
        items = []
        if self.delivery_order:
            for row in self.delivery_order:
                sales_order_doc = frappe.get_doc("Sales Order", row.sales_order)
                for item_row in sales_order_doc.items:
                    items.append(
                        {
                            "item_code": item_row.item_code,
                            "qty": item_row.qty,
                            "schedule_date": frappe.utils.nowdate(),
                            "s_warehouse": item_row.warehouse,
                            "t_warehouse": f"{self.vehicle} - SPOSPL",
                            "against_sales_order": row.sales_order,
                        }
                    )
        return items

    def validate(self):
        graceWeight = frappe.db.get_single_value(
            "Logistics Settings", "grace_vehicle_capacity"
        )
        vehicle_capacity = self.vehicle_capacity
        total_net_capacity = graceWeight + vehicle_capacity
        total_distance = 0
        for items in self.delivery_order:
            total_distance += items.get("distance")
            aggregated_net_capacity = 0
            aggregated_net_capacity += items.get("item_weight")
            if aggregated_net_capacity > total_net_capacity:
                frappe.throw(
                    f"Net Weight exceeds the vehicle capacity. Please recheck the item weights."
                )
            else:
                pass
        self.total_estimated_distance = total_distance


@frappe.whitelist()
def fetch_sales_order(source_name, target_doc=None, kwargs=None):
    def update_stop_details(source_doc, target_doc, source_parent):
        warehouseCoords = f"{frappe.db.get_value('Warehouse', {'name': source_parent.set_warehouse}, 'custom_latitude') or 0}, {frappe.db.get_value('Warehouse', {'name': source_parent.set_warehouse}, 'custom_longitude') or 0}"
        customerCoords = f"{frappe.db.get_value('Customer', {'customer_name': source_parent.customer}, 'custom_latitude') or 0}, {frappe.db.get_value('Customer', {'customer_name': source_parent.customer}, 'custom_longitude') or 0}"
        
        target_doc.sales_order = source_name
        target_doc.customer = source_parent.customer
        target_doc.address = source_parent.shipping_address_name
        target_doc.customer_address = source_parent.shipping_address
        target_doc.contact = source_parent.contact_person
        target_doc.customer_contact = source_parent.contact_display
        target_doc.grand_total = source_parent.grand_total
        target_doc.item_weight = source_parent.total_net_weight
        target_doc.lng = (
            frappe.db.get_value(
                "Customer", {"customer_name": source_parent.customer}, "custom_longitude"
            )
            or 0
        )
        target_doc.lat = (
            frappe.db.get_value(
                "Customer", {"customer_name": source_parent.customer}, "custom_latitude"
            )
            or 0
        )
        target_doc.distance = fetchDistance(
            origin=warehouseCoords, destination=customerCoords
        )
        # Correctly handle delivery_notes
        if source_parent.name not in delivery_notes:
            delivery_notes.append(source_parent.name)

    delivery_notes = []
    doclist = get_mapped_doc(
        "Sales Order",
        source_name,
        {
            "Sales Order": {
                "doctype": "Order Delivery Trip",
                "validation": {"docstatus": ["=", 1]},
            },
            "Sales Order Item": {
                "doctype": "Delivery Order",
                "field_map": {"parent": "delivery_order"},
                "condition": lambda item: item.parent not in delivery_notes,
                "postprocess": update_stop_details,
            },
        },
        target_doc,
    )
    return doclist



# fetch distance between lat , lng
def fetchDistance(origin, destination):
    API_URL = "https://api.olamaps.io/routing/v1/distanceMatrix"
    API_KEY = "dCTUhl5XhWrN4qSNA24vwJpuXLQutlQs0BFR73kQ"
    Params = {
        "origins": origin,
        "destinations": destination,
        "api_key": API_KEY,
    }
    apiResponse = requests.get(url=API_URL, params=Params).json()
    if apiResponse.get("status") == "BAD_REQUEST":
        return frappe.throw(f"{apiResponse.get('reason')}")
    responseData = apiResponse.get("rows")[0].get("elements")[0].get("distance")
    return responseData
