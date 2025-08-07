import frappe
from erpnext.accounts.party import get_party_details

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def showWarehouses(doctype, txt, searchfield, start, page_len, filters):
    filters = frappe._dict(filters)
    customer_id = filters.get("customer")
    company = filters.get("company")
    address_id = filters.get("address")

    if not customer_id or not company:
        frappe.throw("Missing required filter values: 'customer' and 'company'.")

    # Get customer group
    customer_group = get_party_details(customer_id).get("customer_group")

    # Get city from address
    city = None
    if address_id:
        city = frappe.db.get_value("Address", address_id, "city")

    logistic_settings = frappe.get_single("Logistics Settings")

    auto_customer_groups = [
        row.customer_group for row in logistic_settings.auto_customer_groups
    ]
    manufacturing_customer_groups = [
        row.customer_group for row in logistic_settings.manufacturing_customer_groups
    ]

    # Determine warehouse filters
    warehouse_filters = {
        "company": company
    }

    if customer_group in auto_customer_groups:
        if not city:
            frappe.throw("City isn't specified in the shipping address.")
        warehouse_filters["warehouse_type"] = ["not in", ["Transit", "Manufacturing"]]
        warehouse_filters["city"] = city

    elif customer_group in manufacturing_customer_groups:
        warehouse_filters["warehouse_type"] = ["in", ["Transit", "Manufacturing"]]
    else:
        # No additional filters
        pass

    # Apply search text
    if txt:
        warehouse_filters["name"] = ["like", f"%{txt}%"]

    # Fetch matching warehouses
    warehouses = frappe.get_list(
        "Warehouse",
        filters=warehouse_filters,
        fields=["name"],
        limit_start=start,
        limit_page_length=page_len,
        order_by="name"
    )

    # Return list of tuples for Link field dropdown
    return [(w["name"],) for w in warehouses]
