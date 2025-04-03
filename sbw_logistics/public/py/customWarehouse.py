import requests
import frappe
from erpnext.stock.doctype.warehouse.warehouse import Warehouse
from padmavati_crm.controllers.olaCreds import olaCreds


class CustomWarehouse(Warehouse):
    @frappe.whitelist()
    def getLatLng(self):
        result = {}
        entireAddress = f"{self.address_line_1 or ''} {self.address_line_2 or ''} {self.city or ''} {self.state or ''} {self.pin or ''}"
        API_URL = f"{olaCreds().get('api_url')}/places/v1/geocode"
        Params = {
            "address": entireAddress,
            "api_key": olaCreds().get("api_key"),
        }
        apiResponse = requests.get(url=API_URL, params=Params).json()

        if apiResponse.get("status") == "FAILURE":
            frappe.throw(f"{apiResponse.get('error_message')}")
        else:
            data = apiResponse.get("geocodingResults")[0].get("geometry")
            self.custom_latitude = data.get("location", {}).get("lat", "")
            self.custom_longitude = data.get("location", {}).get("lng", "")
            self.save()
            frappe.db.commit()
            return result
