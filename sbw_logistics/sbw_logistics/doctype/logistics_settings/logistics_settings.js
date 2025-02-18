// Copyright (c) 2024, Sanskar Technolab and contributors
// For license information, please see license.txt

frappe.ui.form.on('Logistics Settings', {
  refresh (frm) {
    frm.set_query('auto_customer_groups', function () {
      return {
        filters: {
          custom_is_lead_group: 1
        }
      }
    })
    frm.set_query('manufacturing_customer_groups', function () {
      return {
        filters: {
          custom_is_lead_group: 1
        }
      }
    })
  }
})
