// Copyright (c) 2024, Sanskar Technolab and contributors
// For license information, please see license.txt


frappe.ui.form.on('Cash Collection', {
  refresh: function (frm) {
    frm.set_query('party_type', () => ({
      filters: [
        [
          'name',
          'in',
          ['Driver', 'Customer', 'Supplier', 'Sales Person', 'Employee']
        ]
      ]
    }))
  }
})
