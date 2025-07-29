import frappe
from frappe.model.document import Document
from datetime import datetime, timedelta
import mimetypes
from frappe import _
from frappe.utils import nowdate
 
 
 
 
# Create Cash Collection
@frappe.whitelist()
def create_advance_entry(
    doctype=None,
    name=None,
    # sales_person=None,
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
        # sales_person=sales_person,
        grand_total=grand_total,
        customer=customer,
        mode_of_payment=mode_of_payment,
        advance_amount=advance_amount,
        customer_name=customer_name,
        otp_verified="1",
    )
 
 
 
def process_advance_entry(
    doctype,
    name,
    grand_total,
    customer,
    mode_of_payment,
    advance_amount,
    customer_name,
    otp_verified,
):
    # Create and insert the "Cash Collection" entry first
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
            "remark": f"Amount INR {advance_amount} received from {customer_name} \n Amount INR {advance_amount} against Delivery Note {name}",
            "outstanding_amount": float(grand_total) - float(advance_amount),
            
        }
    )
 
    try:
        advance_entry.insert()
        frappe.db.commit()
 
        # Now attach the file after the document is inserted and has a name
        files = frappe.request.files
        if "file" in files:
            file = files["file"]
            content = file.stream.read()
            filename = file.filename
            filetype = mimetypes.guess_type(filename)[0]
 
            allowed_filetypes = ["image/jpeg", "image/png"]
            if filetype not in allowed_filetypes:
                frappe.throw(_("Only JPG and PNG files are allowed."))
 
            frappe.get_doc({
                "doctype": "File",
                "file_name": filename,
                "attached_to_doctype": "Cash Collection",
                "attached_to_name": advance_entry.name,
                "content": content,
                "is_private": 0,
            }).save()
 
        advance_entry.submit()
        advance_entry.db_set("submitted_on", nowdate(), update_modified=False)
 
        frappe.logger().info(f"New Cash Collection created and submitted for {name}.")
 
    except Exception as e:
        frappe.logger().error(f"Error creating Cash Collection: {str(e)}")
        frappe.throw(f"An error occurred: {str(e)}")
 