import frappe
from silverblue_otp.utils.commonAPIs import logged_in_user_details
from frappe.utils import today

# Total Orders
@frappe.whitelist()
def totalOrder():
     if frappe.session.user == "Administrator":
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               totalOrder += len(frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"))
          return totalOrder
     else:
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1, "employee": logged_in_user_details(frappe.session.user)["employee"]}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               totalOrder += len(frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"))
          return totalOrder

# Total Completed Orders
@frappe.whitelist()
def totalCompletedOrder():
     if frappe.session.user == "Administrator":
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage == "Delivered":
                         totalOrder += 1
          return totalOrder
     else:
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1, "employee": logged_in_user_details(frappe.session.user)["employee"]}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage == "Delivered":
                         totalOrder += 1
          return totalOrder
     
# Total Pending Orders
@frappe.whitelist()
def totalPendingOrder():
     if frappe.session.user == "Administrator":
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage != "Delivered":
                         totalOrder += 1
          return totalOrder
     else:
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1, "employee": logged_in_user_details(frappe.session.user)["employee"]}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage != "Delivered":
                         totalOrder += 1
          return totalOrder
     
# Total Rejected Orders
@frappe.whitelist()
def totalRejectedOrder():
     if frappe.session.user == "Administrator":
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage == "Rejected":
                         totalOrder += 1
          return totalOrder
     else:
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1, "employee": logged_in_user_details(frappe.session.user)["employee"]}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage == "Rejected":
                         totalOrder += 1
          return totalOrder
     
# Total Partially delivered Orders
@frappe.whitelist()
def totalPartialOrder():
     if frappe.session.user == "Administrator":
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage == "Partially Delivered":
                         totalOrder += 1
          return totalOrder
     else:
          deliveryTripRecords = frappe.get_list("Order Delivery Trip", filters={"docstatus": 1, "employee": logged_in_user_details(frappe.session.user)["employee"]}, fields=["*"])
          totalOrder = 0
          for records in deliveryTripRecords:
               for orders in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    if orders.stage == "Partially Delivered":
                         totalOrder += 1
          return totalOrder

# Total trips
@frappe.whitelist()
def upcomingTrip():
     if frappe.session.user == "Administrator":
          totaltrips = frappe.db.count("Order Delivery Trip", filters={"docstatus": 1, "status": "Upcoming"})
          return totaltrips
     else:
          totaltrips = frappe.db.count("Order Delivery Trip", filters={"docstatus": 1, "status": "Upcoming", "employee": logged_in_user_details(frappe.session.user)["employee"]})
          return totaltrips

# Total Completed Trips
@frappe.whitelist()
def completedTrip():
     if frappe.session.user == "Administrator":
          totaltrips = frappe.db.count("Order Delivery Trip", filters={"docstatus": 1, "status": "Completed"})
          return totaltrips
     else:
          totaltrips = frappe.db.count("Order Delivery Trip", filters={"docstatus": 1, "status": "Completed", "employee": logged_in_user_details(frappe.session.user)["employee"]})
          return totaltrips





@frappe.whitelist()
def today_cash_collection_amount():
    filters = {
        "posting_date": today(),
        "mode_of_collection": "Cash",
        "settled":0

    }

    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user

    total = frappe.db.get_value(
        "Cash Collection",
        filters,
        "SUM(amount)"
    )
    return total or 0

@frappe.whitelist()
def today_total_cash_colletion_amount():
    filters = {
        "posting_date": today(),
        "mode_of_collection": "Cash",
        "settled":0

    }

    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user

    total = frappe.db.get_value(
        "Cash Collection",
        filters,
        "SUM(amount)"
    )
    return total or 0


@frappe.whitelist()
def get_cash_collection_total(collection_type):
    filters = {
        "mode_of_collection": collection_type,
        "settled":0

    }

    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user

    total = frappe.db.get_value(
        "Cash Collection",
        filters,
        "SUM(amount)"
    )
    return total or 0

@frappe.whitelist()
def cheque_cash_collection():
    message=get_cash_collection_total("Cheque")
    return {"message":message}

@frappe.whitelist()
def online_cash_collection():
     message=get_cash_collection_total("Online")
     return {"message":message}



@frappe.whitelist()
def cash_in_hand():
    filters = {
        "posting_date": today(),
        "mode_of_collection": "Cash",
        "settled":0
    }
    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user
    total = frappe.db.get_value(
        "Cash Collection",
        filters,
        "SUM(amount)"
    )
    return total or 0