import frappe
from silverblue_otp.utils.commonAPIs import logged_in_user_details
from frappe.utils import today


# Total Orders
@frappe.whitelist()
def totalOrder(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    result = {"totalOrder": 0, "DeliveryNotes": []}
    if frappe.session.user == "Administrator":
        deliveryTripRecords = frappe.get_list(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
            fields=["*"],
        )
        for records in deliveryTripRecords:
            result["totalOrder"] += len(
                frappe.get_doc("Order Delivery Trip", records.name).get(
                    "delivery_order"
                )
            )
            if frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                for order in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    result["DeliveryNotes"].append(order)
        return result
    else:
        if type == "Self":
            deliveryTripRecords = frappe.get_list(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
                fields=["*"],
            )
            for records in deliveryTripRecords:
                result["totalOrder"] += len(
                    frappe.get_doc("Order Delivery Trip", records.name).get(
                        "delivery_order"
                    )
                )
                if frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                    for order in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                        result["DeliveryNotes"].append(order.get("reference_delivery_note"))
            return result
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    deliveryTripRecords = frappe.get_list(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                        fields=["*"],
                    )
                    for records in deliveryTripRecords:
                        result["totalOrder"] += len(
                            frappe.get_doc("Order Delivery Trip", records.name).get(
                                "delivery_order"
                            )
                        )
                        if frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                            for order in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                                result["DeliveryNotes"].append(order)
                    return result
            else:
                deliveryTripRecords = frappe.get_list(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                    fields=["*"],
                )
                totalOrder = 0
                for records in deliveryTripRecords:
                    result["totalOrder"] += len(
                        frappe.get_doc("Order Delivery Trip", records.name).get(
                            "delivery_order"
                        )
                    )
                    if frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                        for order in frappe.get_doc("Order Delivery Trip", records.name).get("delivery_order"):
                            result["DeliveryNotes"].append(order)
                return result


# Total Completed Orders
@frappe.whitelist()
def totalCompletedOrder(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    result = {"totalOrder": 0, "DeliveryNotes": []}
    if frappe.session.user == "Administrator":
        deliveryTripRecords = frappe.get_list(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
            fields=["*"],
        )
        for records in deliveryTripRecords:
            for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                "delivery_order"
            ):
                if orders.stage == "Delivered":
                    result["totalOrder"] += 1
                    result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
        return result
    else:
        if type == "Self":
            deliveryTripRecords = frappe.get_list(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
                fields=["*"],
            )
            for records in deliveryTripRecords:
                for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                    "delivery_order"
                ):
                    if orders.stage == "Delivered":
                        result["totalOrder"] += 1
                        result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
            return result
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    deliveryTripRecords = frappe.get_list(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                        fields=["*"],
                    )
                    for records in deliveryTripRecords:
                        for orders in frappe.get_doc(
                            "Order Delivery Trip", records.name
                        ).get("delivery_order"):
                            if orders.stage == "Delivered":
                                result["totalOrder"] += 1
                                result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                return result
            else:
                deliveryTripRecords = frappe.get_list(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                    fields=["*"],
                )
                for records in deliveryTripRecords:
                    for orders in frappe.get_doc(
                        "Order Delivery Trip", records.name
                    ).get("delivery_order"):
                        if orders.stage == "Delivered":
                            result["totalOrder"] += 1
                            result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                return result

# Total Pending Orders
@frappe.whitelist()
def totalPendingOrder(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    result = {"totalOrder": 0, "DeliveryNotes": []}
    if frappe.session.user == "Administrator":
        deliveryTripRecords = frappe.get_list(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
            fields=["*"],
        )
        for records in deliveryTripRecords:
            for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                "delivery_order"
            ):
                if orders.stage != "Delivered":
                    result["totalOrder"] += 1
                    result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
        return result
    else:
        if type == "Self":
            deliveryTripRecords = frappe.get_list(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
                fields=["*"],
            )
            for records in deliveryTripRecords:
                for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                    "delivery_order"
                ):
                    if orders.stage != "Delivered":
                        result["totalOrder"] += 1
                        result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
            return result
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    deliveryTripRecords = frappe.get_list(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                        fields=["*"],
                    )
                    for records in deliveryTripRecords:
                        for orders in frappe.get_doc(
                            "Order Delivery Trip", records.name
                        ).get("delivery_order"):
                            if orders.stage != "Delivered":
                                result["totalOrder"] += 1
                                result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                return result
            else:
                deliveryTripRecords = frappe.get_list(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                    fields=["*"],
                )
                for records in deliveryTripRecords:
                    for orders in frappe.get_doc(
                        "Order Delivery Trip", records.name
                    ).get("delivery_order"):
                        if orders.stage != "Delivered":
                            result["totalOrder"] += 1
                            result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                return result

