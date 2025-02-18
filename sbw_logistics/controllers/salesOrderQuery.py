import frappe
from erpnext.accounts.party import get_party_details


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def showWarehouses(doctype, txt, searchfield, start, page_len, filters):
    filters = frappe._dict(filters)
    customerID = filters.get("customer")
    customerCompany = filters.get("company")
    customerGroup = get_party_details(customerID).get("customer_group")
    customerAddressID = filters.get("address")
    customerCity = (
        frappe.get_doc("Address", customerAddressID).get("city")
        if customerAddressID
        else None
    )
    if not customerCity:
        frappe.throw("City isn`t specified in shipping address!")
    logisticSettings = frappe.get_doc("Logistics Settings")
    autoCustomerGroups = []
    manufacturingCustomerGroups = []
    if logisticSettings.auto_customer_groups:
        for groups in logisticSettings.auto_customer_groups:
            autoCustomerGroups.append(groups.get("customer_group"))
    if logisticSettings.manufacturing_customer_groups:
        for groups in logisticSettings.manufacturing_customer_groups:
            manufacturingCustomerGroups.append(groups.get("customer_group"))
    if customerGroup in autoCustomerGroups and customerCity:
        warehouses = frappe.get_list(
            "Warehouse",
            filters={
                "warehouse_type": ["not in", ["Transit", "Manufacturing"]],
                "company": customerCompany,
                "city": customerCity,
            },
            fields=["name"],
        )
        return [(w["name"],) for w in warehouses]
    elif customerCity is None:
        frappe.throw("City is not specified for the customer.")
    elif customerGroup in manufacturingCustomerGroups:
        warehouses = frappe.get_list(
            "Warehouse",
            filters={
                "warehouse_type": ["In", ["Transit", "Manufacturing"]],
                "company": customerCompany,
            },
            fields=["name"],
        )
        return [(w["name"],) for w in warehouses]
    else:
        warehouses = frappe.get_list(
            "Warehouse",
            fields=["name"],
        )
        return [(w["name"],) for w in warehouses]
