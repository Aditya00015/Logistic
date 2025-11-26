import frappe, requests
from datetime import datetime, timedelta
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from padmavati_crm.controllers.olaCreds import olaCreds
from frappe.utils import nowdate
from frappe import _


class OrderDeliveryTrip(Document):
    def after_insert(self):
        for row in self.delivery_order:
            if row.stage == "Delivered" and row.reference_delivery_note:
                delivery_note = frappe.get_doc(
                    "Delivery Note", row.reference_delivery_note
                )
                if delivery_note.docstatus == 0:
                    delivery_note.submit()
                    frappe.msgprint(
                        f"Delivery Note {row.delivery_note} has been submitted.",
                        alert=True,
                    )

    def on_cancel(self):
        for row in self.delivery_order:
            if row.reference_delivery_note:
                delivery_note = frappe.get_doc(
                    "Delivery Note", row.reference_delivery_note
                )
                if delivery_note.docstatus == 0:
                    delivery_note.submit()
                if delivery_note.docstatus == 1:
                    delivery_note.cancel()
        frappe.db.commit()

    def validate(self):
        all_delivered = True
        any_out_for_delivery = False

        for row in self.delivery_order:
            if row.stage == "Delivered" and row.reference_delivery_note:
                delivery_note = frappe.get_doc(
                    "Delivery Note", row.reference_delivery_note
                )
                if delivery_note.docstatus == 0:
                    delivery_note.submit()
                    frappe.msgprint(
                        f"Delivery Note {row.delivery_note} has been submitted.",
                        alert=True,
                    )

            if row.stage == "Out for delivery":
                any_out_for_delivery = True
            if row.stage != "Delivered":
                all_delivered = False

        if all_delivered:
            self.status = "Completed"
        elif any_out_for_delivery:
            self.status = "Started"

    @frappe.whitelist()
    def syncTotals(self):
        total_advance_amount = 0
        total_billable_amount = 0
        for salesOrder in self.delivery_order:
            salesOrder.db_set(
                "total_advance_amount",
                fetchAdvanceAmount(salesOrder.get("sales_order")),
            )
            total_advance_amount += salesOrder.get("total_advance_amount")
            total_billable_amount += salesOrder.get("grand_total")
            self.db_set("total_advance_amount", total_advance_amount)
            self.db_set("total_billable_amount", total_billable_amount)

    def on_submit(self):
        # self.departure_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # self.db_set("departure_time", self.departure_time)
        self.create_material_request()
        self.create_delivery_notes_per_customer()

    def on_cancel(self):
        for row in self.delivery_order:
            if row.reference_delivery_note:
                delivery_note = frappe.get_doc(
                    "Delivery Note", row.reference_delivery_note
                )
                if delivery_note.docstatus == 0:
                    delivery_note.submit()
                if delivery_note.docstatus == 1:
                    delivery_note.cancel()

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
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Material Request Creation Failed")
            frappe.throw(f"Failed to create Material Request: {str(e)}")

    def create_delivery_notes_per_customer(self):
        try:
            for order in self.delivery_order:
                sales_order_doc = frappe.get_doc("Sales Order", order.sales_order)
                customer = sales_order_doc.customer
                delivery_note = frappe.get_doc(
                    {
                        "doctype": "Delivery Note",
                        "customer": customer,
                        "delivery_note_type": "Sales",
                        "shipping_address_name": order.address,
                        "set_warehouse": f"{self.vehicle} - {frappe.db.get_value('Company', {'name': self.company}, 'abbr')}",
                    }
                )
                for item in sales_order_doc.get("items"):
                    if not item.is_free_item:
                        delivery_note.append(
                            "items",
                            {
                                "item_code": item.item_code,
                                "qty": item.qty,
                                "rate": item.rate,
                                "warehouse": item.warehouse,
                                "against_sales_order": sales_order_doc.get("name"),
                                "so_detail": item.name,
                                "is_free_item": item.is_free_item,
                                "warehouse": f"{self.vehicle} - {frappe.db.get_value('Company', {'name': self.company}, 'abbr')}",
                            },
                        )

                for salesPerson in sales_order_doc.get("sales_team"):
                    delivery_note.append(
                        "sales_team",
                        {
                            "sales_person": salesPerson.sales_person,
                            "allocated_percentage": salesPerson.allocated_percentage,
                            "allocated_amount": salesPerson.allocated_amount,
                        },
                    )

                for taxes in sales_order_doc.get("taxes"):
                    delivery_note.append(
                        "taxes",
                        {
                            "charge_type": taxes.charge_type,
                            "account_head": taxes.account_head,
                            "description": taxes.description,
                            "rate": taxes.rate,
                            "tax_amount": taxes.tax_amount,
                        },
                    )

                delivery_note.driver = self.driver
                delivery_note.vehicle_no = self.vehicle
                delivery_note.distance = self.total_estimated_distance
                delivery_note.tax_category = sales_order_doc.tax_category
                delivery_note.taxes_and_charges = sales_order_doc.taxes_and_charges
                delivery_note.custom_advance_amount = fetchAdvanceAmount(
                    order.sales_order
                )
                delivery_note.insert()
                frappe.db.commit()
                for delivery_order_row in self.delivery_order:
                    if delivery_order_row.sales_order == sales_order_doc.name:
                        delivery_order_row.reference_delivery_note = delivery_note.name
            self.save()
            frappe.db.commit()
        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Delivery Note Creation Failed")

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
                            "s_warehouse": sales_order_doc.set_warehouse,
                            "t_warehouse": f"{self.vehicle} - {frappe.db.get_value('Company', {'name': self.company}, 'abbr')}",
                            "against_sales_order": row.sales_order,
                        }
                    )
        return items

    def validate(self):
        graceWeightPercentage = frappe.db.get_single_value(
            "Logistics Settings", "grace_vehicle_capacity"
        )
        vehicle_capacity = self.vehicle_capacity
        total_net_capacity = int(vehicle_capacity) + (
            int(vehicle_capacity) * int(graceWeightPercentage) / 100
        )
        total_distance = 0
        total_advance_amount = 0
        total_billable_amount = 0
        for items in self.delivery_order:
            distance = items.get("distance") or 0
            total_distance += distance
            total_advance_amount += items.get("total_advance_amount") or 0
            total_billable_amount += items.get("grand_total") or 0
            aggregated_net_capacity = 0
            item_weight = items.get("item_weight") or 0
            aggregated_net_capacity += item_weight
            if aggregated_net_capacity > total_net_capacity:
                frappe.throw(
                    f"Net Weight exceeds the vehicle capacity. Please recheck the item weights."
                )
            else:
                pass
        self.total_estimated_distance = total_distance
        self.total_advance_amount = total_advance_amount
        self.total_billable_amount = total_billable_amount


