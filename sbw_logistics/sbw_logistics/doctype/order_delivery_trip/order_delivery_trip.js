// Copyright (c) 2024, Sanskar Technolab and contributors
// For license information, please see license.txt
const subdivisionMap = {
  AN: 'Andaman and Nicobar Islands',
  AP: 'Andhra Pradesh',
  AR: 'Arunachal Pradesh',
  AS: 'Assam',
  BR: 'Bihar',
  CG: 'Chhattisgarh',
  CH: 'Chandigarh',
  DH: 'Dadra and Nagar Haveli and Daman and Diu',
  DL: 'Delhi',
  GA: 'Goa',
  GJ: 'Gujarat',
  HP: 'Himachal Pradesh',
  HR: 'Haryana',
  JH: 'Jharkhand',
  JK: 'Jammu and Kashmir',
  KA: 'Karnataka',
  KL: 'Kerala',
  LA: 'Ladakh',
  LD: 'Lakshadweep',
  MH: 'Maharashtra',
  ML: 'Meghalaya',
  MN: 'Manipur',
  MP: 'Madhya Pradesh',
  MZ: 'Mizoram',
  NL: 'Nagaland',
  OD: 'Odisha',
  PB: 'Punjab',
  PY: 'Puducherry',
  RJ: 'Rajasthan',
  SK: 'Sikkim',
  TN: 'Tamil Nadu',
  TR: 'Tripura',
  TS: 'Telangana',
  UK: 'Uttarakhand',
  UP: 'Uttar Pradesh',
  WB: 'West Bengal'
}

frappe.ui.form.on('Order Delivery Trip', {
  refresh(frm) {


    if (frm.doc.warehouse) {
      // Warehouse is selected → fetch its custom_location
      frappe.db.get_value('Warehouse', frm.doc.warehouse, 'custom_location')
        .then(r => {
          if (r.message && r.message.custom_location) {
            const location = r.message.custom_location;

            // Apply filters WITH location
            frm.set_query("vehicle", () => ({
              filters: {
                custom_status: "Available",
                location: location
              }
            }));

            frm.set_query("driver", () => ({
              filters: {
                status: "Active",
                custom_location: location
              }
            }));
          }
        });
    } else {
      // Warehouse is cleared → apply default filters WITHOUT location
      frm.set_query("vehicle", () => ({
        filters: {
          custom_status: "Available"
        }
      }));

      frm.set_query("driver", () => ({
        filters: {
          status: "Active"
        }
      }));
    }

    if (frm.doc.docstatus === 0) {
      frm.add_custom_button(
        __('Sales Order'),
        () => {
          erpnext.utils.map_current_doc({
            method:
              'sbw_logistics.sbw_logistics.doctype.order_delivery_trip.order_delivery_trip.fetch_sales_order',
            source_doctype: 'Sales Order',
            target: frm,
            date_field: 'posting_date',
            setters: {
              // company: frm.doc.company,
              customer_name: undefined,
              set_warehouse: frm.doc.warehouse,
              delivery_date: undefined
            },
            get_query_filters: {
              docstatus: 1,
              company: frm.doc.company,
              set_warehouse: frm.doc.warehouse,
              delivery_date: ['<=', frappe.datetime.get_today()],
              delivery_status: ['in', ['Not Delivered', 'Partially Delivered']]
            }
          })
        },
        __('Get Orders from')
      )
    }
    frm.call('syncTotals').then(frm.refresh_field('delivery_order'))
    if (!frm.is_new()) {
      frm.add_custom_button('Optimize Route', () => {
        frappe.call({
          method:
            'sbw_logistics.sbw_logistics.doctype.order_delivery_trip.order_delivery_trip.optimize_route',
          args: {
            docname: frm.doc.name
          },
          freeze: true,
          freeze_message: 'Optimizing the route....',
          callback: function (r) {
            if (r.message) {
              frappe.msgprint({
                title: __('Success'),
                message: __('Route optimized successfully'),
                indicator: 'success'
              })
              frm.reload_doc()
            } else {
              frappe.msgprint({
                title: __('Error'),
                message: __('Error optimizing route'),
                indicator: 'error'
              })
            }
          }
        })
      })
    }

    frm.trigger('warehouse');




  },
  warehouse(frm) {
    
    if (frm.doc.warehouse) {
      
      // Warehouse is selected → fetch its custom_location
      frappe.db.get_value('Warehouse', frm.doc.warehouse, 'custom_location')
        .then(r => {
          if (r.message && r.message.custom_location) {
            const location = r.message.custom_location;

            // Apply filters WITH location
            frm.set_query("vehicle", () => ({
              filters: {
                custom_status: "Available",
                location: location
              }
            }));

            frm.set_query("driver", () => ({
              filters: {
                status: "Active",
                custom_location: location
              }
            }));
          } else {
            frappe.msgprint("Selected warehouse has no location defined.");
          }
        });
    } else {
      // Warehouse is cleared → apply default filters WITHOUT location
      frm.set_query("vehicle", () => ({
        filters: {
          custom_status: "Available"
        }
      }));

      frm.set_query("driver", () => ({
        filters: {
          status: "Active"
        }
      }));
    }
  },
  company(frm) {
    if (frm.doc.company.length > 0) {
      frm.set_query('warehouse', function () {
        return {
          filters: {
            company: frm.doc.company,
            warehouse_type: ['not in', 'Transit', 'Manufacturing']
          }
        }
      })
    }
  },
  warehouse_state(frm) {
    let abbreviation = null
    for (let [abbr, state_name] of Object.entries(subdivisionMap)) {
      if (state_name === frm.doc.warehouse_state) {
        abbreviation = abbr
        break
      }
    }
    if (abbreviation) {
      frm.set_value('state_alias', abbreviation)
      frm.refresh_field('state_alias')
    } else {
      frappe.msgprint({
        title: __('Error'),
        message: __('State not found in the map'),
        indicator: 'red'
      })
    }
  }
})
