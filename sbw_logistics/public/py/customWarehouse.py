import requests
import frappe
from erpnext.stock.doctype.warehouse.warehouse import Warehouse
from padmavati_crm.controllers.olaCreds import olaCreds


#     @frappe.whitelist()
#     def getLatLng(self):
#         result = {}
#         entireAddress = f"{self.address_line_1 or ''} {self.address_line_2 or ''} {self.city or ''} {self.state or ''} {self.pin or ''}"
#         API_URL = f"{olaCreds().get('api_url')}/places/v1/geocode"
#         Params = {
#             "address": entireAddress,
#             "api_key": olaCreds().get("api_key"),
#         }
#         apiResponse = requests.get(url=API_URL, params=Params).json()

#         if apiResponse.get("status") == "FAILURE":
#             frappe.throw(f"{apiResponse.get('error_message')}")
#         else:
#             data = apiResponse.get("geocodingResults")[0].get("geometry")
#             self.custom_latitude = data.get("location", {}).get("lat", "")
#             self.custom_longitude = data.get("location", {}).get("lng", "")
#             self.save()
#             frappe.db.commit()
#             return result
class CustomWarehouse(Warehouse):
    pass


@frappe.whitelist()
def geocode_warehouse_address(address_line_1=None, address_line_2=None, city=None, state=None, pin=None):
    """
    Returns {'latitude': <lat>, 'longitude': <lng>, 'address': '<joined address>'}
    Does NOT save the Warehouse doc.
    """
    entire_address = " ".join(
        part.strip() for part in [address_line_1 or "", address_line_2 or "", city or "", state or "", pin or ""] if part and part.strip()
    ).strip()

    if not entire_address:
        frappe.throw("No address provided for geocoding.")

    API_URL = f"{olaCreds().get('api_url')}/places/v1/geocode"
    params = {
        "address": entire_address,
        "api_key": olaCreds().get("api_key"),
    }

    try:
        resp = requests.get(API_URL, params=params, timeout=10)
        resp.raise_for_status()
        api_response = resp.json()
    except Exception as e:
        frappe.throw(f"Error contacting geocode API: {e}")

    if api_response.get("status") == "FAILURE":
        # show error from provider
        frappe.throw(api_response.get("error_message") or "Geocoding failed.")
    
    geocoding_results = api_response.get("geocodingResults") or []
    if not geocoding_results:
        frappe.throw("No geocoding results found.")

    geometry = geocoding_results[0].get("geometry", {})
    location = geometry.get("location", {}) or {}
    lat = location.get("lat")
    lng = location.get("lng")

    if lat is None or lng is None:
        frappe.throw("No latitude/longitude returned from geocoding API.")

    return {"latitude": lat, "longitude": lng, "address": entire_address}