# Fetching & Mapping Sales Order
@frappe.whitelist()
def fetch_sales_order(source_name, target_doc=None, kwargs=None):
    def update_stop_details(source_doc, target_doc, source_parent):
        warehouseCoords = f"{frappe.db.get_value('Warehouse', {'name': source_parent.set_warehouse}, 'custom_latitude') or 0}, {frappe.db.get_value('Warehouse', {'name': source_parent.set_warehouse}, 'custom_longitude') or 0}"

        # Safe check for address_data
        address_data = (
            frappe.db.get_value(
                "Address",
                {"name": source_parent.shipping_address_name},
                ["custom_latitude", "custom_longitude"],
                as_dict=True,
            )
            or {}
        )
        customerCoords = f"{address_data.get('custom_latitude', 0)},{address_data.get('custom_longitude', 0)}"

        target_doc.sales_order = source_name
        target_doc.total_advance_amount = fetchAdvanceAmount(source_name)
        target_doc.customer = source_parent.customer
        target_doc.address = source_parent.shipping_address_name
        target_doc.customer_address = source_parent.shipping_address
        target_doc.contact = source_parent.contact_person
        target_doc.customer_contact = source_parent.contact_display
        target_doc.total_quantity = source_parent.total_qty
        target_doc.grand_total = source_parent.rounded_total
        target_doc.item_weight = source_parent.total_net_weight
        target_doc.lng = f"{address_data.get('custom_longitude', 0)}"
        target_doc.lat = f"{address_data.get('custom_latitude', 0)}"
        target_doc.distance = fetchDistance(
            origin=warehouseCoords, destination=customerCoords
        )

        # Correctly handle delivery_notes
        if source_parent.name not in delivery_notes:
            delivery_notes.append(source_parent.name)

    delivery_notes = []  # Define the list within the scope of get_mapped_doc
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


