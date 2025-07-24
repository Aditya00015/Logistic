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