# Total Rejected Orders
@frappe.whitelist()
def totalRejectedOrder(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    result = {"totalOrder": 0, "DeliveryNotes": []}
    if frappe.session.user == "Administrator":
        deliveryTripRecords = frappe.get_list(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
            fields=["*"],
        )
        for records in deliveryTripRecords:
            for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                "delivery_order"
            ):
                if orders.stage == "Rejected":
                    result["totalOrder"] += 1
                    result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
        return result
    else:
        if type == "Self":
            deliveryTripRecords = frappe.get_list(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
                fields=["*"],
            )
            for records in deliveryTripRecords:
                for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                    "delivery_order"
                ):
                    if orders.stage == "Rejected":
                        result["totalOrder"] += 1
                        result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
            return result   
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    deliveryTripRecords = frappe.get_list(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                        fields=["*"],
                    )
                    for records in deliveryTripRecords:
                        for orders in frappe.get_doc(
                            "Order Delivery Trip", records.name
                        ).get("delivery_order"):
                            if orders.stage == "Rejected":
                                result["totalOrder"] += 1
                                result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                    return result
            else:
                deliveryTripRecords = frappe.get_list(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                    fields=["*"],
                )
                for records in deliveryTripRecords:
                    for orders in frappe.get_doc(
                        "Order Delivery Trip", records.name
                    ).get("delivery_order"):
                        if orders.stage == "Rejected":
                            result["totalOrder"] += 1
                            result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                return result

# Total Partially delivered Orders
@frappe.whitelist()
def totalPartialOrder(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    result = {"totalOrder": 0, "DeliveryNotes": []}
    if frappe.session.user == "Administrator":
        deliveryTripRecords = frappe.get_list(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
            fields=["*"],
        )
        for records in deliveryTripRecords:
            for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                "delivery_order"
            ):
                if orders.stage == "Partially Delivered":
                    result["totalOrder"] += 1
                    result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
        return result
    else:
        if type == "Self":
            deliveryTripRecords = frappe.get_list(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
                fields=["*"],
            )
            for records in deliveryTripRecords:
                for orders in frappe.get_doc("Order Delivery Trip", records.name).get(
                    "delivery_order"
                ):
                    if orders.stage == "Partially Delivered":
                        result["totalOrder"] += 1
                        result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
            return result
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    deliveryTripRecords = frappe.get_list(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                        fields=["*"],
                    )
                    for records in deliveryTripRecords:
                        for orders in frappe.get_doc(
                            "Order Delivery Trip", records.name
                        ).get("delivery_order"):
                            if orders.stage == "Partially Delivered":
                                result["totalOrder"] += 1
                                result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                    return result
            else:
                deliveryTripRecords = frappe.get_list(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                    fields=["*"],
                )
                for records in deliveryTripRecords:
                    for orders in frappe.get_doc(
                        "Order Delivery Trip", records.name
                    ).get("delivery_order"):
                        if orders.stage == "Partially Delivered":
                            result["totalOrder"] += 1
                            result["DeliveryNotes"].append(orders.get("reference_delivery_note"))
                return result