# Fetching distance between lat , lng
def fetchDistance(origin, destination):
    API_URL = f"{olaCreds().get('api_url')}/routing/v1/distanceMatrix"
    API_KEY = f"{olaCreds().get('api_key')}"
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


# Fetching the total advance amount
def fetchAdvanceAmount(source_name):
    advance_amount_record = frappe.get_list(
        "Cash Collection",
        filters={
            "reference_doctype": "Sales Order",
            "reference_docname": source_name,
            "docstatus": 1,
        },
        fields=["amount"],
    )
    total_advance_amount = sum(
        [advance_amount.amount for advance_amount in advance_amount_record]
    )
    return total_advance_amount


# Optimizing the route on the basis of nearest distance
@frappe.whitelist()
def optimize_route(docname):
    recordDetails = frappe.get_doc("Order Delivery Trip", docname)
    if not recordDetails.get("delivery_order"):
        return frappe.throw("No Delivery Orders found")
    delivery_orders = recordDetails.get("delivery_order", [])
    delivery_orders = sorted(
        delivery_orders, key=lambda order: order.get("distance", float("inf"))
    )
    logisticSettings = frappe.get_doc("Logistics Settings")
    if logisticSettings.get("optimize_route_on_basis_of") == "Nearest":
        nearestLoc = delivery_orders[0]
    elif logisticSettings.get("optimize_route_on_basis_of") == "Furthest":
        nearestLoc = delivery_orders[-1]
    route = [nearestLoc]
    visited_orders = set()
    visited_orders.add(nearestLoc.get("name"))
    delivery_orders.remove(nearestLoc)
    while delivery_orders:
        last_location = route[-1]
        last_lat = last_location.get("lat", 0)
        last_lng = last_location.get("lng", 0)
        if not last_lat or not last_lng:
            continue
        next_loc = min(
            delivery_orders,
            key=lambda order: fetchDistance(
                origin=f"{last_lat},{last_lng}",
                destination=f"{order.get('lat', 0)},{order.get('lng', 0)}",
            ),
        )
        route.append(next_loc)
        visited_orders.add(next_loc.get("name"))
        delivery_orders.remove(next_loc)
    recordDetails.delivery_order = []
    for order in route:
        recordDetails.append(
            "delivery_order",
            {
                "address": order.get("address"),
                "customer": order.get("customer"),
                "customer_address": order.get("customer_address"),
                "destination_uom": order.get("destination_uom"),
                "distance": order.get("distance"),
                "grand_total": order.get("grand_total"),
                "item_weight": order.get("item_weight"),
                "lng": order.get("lng"),
                "lat": order.get("lat"),
                "sales_order": order.get("sales_order"),
                "total_advance_amount": order.get("total_advance_amount"),
                "stage": order.get("stage"),
                "reference_delivery_note": order.get("reference_delivery_note"),
            },
        )
    recordDetails.save()
    frappe.db.commit()
    return route


import frappe
from frappe.utils import nowdate, get_datetime, get_time
from datetime import datetime, time


