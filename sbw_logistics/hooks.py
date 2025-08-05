app_name = "sbw_logistics"
app_title = "Sbw Logistics"
app_publisher = "Sanskar Technolab"
app_description = "Custom App for Logistics"
app_email = "ujjmee2279@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "sbw_logistics",
# 		"logo": "/assets/sbw_logistics/logo.png",
# 		"title": "Sbw Logistics",
# 		"route": "/sbw_logistics",
# 		"has_permission": "sbw_logistics.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/sbw_logistics/css/raven.bundle.css"
# app_include_js = "/assets/sbw_logistics/js/sbw_logistics.js"

# include js, css files in header of web template
# web_include_css = "/assets/sbw_logistics/css/sbw_logistics.css"
# web_include_js = "/assets/sbw_logistics/js/sbw_logistics.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "sbw_logistics/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
    "Vehicle": "public/js/vehicle.js",
    "Vehicle Log": "public/js/vehicle_log.js",
    "Warehouse": "public/js/customWarehouse.js",
    "Sales Order": "public/js/salesOrder.js",
    "Delivery Note": "public/js/deliveryNote.js",
}

# doctype_list_js = {"Warehouse": "public/js/customWarehouse.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "sbw_logistics/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "sbw_logistics.utils.jinja_methods",
# 	"filters": "sbw_logistics.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "sbw_logistics.install.before_install"
# after_install = "sbw_logistics.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "sbw_logistics.uninstall.before_uninstall"
# after_uninstall = "sbw_logistics.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "sbw_logistics.utils.before_app_install"
# after_app_install = "sbw_logistics.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "sbw_logistics.utils.before_app_uninstall"
# after_app_uninstall = "sbw_logistics.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "sbw_logistics.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
    # "Sales Order": "sbw_logistics.public.py.salesOrder.customSalesOrder",
    "Warehouse": "sbw_logistics.public.py.customWarehouse.CustomWarehouse",
    # "Vehicle Log": "sbw_logistics.public.py.vehicle_log.CustomVehicleLog"
    # "Pricing Rule": "sbw_logistics.public.py.pricingRule.customPricingRule",
}

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }
doc_events = {
    "Vehicle": {
        "after_insert": "sbw_logistics.public.py.vehicle.enqueue_warehouse_creation",
         "on_update": "sbw_logistics.public.py.vehicle.on_update",
         "validate": "sbw_logistics.public.py.vehicle.validate_vehicle_status",
    },
    "Sales Order": {
        "on_submit": "sbw_logistics.public.py.salesOrder.SalesOrderSubmission",
        "validate": "sbw_logistics.public.py.salesOrder.salesOrderValidation",
    },
    # "Vehicle Log":{
    #     "validate":"sbw_logistics.public.py.vehicle_log.updatefuelprice"
    # }
}


# Scheduled Tasks
# ---------------

scheduler_events = {
    "cron": {
        "0 6 * * *": [
            "sbw_logistics.sbw_logistics.doctype.order_delivery_trip.order_delivery_trip.update_driver_status_by_availability"
        ],
        "0 7 * * *": [
            "sbw_logistics.sbw_logistics.doctype.order_delivery_trip.order_delivery_trip.auto_create_order_delivery_trip"
        ],
    }
    # "all": [
    # 	"sbw_logistics.tasks.all"
    # ],
    # "daily": [
    # 	"sbw_logistics.tasks.daily"
    # ],
    # "hourly": [
    # 	"sbw_logistics.tasks.hourly"
    # ],
    # "weekly": [
    # 	"sbw_logistics.tasks.weekly"
    # ],
    # "monthly": [
    # 	"sbw_logistics.tasks.monthly"
    # ],
}

# Testing
# -------

# before_tests = "sbw_logistics.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "sbw_logistics.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "sbw_logistics.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["sbw_logistics.utils.before_request"]
# after_request = ["sbw_logistics.utils.after_request"]

# Job Events
# ----------
# before_job = ["sbw_logistics.utils.before_job"]
# after_job = ["sbw_logistics.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"sbw_logistics.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }
fixtures = [
    {
        "dt": "Role",
        "filters": [
            [
                "role_name",
                "in",
                ["Delivery User ERP", "Delivery Manager", "Delivery User"],
            ]
        ],
    },
    {
        "dt": "Custom DocPerm",
        "filters": [
            ["role", "in", ["Delivery User ERP", "Delivery Manager", "Delivery User"]]
        ],
    },
    {
        "dt": "Property Setter",
        "filters": [["module", "=", "Sbw Logistics"]],
    },
      {
        "dt": "Workflow",
        "filters": [["workflow_name", "in", ["Vehicle Assignment"]]]
    },
    {
        "dt": "Workflow Action Master",
    },
    {
        "dt": "Workflow State",
    },
]
