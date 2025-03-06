import frappe, requests
from datetime import datetime, timedelta
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder
from erpnext.accounts.party import get_party_details
from padmavati_crm.controllers.olaCreds import olaCreds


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

    def validate(self):
        customerGroup = get_party_details(self.customer).get("customer_group")
        warehouseFields = frappe.get_meta("Warehouse").get("fields")
        warehouseField = None
        customerFieldValue = None
        logisticSettings = frappe.get_doc("Logistics Settings")
        nearestWarehouseCriteria = logisticSettings.get(
            "based_on_this_nearest_warehouse_will_be_allocated"
        )
        checkStock = logisticSettings.get("check_stock_before_auto_assigning_warehouse")
        autoCustomerGroups = []
        manufacturingCustomerGroups = []
        for fields in warehouseFields:
            if fields.get("label") == nearestWarehouseCriteria:
                warehouseField = fields.get("fieldname")
        if logisticSettings.auto_customer_groups:
            for groups in logisticSettings.auto_customer_groups:
                autoCustomerGroups.append(groups.get("customer_group"))
        if logisticSettings.manufacturing_customer_groups:
            for groups in logisticSettings.manufacturing_customer_groups:
                manufacturingCustomerGroups.append(groups.get("customer_group"))
        if not self.shipping_address_name:
            frappe.throw("Shipping address is not specified.")
        address_data = frappe.db.get_value(
            "Address",
            {"name": self.shipping_address_name},
            ["custom_latitude", "custom_longitude"],
            as_dict=True,
        )
        if address_data:
            customerCoords = (
                f"{address_data['custom_latitude']},{address_data['custom_longitude']}"
            )
        else:
            frappe.throw("Invalid customer coordinates.")
        if customerCoords == "0,0":
            frappe.throw("Invalid customer coordinates.")
        if warehouseField:
            customerFieldValue = frappe.get_list(
                "Address",
                filters={"name": self.shipping_address_name},
                fields=[warehouseField],
            )
        if warehouseField and customerFieldValue:
            filters = {
                "warehouse_type": ["not in", ["Transit", "Manufacturing"]],
                "company": self.company,
            }
            filters[warehouseField] = customerFieldValue[0][warehouseField]
            warehouses = frappe.get_list(
                "Warehouse",
                filters=filters,
                fields=["name"],
            )
        else:
            warehouses = frappe.get_list(
                "Warehouse",
                filters={
                    "warehouse_type": ["not in", ["Transit", "Manufacturing"]],
                    "company": self.company,
                },
                fields=["name"],
            )
        valid_warehouses = {w["name"] for w in warehouses}
        item_warehouses_map = {}
        if customerGroup in autoCustomerGroups and checkStock:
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
                    if self.set_warehouse is None:
                        frappe.msgprint(
                            "No warehouse in the customer's city has the required items."
                        )
        elif customerGroup in autoCustomerGroups:
            for item in self.items:
                linked_warehouses = frappe.get_list(
                    "Bin",
                    filters={"item_code": item.item_code},
                    fields=["warehouse"],
                )
                item_warehouses_map[item.item_code] = {
                    warehouse["warehouse"]
                    for warehouse in linked_warehouses
                    if warehouse["warehouse"] in valid_warehouses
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
                    if self.set_warehouse is None:
                        frappe.msgprint(
                            "No warehouse in the customer's city has the required items."
                        )


# Helper Function
def nearestWarehouse(warehouses, origins):
    shortest_distance = float("inf")
    nearest_warehouse = None
    destinations = []
    warehouse_names = []
    API_URL = f"{olaCreds().get('api_url')}/routing/v1/distanceMatrix"
    API_KEY = f"{olaCreds().get('api_key')}"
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
    customer_name=None,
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
        customer_name=customer_name,
    )


def process_advance_entry(
    doctype,
    name,
    sales_person,
    grand_total,
    customer,
    mode_of_payment,
    advance_amount,
    customer_name,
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
                    "amount": int(advance_amount),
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
    sales_person_doc = frappe.get_doc("Sales Person", sales_person)
    advance_entry = frappe.new_doc("Cash Collection")
    advance_entry.update(
        {
            "link_doctype": doctype,
            "reference_name": name,
            "grand_total": grand_total,
            "advance_amount": advance_amount,
            "party_type": "Customer",
            "party": customer,
            "customer_name": customer_name,
            "party_name": customer_name,
            "paid_to": "Sales Person",
            "receiver": sales_person,
            "employee_id": sales_person_doc.employee,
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
    cash_collections = frappe.get_list(
        "Cash Collection", fields=["name", "reference_name"]
    )
    matching_collection = next(
        (
            collection
            for collection in cash_collections
            if collection.get("reference_name") == name
        ),
        None,
    )
    if matching_collection:
        advance_collection = frappe.get_doc(
            "Cash Collection", matching_collection["name"]
        )
        return advance_collection.advance_amount
    else:
        return 0