@frappe.whitelist()
def auto_create_order_delivery_trip():
    today = nowdate()

    orders = frappe.get_all(
        "Sales Order",
        filters={"delivery_date": today, "docstatus": 1},
        fields=["*"],
    )

    logistics_settings = frappe.get_single("Logistics Settings")
    grace_capacity = int(logistics_settings.grace_vehicle_capacity or 0)

    warehouse_map = {}
    for order in orders:
        if order.set_warehouse:
            warehouse_map.setdefault(order.set_warehouse, []).append(order)

    for warehouse, warehouse_orders in warehouse_map.items():
        custom_location = frappe.db.get_value("Warehouse", warehouse, "custom_location")
        if not custom_location:
            continue

        available_vehicles = frappe.get_all(
            "Vehicle",
            filters={"custom_status": "Available", "location": custom_location},
            order_by="creation asc",
        )

        available_drivers = frappe.get_all(
            "Driver",
            filters={"status": "Active", "custom_location": custom_location},
            order_by="creation asc",
        )

        if not available_vehicles or not available_drivers:
            continue

        total_order_weight = sum(
            int(order.total_net_weight or 0) for order in warehouse_orders
        )

        # Try single vehicle fit
        assigned = False
        for vehicle_row in available_vehicles:
            vehicle = frappe.get_doc("Vehicle", vehicle_row.name)
            max_capacity = int(vehicle.custom_vehicle_capacity or 0) + grace_capacity

            if total_order_weight <= max_capacity:
                driver_row = available_drivers.pop(0)
                driver = frappe.get_doc("Driver", driver_row.name)

                create_odt(warehouse_orders, warehouse, vehicle, driver)
                mark_resources_unavailable(vehicle.name, driver.name)
                assigned = True
                break

        if assigned:
            continue

        unassigned_orders = warehouse_orders.copy()

        for vehicle_row in available_vehicles:
            if not available_drivers or not unassigned_orders:
                break

            vehicle = frappe.get_doc("Vehicle", vehicle_row.name)
            max_capacity = int(vehicle.custom_vehicle_capacity or 0) + grace_capacity

            driver_row = available_drivers.pop(0)
            driver = frappe.get_doc("Driver", driver_row.name)

            selected_orders = []
            total_weight = 0
            remaining_orders = []

            for order in unassigned_orders:
                weight = int(order.total_net_weight or 0)
                if total_weight + weight <= max_capacity:
                    selected_orders.append(order)
                    total_weight += weight
                else:
                    remaining_orders.append(order)

            if selected_orders:
                create_odt(selected_orders, warehouse, vehicle, driver)
                mark_resources_unavailable(vehicle.name, driver.name)

            unassigned_orders = remaining_orders

    frappe.db.commit()


def mark_resources_unavailable(vehicle_name, driver_name):
    frappe.db.set_value("Vehicle", vehicle_name, "custom_status", "Occupied")
    frappe.db.set_value("Driver", driver_name, "status", "On Delivery")


