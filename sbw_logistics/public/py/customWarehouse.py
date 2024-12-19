import requests
import frappe
from erpnext.stock.doctype.warehouse.warehouse import Warehouse

class CustomWarehouse(Warehouse):       
    
    # Based on Address get the coords
    @frappe.whitelist()
    def getLatLng(self):
        result = {}
        entireAddress = f"{self.address_line_1 or ''} + {self.address_line_2 or ''} + {self.city or ''} + {self.state or ''} + {self.pin or ''}"
        API_URL = "https://api.olamaps.io/places/v1/autocomplete"
        Params = {"input" : entireAddress, "api_key" : "dCTUhl5XhWrN4qSNA24vwJpuXLQutlQs0BFR73kQ"}
        apiResponse = requests.get(url=API_URL, params=Params).json()
        if apiResponse.get("status") == "FAILURE":
            return frappe.throw(f"{apiResponse.get("error_message")}")
        else:
            data = apiResponse.get("predictions")[0].get("geometry")
            self.custom_latitude = data.get("location").get("lat") or ""
            self.custom_longitude = data.get("location").get("lng") or ""
            self.save()
            frappe.db.commit()
            return result