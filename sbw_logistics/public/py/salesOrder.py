import frappe, requests
from datetime import datetime, timedelta
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder
from erpnext.accounts.party import get_party_details


class customSalesOrder(SalesOrder):

    def on_submit(self):
        self.custom_submission_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hoursUntilDelivery = (
            frappe.db.get_single_value("Logistics Settings", "hours_until_delivery")
            or 0
        )
        if hoursUntilDelivery > 0:
            deliveryTime = datetime.now() + timedelta(hours=hoursUntilDelivery)
            self.custom_probable_delivery = deliveryTime.strftime("%Y-%m-%d %H:%M:%S")
            self.db_set("custom_probable_delivery", self.custom_probable_delivery)
        else:
            pass
        self.db_set("custom_submission_date", self.custom_submission_date)
        super().on_submit()

    @frappe.whitelist()
    def customerBasedWarehouse(self):
        response = {"filters": {}}
        customerGroup = get_party_details(self.customer).get("customer_group")
        if customerGroup is None:
            frappe.throw(f"{self.customer} doesn`t belong to any customer group!")

        if customerGroup in ["Super Stockist", "C & F Agent"]:
            response["filters"] = {
                "warehouse_type": ["not in", ["Transit", "Manufacturing"]],
            }
        if self.company:
            response["filters"]["company"] = self.company

        return response if response["filters"] else None

    def validate(self):
        customerGroup = get_party_details(self.customer).get("customer_group")
        if not self.shipping_address_name:
            frappe.throw("Shipping address is not specified.")
        customerCoords = f"{frappe.db.get_value('Customer', {'customer_name': self.customer}, 'custom_latitude')},{frappe.db.get_value('Customer', {'customer_name': self.customer}, 'custom_longitude')}"
        customerCity = frappe.get_doc("Address", self.shipping_address_name).get("city")
        warehouses = frappe.get_list(
            "Warehouse",
            filters={
                "warehouse_type": ["not in", ["Transit", "Manufacturing"]],
                "company": self.company,
                "city": customerCity,
            },
            fields=["name"],
        )
        valid_warehouses = {w["name"] for w in warehouses}
        item_warehouses_map = {}
        if customerGroup == "Retailer":
            for item in self.items:
                linked_warehouses = frappe.get_list(
                    "Bin",
                    filters={"item_code": item.item_code},
                    fields=["warehouse", "actual_qty"],
                )
                item_warehouses_map[item.item_code] = {
                    warehouse["warehouse"]
                    for warehouse in linked_warehouses
                    if warehouse["warehouse"] in valid_warehouses and warehouse["actual_qty"] >= item.get("qty")
                }
            if item_warehouses_map:
                common_warehouses = list(set.intersection(*item_warehouses_map.values()))
                if common_warehouses:
                    finalWarehousedata = [
                        {
                            "warehouse_name": data,
                            "custom_latitude": frappe.db.get_value("Warehouse", {"name": data}, "custom_latitude") or 0,
                            "custom_longitude": frappe.db.get_value("Warehouse", {"name": data}, "custom_longitude") or 0,
                        }
                        for data in common_warehouses
                    ]
                    self.set_warehouse = nearestWarehouse(warehouses=finalWarehousedata, origins=customerCoords)
                else:
                    self.set_warehouse = None
                    frappe.throw("No warehouse in the customer's city has the required items.")
        else:
            pass

        

# Helper Function
def nearestWarehouse(warehouses, origins):
    shortest_distance = float("inf")
    nearest_warehouse = None
    destinations = []
    warehouse_names = []
    API_URL = "https://api.olamaps.io/routing/v1/distanceMatrix"
    API_KEY = "dCTUhl5XhWrN4qSNA24vwJpuXLQutlQs0BFR73kQ"
    for data in warehouses:
        latitude = data.get("custom_latitude")
        longitude = data.get("custom_longitude")
        warehouse_name = data.get("warehouse_name")
        if latitude and longitude:
            destinations.append(f"{latitude},{longitude}")
            warehouse_names.append(warehouse_name)
    if not destinations:
        return None  
    formatted_destinations = "|".join(destinations)
    Params = {
        "origins": origins,
        "destinations": formatted_destinations,
        "api_key": API_KEY,
    }
    try:
        apiResponse = requests.get(url=API_URL, params=Params).json()
        if apiResponse.get("status") == "BAD_REQUEST":
            frappe.throw(f"{apiResponse.get('reason')}")
        rows = apiResponse.get("rows", [])
        if not rows or not rows[0].get("elements"):
            frappe.throw("Invalid response from distance matrix API.")
        responseData = rows[0]["elements"]
        for i, data in enumerate(responseData):
            distance = data.get("distance")
            if distance and distance < shortest_distance:
                shortest_distance = distance
                nearest_warehouse = warehouse_names[i]
    except Exception as e:
        frappe.log_error(f"API Error: {str(e)}", "Nearest Warehouse Error")
        frappe.throw("Error while fetching nearest warehouse.")
    return nearest_warehouse