def create_odt(orders, warehouse, vehicle, driver):
    if not orders:
        return

    odt = frappe.new_doc("Order Delivery Trip")
    odt.company = orders[0].get("company", frappe.defaults.get_user_default("Company"))
    odt.warehouse = warehouse
    odt.driver = driver.name
    odt.vehicle = vehicle.name
    odt.departure_time = get_driver_shift_start_time(driver.employee)

    for order in orders:
        address_data = (
            frappe.db.get_value(
                "Address",
                order.shipping_address_name,
                ["custom_latitude", "custom_longitude"],
                as_dict=True,
            )
            or {}
        )
        warehouseCoords = f"{frappe.db.get_value('Warehouse', {'name': warehouse}, 'custom_latitude') or 0}, {frappe.db.get_value('Warehouse', {'name': warehouse}, 'custom_longitude') or 0}"
        customerCoords = f"{address_data.get('custom_latitude', 0)}, {address_data.get('custom_longitude', 0)}"

        odt.append(
            "delivery_order",
            {
                "sales_order": order.name,
                "customer": order.customer,
                "customer_address": order.shipping_address,
                "contact": order.contact_person,
                "customer_contact": order.contact_display,
                "address": order.shipping_address_name,
                "stage": "In transit",
                "total_advance_amount": fetchAdvanceAmount(order.name),
                "item_weight": order.total_net_weight or 0,
                "total_quantity": order.total_qty or 0,
                "destination_uom": order.destination_uom,
                "lng": address_data.get("custom_longitude", 0),
                "lat": address_data.get("custom_latitude", 0),
                "distance": fetchDistance(
                    origin=warehouseCoords, destination=customerCoords
                ),
            },
        )

    odt.save()
    odt.submit()

    vehicle_assignment = frappe.new_doc("Vehicle Assignment")
    vehicle_assignment.vehicle = vehicle.name
    vehicle_assignment.driver = driver.name
    vehicle_assignment.location = frappe.db.get_value(
        "Warehouse", warehouse, "custom_location"
    )

    vehicle_assignment.flags.ignore_permissions = True
    vehicle_assignment.flags.ignore_mandatory = True
    vehicle_assignment.flags.ignore_links = True
    vehicle_assignment.flags.ignore_validate = True
    vehicle_assignment.flags.ignore_validate_update_after_submit = True
    vehicle_assignment.insert(ignore_permissions=True)

    vehicle_assignment.db_set("workflow_state", "Approved")
    frappe.db.commit()


def update_driver_availability(today):
    drivers = frappe.get_all("Driver", fields=["name", "employee"])
    for driver in drivers:
        emp = driver.employee
        if not emp:
            continue

        on_leave = frappe.db.exists(
            "Leave Application",
            {
                "employee": emp,
                "from_date": ["<=", today],
                "to_date": [">=", today],
                "docstatus": 1,
            },
        )

        holiday_list = frappe.db.get_value("Employee", emp, "holiday_list")
        is_holiday = (
            frappe.db.exists("Holiday", {"holiday_date": today, "parent": holiday_list})
            if holiday_list
            else False
        )

        if on_leave or is_holiday:
            frappe.db.set_value("Driver", driver.name, "status", "Not Available")
        else:
            frappe.db.set_value("Driver", driver.name, "status", "Active")


def get_driver_shift_start_time(employee_id):
    today = nowdate()
    shift_assignment = frappe.db.get_value(
        "Shift Assignment",
        {
            "employee": employee_id,
            "start_date": ["<=", today],
            "end_date": [">=", today],
        },
        "shift_type",
    )

    if shift_assignment:
        start_time = frappe.db.get_value("Shift Type", shift_assignment, "start_time")
    else:
        default_shift = frappe.db.get_value("Employee", employee_id, "default_shift")
        start_time = (
            frappe.db.get_value("Shift Type", default_shift, "start_time")
            if default_shift
            else time(9, 0)
        )

    return datetime.combine(
        datetime.strptime(today, "%Y-%m-%d").date(), get_time(start_time or "09:00:00")
    )


@frappe.whitelist()
def update_driver_status_by_availability():
    today = nowdate()

    drivers = frappe.get_all(
        "Driver", filters={"employee": ["!=", ""]}, fields=["name", "employee"]
    )

    for driver in drivers:
        employee = frappe.get_doc("Employee", driver.employee)

        is_holiday = frappe.db.exists(
            "Holiday", {"holiday_date": today, "parent": employee.holiday_list}
        )

        is_on_leave = frappe.db.exists(
            "Leave Application",
            {
                "employee": employee.name,
                "from_date": ["<=", today],
                "to_date": [">=", today],
                "docstatus": 1,
                "status": "Approved",
            },
        )

        if is_holiday or is_on_leave:
            frappe.db.set_value("Driver", driver.name, "status", "Not Available")
        else:
            frappe.db.set_value("Driver", driver.name, "status", "Active")

    frappe.db.commit()
