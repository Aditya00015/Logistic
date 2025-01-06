import frappe, requests
from datetime import datetime, timedelta
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder
from erpnext.accounts.party import get_party_details


class customSalesOrder(SalesOrder):

    @frappe.whitelist()
    def updateAdvanceHistory(self):
        existing_payment_entries = frappe.get_list(
            "Cash Collection", filters={"reference_name": self.name}, fields=["*"]
        )
        # if existing_payment_entries:
        #     self.custom_advance_payment_entry = []
        #     for entry in existing_payment_entries:
        #         row = self.append("custom_advance_payment_entry", {})
        #         row.sales_person = entry.get("sales_person")
        #         row.advance_entry = entry.get("name")
        #         row.amount = entry.get("advance_amount")
        # else:
        #     pass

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
                "warehouse_type": ["in", ["Transit", "Manufacturing"]],
            }
        if self.company:
            response["filters"]["company"] = self.company

        return response if response["filters"] else None

    def validate(self):
        customerGroup = get_party_details(self.customer).get("customer_group")
        if not self.shipping_address_name:
            frappe.throw("Shipping address is not specified.")
        customerCoords = f"{frappe.db.get_value('Customer', {'name': self.customer}, 'custom_latitude')},{frappe.db.get_value('Customer', {'name': self.customer}, 'custom_longitude')}"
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
                    if warehouse["warehouse"] in valid_warehouses
                    and warehouse["actual_qty"] >= item.get("qty")
                }
            if item_warehouses_map:
                common_warehouses = list(
                    set.intersection(*item_warehouses_map.values())
                )
                if common_warehouses:
                    finalWarehousedata = [
                        {
                            "warehouse_name": data,
                            "custom_latitude": frappe.db.get_value(
                                "Warehouse", {"name": data}, "custom_latitude"
                            )
                            or 0,
                            "custom_longitude": frappe.db.get_value(
                                "Warehouse", {"name": data}, "custom_longitude"
                            )
                            or 0,
                        }
                        for data in common_warehouses
                    ]
                    self.set_warehouse = nearestWarehouse(
                        warehouses=finalWarehousedata, origins=customerCoords
                    )
                else:
                    self.set_warehouse = None
                    frappe.throw(
                        "No warehouse in the customer's city has the required items."
                    )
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
        frappe.msgprint("Error while fetching nearest warehouse.")
    return nearest_warehouse


# Create Cash Collection
@frappe.whitelist()
def create_advance_entry(
    doctype=None,
    name=None,
    sales_person=None,
    grand_total=None,
    customer=None,
    mode_of_payment=None,
    advance_amount=None,
    customer_name = None,
):
   
    if int(advance_amount) > int(grand_total):
        frappe.throw("Advance amount cannot be greater than grand total.")
    process_advance_entry(
        doctype=doctype,
        name=name,
        sales_person=sales_person,
        grand_total=grand_total,
        customer=customer,
        mode_of_payment=mode_of_payment,
        advance_amount=advance_amount,
        customer_name = customer_name,      
    )
   
def process_advance_entry(
    doctype, name, sales_person, grand_total, customer, mode_of_payment, advance_amount,customer_name
):
    existing_advance_entries = frappe.get_list(
        "Cash Collection",
        filters={"link_doctype": doctype, "reference_name": name},
        fields=["name"],
    )
    if existing_advance_entries:
        advance_entry = frappe.get_doc(
            "Cash Collection", existing_advance_entries[0].get("name")
        )
        if advance_entry.get("advance_entry_history"):
            advance_entry.advance_amount += int(advance_amount)
            advance_entry.append(
                "advance_entry_history",
                {
                    "reference_doctype": doctype,
                    "reference_name": name,
                    "mode_of_payment": mode_of_payment,
                    "transaction_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "amount": int(advance_amount) ,
                    
                },
            )
            try:
                advance_entry.save()
                frappe.logger().info(f"Cash Collection updated for {name}.")
            except Exception as e:
                frappe.logger().error(f"Error updating Cash Collection: {str(e)}")
                frappe.throw(f"An error occurred: {str(e)}")
            return
    # Else part
    sales_person_doc=frappe.get_doc("Sales Person",sales_person)
    advance_entry = frappe.new_doc("Cash Collection")
    advance_entry.update(
        {
            "link_doctype": doctype,
            "reference_name": name,
            "grand_total": grand_total,
            "advance_amount": advance_amount,
            "party_type": "Customer",
            "party":customer,
            "customer_name":customer_name,
            "party_name":customer_name,
            "paid_to":"Sales Person",
            "receiver":sales_person,
            "employee_id":sales_person_doc.employee
        }
    )
    advance_entry.append(
        "advance_entry_history",
        {
            "reference_doctype": doctype,
            "reference_name": name,
            "mode_of_payment": mode_of_payment,
            "transaction_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "amount": advance_amount,
        },
    )
    try:
        advance_entry.insert()
        frappe.logger().info(f"Cash Collection created for {name}.")
    except Exception as e:
        frappe.logger().error(f"Error creating Cash Collection: {str(e)}")
        frappe.throw(f"An error occurred: {str(e)}")



# To fetch the previous aggregated Advance Amount
@frappe.whitelist()
def get_advance_details(name):
    cash_collections = frappe.get_list("Cash Collection", fields=["name", "reference_name"])
    matching_collection = next(
        (collection for collection in cash_collections if collection.get("reference_name") == name),
        None
    )
    if matching_collection:
        advance_collection = frappe.get_doc("Cash Collection", matching_collection["name"])
        return advance_collection.advance_amount
    else:
        return 0


