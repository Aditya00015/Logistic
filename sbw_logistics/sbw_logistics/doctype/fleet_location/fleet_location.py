import frappe, requests
from frappe.utils.nestedset import NestedSet
from padmavati_crm.controllers.olaCreds import olaCreds


class FleetLocation(NestedSet):
    def after_insert(self):
        self.autoFetchCoords()

    @frappe.whitelist()
    def getLatLng(self):
        result = {}
        entireAddress = f"{self.address_line1 or ''} + {self.address_line2 or ''} + {self.city or ''} + {self.state or ''} + {self.pincode or ''}"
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
            self.latitude = data.get("location", {}).get("lat", "")
            self.longitude = data.get("location", {}).get("lng", "")
            self.save()
            frappe.db.commit()
            return result





    def autoFetchCoords(self):
        entireAddress = " ".join(
            filter(
                None,
                [
                    self.address_line1,
                    self.address_line2,
                    self.city,
                    self.state,
                    self.pincode,
                ],
            )
        )

        API_URL = f"{olaCreds().get('api_url')}/places/v1/geocode"
        Params = {
            "address": entireAddress,
            "api_key": olaCreds().get("api_key"),
        }

        try:
            apiResponse = requests.get(url=API_URL, params=Params).json()

            if apiResponse.get("status") == "FAILURE":
                frappe.throw(f"{apiResponse.get('error_message')}")

            results = apiResponse.get("geocodingResults")
            if not results:
                frappe.throw("No geocoding results found for this address.")

            geometry = results[0].get("geometry", {})
            location = geometry.get("location", {})
            lat = location.get("lat")
            lng = location.get("lng")

            if lat and lng:
                self.latitude = lat
                self.longitude = lng
                self.save()
                frappe.db.commit()
            else:
                frappe.throw("Latitude and Longitude not found in API response.")

        except Exception as e:
            frappe.log_error(
                f"Geo API Error: {str(e)}", "Address Coordinate Fetch Error"
            )
            frappe.throw("There was an error fetching the coordinates.")



	

@frappe.whitelist()
def get_states():
	indian_states = [
		"Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa",
		"Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
		"Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
		"Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana",
		"Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
		"Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
		"Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
	]
	return indian_states