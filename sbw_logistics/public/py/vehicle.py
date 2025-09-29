import frappe

def create_warehouse_async(vehicle_name, company,custom_warehouse_type=None):
    try:
        warehouse_name = f"{vehicle_name} - {company}-In-Transit"
        
        if not frappe.db.exists("Warehouse", warehouse_name):
            warehouse_doc = frappe.get_doc({
                "doctype": "Warehouse",
                "warehouse_name": vehicle_name,
                "company": company,
                "warehouse_type":custom_warehouse_type,
                "is_group": 0,
            })
            warehouse_doc.insert(ignore_permissions=True)
        else:
            frappe.msgprint(f"Warehouse '{warehouse_name}' already exists.")
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Error Creating Warehouse")
        frappe.msgprint(f"Failed to create warehouse: {str(e)}")


def validate_vehicle_status(doc, method):
    if not doc.employee:
        doc.custom_status = "Available"
    elif doc.employee:
        doc.custom_status = "Occupied"

    if doc.custom_status == "Occupied" and doc.employee:
        existing = frappe.db.exists(
            "Vehicle",
            {
                "employee": doc.employee,
                "custom_status": ["in", ["Available", "Occupied"]],
                "name": ["!=", doc.name]
            }
        )

        if existing:
            employee_name = frappe.db.get_value("Employee", doc.employee, "employee_name")
            frappe.throw(
                f"Employee <b>{employee_name}</b> is already assigned to another vehicle."
            )

def enqueue_warehouse_creation(doc, method):
    if doc.custom_for_delivery == 1:
        frappe.enqueue(
            'sbw_logistics.public.py.vehicle.create_warehouse_async',
            vehicle_name=doc.name,
            company=doc.custom_company,
            custom_warehouse_type=doc.custom_warehouse_type,
            queue='long'  
        )


@frappe.whitelist()
def get_driver_employees():
    # Get employee IDs from the Driver Doctype
    employee_list = frappe.db.get_all("Driver", filters={"status": "Active"}, fields=["employee"])
    return [emp.employee for emp in employee_list if emp.employee]

def on_update(doc, method=None):
    if doc.custom_status == "Available":
        # Find the most recent ODT where this vehicle was used
        odt = frappe.db.get_all("Order Delivery Trip", filters={
            "vehicle": doc.name,
            "status": "Completed",
            "docstatus": 1
        }, order_by="modified desc", limit=1)

        if odt:
            odt_doc = frappe.get_doc("Order Delivery Trip", odt[0].name)
            driver_name = odt_doc.driver

            # Get driver status
            driver_status = frappe.db.get_value("Driver", driver_name, "status")
            if driver_status == "On Delivery":
                frappe.db.set_value("Driver", driver_name, "status", "Active")
                frappe.msgprint(f"Driver {driver_name} status set to Active.")