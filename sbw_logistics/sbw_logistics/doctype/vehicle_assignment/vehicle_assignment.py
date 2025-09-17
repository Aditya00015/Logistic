import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, now, get_datetime, time_diff_in_hours


class VehicleAssignment(Document):
    def validate(self):
        self.check_assignment_vehicle()
        if self.start_odometer_value is not None and self.end_odometer_value is not None:
            if int(self.end_odometer_value) < int(self.start_odometer_value):
                frappe.throw(
                    "End Odometer Value cannot be less than Start Odometer Value."
                )

        if self.workflow_state == "Journey Started" and not int(self.start_odometer_value):
            frappe.throw(
                "Please enter Start Odometer Value before starting the journey."
            )

        if self.workflow_state == "Journey Ended" and not int(self.end_odometer_value):
            frappe.throw("Please enter End Odometer Value before ending the journey.")

        self.handle_workflow_actions()

    def check_assignment_vehicle(self):
        if not self.driver:
            return

        existing = frappe.db.get_value(
            "Vehicle Assignment",
            {
                "driver": self.driver,
                "workflow_state": ["in", ["Requested", "Approved", "Journey Started"]],
                "docstatus": ["<", 2],  # Ignore canceled records
            },
            ["name", "vehicle"],
            as_dict=True,
        )

        if existing and existing.name != self.name:
            frappe.throw(
                f"Driver <b>{self.driver_name}</b> is already assigned to another vehicle: "
                f"<b>{existing.vehicle}</b>. Please end the existing trip before assigning a new one."
            )

    def handle_workflow_actions(self):
        if self.workflow_state == "Requested":
            frappe.db.set_value("Vehicle", self.vehicle, "custom_status", "Requested")
            frappe.db.commit()

        if self.workflow_state == "Approved":
            employee = frappe.db.get_value("Driver", self.driver, "employee")
            frappe.db.set_value("Vehicle", self.vehicle, "employee", employee)
            frappe.db.set_value(
                "Vehicle", self.vehicle, "custom_employee_name", self.driver_name
            )
            frappe.db.set_value("Vehicle", self.vehicle, "custom_status", "Occupied")
            frappe.db.commit()

        if self.workflow_state == "Rejected":
            frappe.db.set_value("Vehicle", self.vehicle, "custom_status", "Available")
            frappe.db.commit()

        if self.workflow_state == "Journey Started" and not self.start_log_created:

            if not self.start_on:
                self.start_on = now_datetime()

            self.create_vehicle_log_entry(
                odometer=int(self.start_odometer_value),
                last_odometer=self.get_last_odometer(),
                type="Start",
            )
            self.start_log_created = 1
            self.update_vehicle_status("Occupied")
            frappe.db.set_value("Driver", self.driver, "status", "On Delivery")
            frappe.db.commit()

        elif self.workflow_state == "Journey Ended" and not self.end_log_created:
            if not self.end_on:
                self.end_on = now_datetime()

            self.total_distance = int(self.end_odometer_value) - int(self.start_odometer_value)
            self.trip_duration = self.calculate_duration()

            self.create_vehicle_log_entry(
                odometer=int(self.end_odometer_value),
                last_odometer=int(self.start_odometer_value),
                type="End",
            )
            self.end_log_created = 1
            self.update_vehicle_status("Available")

            frappe.db.set_value("Vehicle", self.vehicle, "employee", "")
            frappe.db.set_value("Vehicle", self.vehicle, "custom_employee_name", "")
            frappe.db.set_value("Driver", self.driver, "status", "Active")
            frappe.db.commit()

    def update_vehicle_status(self, status):
        frappe.db.set_value("Vehicle", self.vehicle, "custom_status", status)
        frappe.db.commit()

    def get_last_odometer(self):
        return frappe.db.get_value("Vehicle", self.vehicle, "last_odometer") or 0

    def calculate_duration(self):
        start = get_datetime(self.start_on)
        end = get_datetime(self.end_on)
        return int(time_diff_in_hours(end, start))

    def create_vehicle_log_entry(self, odometer, last_odometer, type):
        employee = frappe.db.get_value("Driver", self.driver, "employee")
        if not employee:
            frappe.throw("Driver is not linked with any Employee.")

        log = frappe.new_doc("Vehicle Log")
        log.license_plate = self.vehicle
        log.employee = employee
        log.custom_type = "Odometer"
        log.date = now()
        log.odometer = odometer
        log.custom_vehicle_assignment = self.name
        log.last_odometer_value = last_odometer
        log.insert(ignore_permissions=True)
        log.submit()
        frappe.db.commit()