# Total trips
@frappe.whitelist()
def upcomingTrip(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    if frappe.session.user == "Administrator":
        totaltrips = frappe.db.count(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "status": "Upcoming",
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
        )
        return totaltrips
    else:
        if type == "Self":
            totaltrips = frappe.db.count(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "status": "Upcoming",
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
            )
            return totaltrips
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    totaltrips = frappe.db.count(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "status": "Upcoming",
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                    )
                return totaltrips
            else:
                totaltrips = frappe.db.count(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "status": "Upcoming",
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                )
                return totaltrips


# Total Completed Trips
@frappe.whitelist()
def completedTrip(
    type="Self", teamMember=None, period=None, start_date=None, end_date=None
):
    if frappe.session.user == "Administrator":
        totaltrips = frappe.db.count(
            "Order Delivery Trip",
            filters={
                "docstatus": 1,
                "status": "Completed",
                "creation": get_creation_date_filter(period, start_date, end_date),
            },
        )
        return totaltrips
    else:
        if type == "Self":
            totaltrips = frappe.db.count(
                "Order Delivery Trip",
                filters={
                    "docstatus": 1,
                    "status": "Completed",
                    "employee": logged_in_user_details(frappe.session.user)["employee"],
                    "creation": get_creation_date_filter(period, start_date, end_date),
                },
            )
            return totaltrips
        else:
            if teamMember is None:
                for employees in getTeamMembers():
                    totaltrips = frappe.db.count(
                        "Order Delivery Trip",
                        filters={
                            "docstatus": 1,
                            "status": "Completed",
                            "employee": employees.get("name"),
                            "creation": get_creation_date_filter(
                                period, start_date, end_date
                            ),
                        },
                    )
                return totaltrips
            else:
                totaltrips = frappe.db.count(
                    "Order Delivery Trip",
                    filters={
                        "docstatus": 1,
                        "status": "Completed",
                        "employee": teamMember,
                        "creation": get_creation_date_filter(
                            period, start_date, end_date
                        ),
                    },
                )
                return totaltrips


@frappe.whitelist()
def today_cash_collection_amount():
    filters = {"posting_date": today(), "mode_of_collection": "Cash", "settled": 0}

    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user

    total = frappe.db.get_value("Cash Collection", filters, "SUM(amount)")
    return total or 0


@frappe.whitelist()
def today_total_cash_colletion_amount():
    filters = {"posting_date": today(), "settled": 0}

    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user

    total = frappe.db.get_value("Cash Collection", filters, "SUM(amount)")
    return total or 0


@frappe.whitelist()
def get_cash_collection_total(collection_type):
    filters = {"mode_of_collection": collection_type, "settled": 0}

    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user

    total = frappe.db.get_value("Cash Collection", filters, "SUM(amount)")
    return total or 0


@frappe.whitelist()
def cheque_cash_collection():
    message = get_cash_collection_total("Cheque")
    return {"message": message}


@frappe.whitelist()
def online_cash_collection():
    message = get_cash_collection_total("Online")
    return {"message": message}


@frappe.whitelist()
def cash_in_hand():
    filters = {"posting_date": today(), "mode_of_collection": "Cash", "settled": 0}
    if frappe.session.user != "Administrator":
        filters["receiver"] = frappe.session.user
    total = frappe.db.get_value("Cash Collection", filters, "SUM(amount)")
    return total or 0


# team filter for a cash collection


def get_team_user_ids():
    """Return list of user IDs under the current user's sales team (including the user)."""
    from frappe.utils.nestedset import get_descendants_of

    user = frappe.session.user
    employee_id = frappe.db.get_value("Employee", {"user_id": user})
    if not employee_id:
        return []
    sales_person = frappe.db.get_value("Sales Person", {"employee": employee_id})
    if not sales_person:
        return []
    team_sales_persons = get_descendants_of("Sales Person", sales_person) or []
    sales_person_names = team_sales_persons + [sales_person]
    employee_ids = frappe.db.get_all(
        "Sales Person", filters={"name": ["in", sales_person_names]}, pluck="employee"
    )
    employee_ids = [emp for emp in employee_ids if emp]
    user_ids = frappe.db.get_all(
        "Employee", filters={"name": ["in", employee_ids]}, pluck="user_id"
    )
    return [uid for uid in user_ids if uid]


# @frappe.whitelist()
# def get_team_cash_collection_total(collection_type):
#     filters = {
#         "mode_of_collection": collection_type,
#         "settled": 0
#     }

#     if frappe.session.user != "Administrator":
#         team_user_ids = get_team_user_ids()
#         if team_user_ids:
#             filters["receiver"] = ["in", team_user_ids]
#         else:
#             filters["receiver"] = frappe.session.user

#     total = frappe.db.get_value(
#         "Cash Collection",
#         filters,
#         "SUM(amount)"
#     )
#     return total or 0


# @frappe.whitelist()
# def cheque_team_cash_collection():
#     message = get_team_cash_collection_total("Cheque")
#     return {"message": message}

# @frappe.whitelist()
# def online_team_cash_collection():
#     message = get_team_cash_collection_total("Online")
#     return {"message": message}


# @frappe.whitelist()
# def team_cash_in_hand():
#     from frappe.utils import today


#     user_ids = get_team_user_ids()
#     if not user_ids:
#         return 0

#     # Ensure proper SQL formatting
#     user_ids_tuple = tuple(user_ids)
#     if len(user_ids_tuple) == 1:
#         user_ids_tuple += ("",)

#     total = frappe.db.sql("""
#         SELECT SUM(amount)
#         FROM `tabCash Collection`
#         WHERE posting_date = %s
#           AND mode_of_collection = 'Cash'
#           AND settled = 0
#           AND receiver IN %s
#     """, (today(), user_ids_tuple))

#     return total[0][0] if total and total[0][0] else 0


# from frappe.utils import today

# @frappe.whitelist()
# def today_team_cash_collection_amount():
#     filters = {
#         "posting_date": today(),
#         "mode_of_collection": "Cash",
#         "settled": 0
#     }

#     if frappe.session.user != "Administrator":
#         team_user_ids = get_team_user_ids()
#         if team_user_ids:
#             filters["receiver"] = ["in", team_user_ids]
#         else:
#             filters["receiver"] = frappe.session.user

#     total = frappe.db.get_value(
#         "Cash Collection",
#         filters,
#         "SUM(amount)"
#     )
#     return total or 0

from frappe.utils import today, getdate, get_first_day, get_last_day
from datetime import timedelta, date

from frappe.utils import today, getdate, get_first_day, get_last_day
from datetime import timedelta


def get_yesterday():
    return getdate(today()) - timedelta(days=1)


def get_this_week():
    today_date = getdate(today())
    start = today_date - timedelta(days=today_date.weekday())  # Monday
    end = start + timedelta(days=6)  # Sunday
    return start, end


def get_this_month():
    today_date = getdate(today())
    start = get_first_day(today_date)
    end = get_last_day(today_date)
    return start, end


def get_last_week():
    start_this_week, _ = get_this_week()
    start = start_this_week - timedelta(days=7)
    end = start_this_week - timedelta(days=1)
    return start, end


def get_last_month():
    today_date = getdate(today())
    first_day_this_month = get_first_day(today_date)
    last_day_last_month = first_day_this_month - timedelta(days=1)
    first_day_last_month = get_first_day(last_day_last_month)
    return first_day_last_month, last_day_last_month


def get_date_filter(period=None, start_date=None, end_date=None):
    """Returns posting_date filter in frappe query format."""
    if period == "yesterday":
        print("\n\n\n\n", get_yesterday())
        return get_yesterday()
    elif period == "this_week":
        start, end = get_this_week()
        return ["between", (start, end)]
    elif period == "this_month":
        start, end = get_this_month()
        return ["between", (start, end)]
    elif period == "last_week":
        start, end = get_last_week()
        return ["between", (start, end)]
    elif period == "last_month":
        start, end = get_last_month()
        return ["between", (start, end)]
    elif period == "custom":
        if not start_date or not end_date:
            frappe.throw("Please provide start_date and end_date for custom period.")
        return ["between", (getdate(start_date), getdate(end_date))]
    else:
        # Default to today
        return getdate(today())


def get_creation_date_filter(period=None, start_date=None, end_date=None):
    """Returns posting_date filter in frappe query format."""
    if period == "yesterday":
        return ["timespan", "yesterday"]
    elif period == "this_week":
        return ["timespan", "this week"]
    elif period == "this_month":
        return ["timespan", "this month"]
    elif period == "last_week":
        return ["timespan", "last week"]
    elif period == "last_month":
        return ["timespan", "last month"]
    elif period == "custom":
        return ["between", (getdate(start_date), getdate(end_date))]
    else:
        return ["timespan", "today"]


def get_receiver_filter(email_id=None, user_scope="Self"):

    if frappe.session.user == "Administrator":
        return None  # No filter for admin

    if user_scope == "Team":
        # Priority: use email_id if passed, else fallback to get_team_user_ids
        if email_id:
            if isinstance(email_id, (list, tuple)):
                return ["in", email_id]
            else:
                return email_id
        else:
            team_user_ids = (
                get_team_user_ids() if "get_team_user_ids" in globals() else None
            )
            if team_user_ids:
                return ["in", team_user_ids]
            else:
                return frappe.session.user
    else:
        # Self scope (default): return current user
        return frappe.session.user


@frappe.whitelist()
def total_cash_collection_amount(
    user_scope, email_id=None, period=None, start_date=None, end_date=None
):
    filters = {
        "settled": 0,
        "posting_date": get_date_filter(period, start_date, end_date),
    }

    receiver_filter = get_receiver_filter(email_id, user_scope)
    if receiver_filter:
        filters["receiver"] = receiver_filter

    total = frappe.db.get_value("Cash Collection", filters, "SUM(amount)")
    return total or 0


@frappe.whitelist()
def team_cash_in_hand(
    user_scope, email_id=None, period=None, start_date=None, end_date=None
):
    date_filter = get_date_filter(period, start_date, end_date)

    if isinstance(date_filter, list) and date_filter[0] == "between":
        date_condition = "posting_date BETWEEN %s AND %s"
        date_params = list(date_filter[1])
    else:
        date_condition = "posting_date = %s"
        date_params = [date_filter]

    if frappe.session.user == "Administrator":
        user_ids = None
    elif user_scope == "Team":
        if email_id:
            user_ids = email_id if isinstance(email_id, (list, tuple)) else [email_id]
        else:
            user_ids = (
                get_team_user_ids()
                if "get_team_user_ids" in globals()
                else [frappe.session.user]
            )
    else:  # Self
        user_ids = [frappe.session.user]

    if not user_ids:
        return 0

    user_ids_tuple = tuple(user_ids)
    if len(user_ids_tuple) == 1:
        user_ids_tuple += ("",)

    sql = f"""
        SELECT SUM(amount)
        FROM `tabCash Collection`
        WHERE {date_condition}
          AND mode_of_collection = 'Cash'
          AND settled = 0
          AND receiver IN %s
    """
    params = date_params + [user_ids_tuple]

    total = frappe.db.sql(sql, params)
    return total[0][0] if total and total[0][0] else 0


@frappe.whitelist()
def get_team_cash_collection_total(
    collection_type,
    user_scope,
    email_id=None,
    period=None,
    start_date=None,
    end_date=None,
):
    filters = {
        "mode_of_collection": collection_type,
        "settled": 0,
        "posting_date": get_date_filter(period, start_date, end_date),
    }
    receiver_filter = get_receiver_filter(email_id, user_scope)
    if receiver_filter:
        filters["receiver"] = receiver_filter

    total = frappe.db.get_value("Cash Collection", filters, "SUM(amount)")
    return total or 0


@frappe.whitelist()
def cheque_team_cash_collection(
    user_scope, email_id=None, period=None, start_date=None, end_date=None
):
    return get_team_cash_collection_total(
        "Cheque", period, start_date, end_date, email_id, user_scope
    )


@frappe.whitelist()
def online_team_cash_collection(
    user_scope, email_id=None, period=None, start_date=None, end_date=None
):
    return get_team_cash_collection_total(
        "Online", period, start_date, end_date, email_id, user_scope
    )


# Team Memebers
@frappe.whitelist(allow_guest=True)
def getTeamMembers():
    team_members = frappe.get_list(
        "Employee",
        filters={"status": "Active", "user_id": ["!=", frappe.session.user]},
        fields=["name", "user_id", "employee_name"],
    )
    return team_members
