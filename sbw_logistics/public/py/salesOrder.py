import frappe, requests
from datetime import datetime, timedelta
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder
from erpnext.accounts.party import get_party_details
from padmavati_crm.controllers.olaCreds import olaCreds
from frappe import _
from frappe.utils import nowdate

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
    otp_verified=None,
):

    if float(advance_amount) > float(grand_total):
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
        otp_verified="1",
    )



# def process_advance_entry(
#     doctype,
#     name,
#     sales_person,
#     grand_total,
#     customer,
#     mode_of_payment,
#     advance_amount,
#     customer_name,
#     otp_verified,
# ):
#     # Create a new "Cash Collection" entry
#     advance_entry = frappe.new_doc("Cash Collection")
#     advance_entry.update(
#         {
#             "reference_doctype": doctype,
#             "reference_docname": name,
#             "grand_total": grand_total,
#             "advance_amount": advance_amount,
#             "party_type": "Customer",
#             "party": customer,
#             "customer_name": customer_name,
#             "party_name": customer_name,
#             "paid_to": "Sales Person",
#             "mode_of_collection": mode_of_payment,
#             "amount": advance_amount,
#             "otp_verified": int(otp_verified),
#             "outstanding_amount":float(grand_total)-float(advance_amount)
#         }
#     )
    
#     try:
#         advance_entry.insert()
#         frappe.db.commit()  
#         advance_entry.submit()
        
#         advance_entry.db_set("submitted_on", nowdate(), update_modified=False)

#         frappe.logger().info(f"New Cash Collection created and submitted for {name}.")
#     except Exception as e:
#         frappe.logger().error(f"Error creating Cash Collection: {str(e)}")
#         frappe.throw(f"An error occurred: {str(e)}")
import mimetypes

def process_advance_entry(
    doctype,
    name,
    sales_person,
    grand_total,
    customer,
    mode_of_payment,
    advance_amount,
    customer_name,
    otp_verified,
):
    latest_entry = frappe.get_all(
        "Cash Collection",
        filters={"reference_doctype": doctype, "reference_docname": name},
        fields=["outstanding_amount"],
        order_by="creation desc",
        limit_page_length=1
    )
    outstanding_amount = (
        float(latest_entry[0].outstanding_amount)
        if latest_entry else float(grand_total)
    )

    new_outstanding_amount = outstanding_amount - float(advance_amount)
    remark = f"Amount INR {advance_amount} received from {customer_name} \n Amount INR {advance_amount} against Sales Order {name}"

    advance_entry = frappe.new_doc("Cash Collection")
    advance_entry.update(
        {
            "reference_doctype": doctype,
            "reference_docname": name,
            "grand_total": grand_total,
            "advance_amount": advance_amount,
            "party_type": "Customer",
            "party": customer,
            "customer_name": customer_name,
            "party_name": customer_name,
            "paid_to": "Sales Person",
            "mode_of_collection": mode_of_payment,
            "amount": advance_amount,
            "otp_verified": int(otp_verified),
            "outstanding_amount": new_outstanding_amount,
            "remarks": remark,
        }
    )

    try:
        advance_entry.insert()
        advance_entry.db_set("submitted_on", nowdate(), update_modified=False)

        # Handle file upload
        files = frappe.request.files
        if "file" in files:
            file = files["file"]
            content = file.stream.read()
            filename = file.filename
            filetype = mimetypes.guess_type(filename)[0]

            allowed_filetypes = ["image/jpeg", "image/png"]
            if filetype not in allowed_filetypes:
                frappe.throw(_("Only JPG and PNG files are allowed."))

            # Attach to Cash Collection
            frappe.get_doc({
                "doctype": "File",
                "file_name": filename,
                "attached_to_doctype": "Cash Collection",
                "attached_to_name": advance_entry.name,
                "content": content,
                "is_private": 0,
            }).save()

            # Attach to referenced document (e.g., Sales Order)
            # frappe.get_doc({
            #     "doctype": "File",
            #     "file_name": filename,
            #     "attached_to_doctype": doctype,
            #     "attached_to_name": name,
            #     "content": content,
            #     "is_private": 0,
            # }).save()

        # Submit after files are attached
        advance_entry.submit()
        frappe.db.commit()


        frappe.logger().info(f"New Cash Collection created and submitted for {name}.")

    except Exception as e:
        frappe.logger().error(f"Error creating Cash Collection: {str(e)}")
        frappe.throw(f"An error occurred: {str(e)}")




# # To fetch the previous aggregated Advance Amount
@frappe.whitelist(allow_guest=True)
def get_advance_details(name):

    
    cash_collections = frappe.get_all(
        "Cash Collection",
        filters={"reference_docname": name},
        fields=["name", "amount"]
    )
    
    total_advance = sum(collection["amount"] for collection in cash_collections)
    
    return total_advance

@frappe.whitelist(allow_guest=True)
def get_full_advance(name):
    cash_collections = frappe.get_all(
        "Cash Collection",
        filters={"reference_docname": name},
        fields=["amount"]
    )
    total_advance = sum(c["amount"] for c in cash_collections)

    delivery_note = frappe.get_doc("Delivery Note", name)
    sales_orders = set()

    for item in delivery_note.items:
        so = item.get("against_sales_order")
        if so:
            sales_orders.add(so)

    for so in sales_orders:
        so_collections = frappe.get_all(
            "Cash Collection",
            filters={"reference_docname": so},
            fields=["amount"]
        )
        total_advance += sum(c["amount"] for c in so_collections)

    return total_advance
