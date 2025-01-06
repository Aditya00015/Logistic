frappe.ui.form.on("Sales Order", {
    customer: function (frm) {
        if (frm.doc.customer.length > 0) {
            frm.call("customerBasedWarehouse").then((r) => {
                if (r.message.filters) {
                    frm.set_query("set_warehouse", function () {
                        return {
                            filters: r.message.filters
                        };
                    });
                }
                else {
                    return
                }
            })
        }
        else {
            return
        }
    },
    refresh: function (frm) {
        frm.call("updateAdvanceHistory");
        frm.add_custom_button(__('Advance Entry'), function () {
            frappe.call({
                method: "sbw_logistics.public.py.salesOrder.get_advance_details",
                args: {
                    "name": frm.doc.name
                },
                callback: function (response) {
                    const advance_amount = response.message || 0;

                    let d = new frappe.ui.Dialog({
                        title: 'Enter Amount',
                        fields: [

                            {
                                label: 'Customer',
                                fieldname: 'customer',
                                fieldtype: 'Link',
                                options: 'Customer',
                                default: frm.doc.customer,
                                read_only: 1
                            },
                            {
                                label: 'Sales Person',
                                fieldname: 'sales_person',
                                fieldtype: 'Link',
                                options: 'Sales Person',
                                default: frm.doc.custom_sales_person,
                                read_only: 1
                            },
                            {
                                label: 'Mode Of Payment',
                                fieldname: 'mode_of_payment',
                                fieldtype: 'Link',
                                options: 'Mode of Payment'
                            },
                            {
                                label: 'Till Date Advance Amount',
                                fieldname: 'advance_amount',
                                fieldtype: 'Data',
                                default: advance_amount,
                                read_only: 1
                            },
                            {
                                label: 'Amount',
                                fieldname: 'amount',
                                fieldtype: 'Data',
                                onchange: (event) => {
                                    const advancedAmountField = d.fields.find(field => field.fieldname === "advance_amount");
                                    if (advancedAmountField) {
                                        const enteredAmount = parseInt(event.target.value) || 0;
                                        const advancedAmount = parseInt(advancedAmountField.default) || 0;
                                        if (frm.doc.rounded_total < enteredAmount + advancedAmount) {
                                            const errorMessage = "Advance amount cannot exceed the Rounded total";
                                            const amountField = d.fields_dict.amount.$wrapper;
                                            amountField.find('.amount-description').remove();
                                            amountField.append(`<div class="text-danger amount-description">${errorMessage}</div>`);
                                        } else {
                                            const amountField = d.fields_dict.amount.$wrapper;
                                            amountField.find('.amount-description').remove();
                                        }
                                    }
                                }
                            },
                            {
                                label: 'OTP',
                                fieldname: 'otp',
                                fieldtype: 'Data',
                                hidden: 1,
                                onchange: (event) => {
                                    frappe.call({
                                        method: "silverblue_otp.py.send_otp_for_register.verify_advance_payment",
                                        args: {
                                            otp: parseInt(event.target.value),
                                            doctype: "Customer",
                                            customerName: frm.doc.customer,
                                            date: formattedDate
                                        },
                                        callback: (r) => {
                                            const otpInputWrapper = d.fields_dict.otp.$input_wrapper;
                                            otpInputWrapper.find('.otp-message').remove();
                                            if (r.message && r.message === true) {
                                                otpInputWrapper.find('.otp-timer').remove();
                                                const otpSuccessMessage = $('<div class="otp-message text-primary text-center" style="margin-top: 5px;">OTP Matched!</div>');
                                                otpInputWrapper.append(otpSuccessMessage);
                                                d.enable_primary_action()
                                            } else {
                                                const otpSuccessMessage = $('<div class="otp-message text-primary text-center" style="margin-top: 5px;">OTP Didn`t Match!</div>');
                                                otpInputWrapper.append(otpSuccessMessage);
                                            }
                                        }
                                    });

                                }
                            }
                        ],
                        size: 'small',
                        primary_action_label: 'Make',
                        secondary_action_label: 'Send OTP',
                        primary_action(values) {
                            frappe.call({
                                method: "sbw_logistics.public.py.salesOrder.create_advance_entry",
                                args: {
                                    "doctype": frm.doc.doctype,
                                    "name": frm.doc.name,
                                    "grand_total": frm.doc.rounded_total,
                                    "sales_person": values.sales_person,
                                    "customer": values.customer,
                                    "mode_of_payment": values.mode_of_payment,
                                    "advance_amount": values.amount,
                                    "customer_name": frm.doc.customer_name,

                                },
                                callback: (r) => frappe.msgprint(r.message)
                            });
                            d.hide();
                        },
                        secondary_action() {
                            if (d.fields_dict.otp.df.hidden === 1) {
                                d.fields_dict.otp.df.hidden = 0;
                                d.fields_dict.otp.refresh();
                                const otpInputWrapper = d.fields_dict.otp.$input_wrapper;
                                otpInputWrapper.find('.otp-timer').remove();
                                const timerElement = $('<div class="otp-timer text-primary text-center" style="margin-top: 5px;">Time remaining: 180s</div>');
                                otpInputWrapper.append(timerElement);
                                let remainingTime = 180;
                                const interval = setInterval(() => {
                                    remainingTime--;
                                    timerElement.text(`Time remaining: ${remainingTime}s`);
                                    if (remainingTime <= 0) {
                                        clearInterval(interval);
                                        timerElement.text("Time expired. Please request a new OTP.");
                                    }
                                }, 1000);
                                frappe.call({
                                    method : "silverblue_otp.py.send_otp_for_register.send_otp_via_email",
                                    args: {
                                        receiverEmail : "ujjwal@sanskartechnolab.com",
                                        CustomerName : frm.doc.customer,
                                        AdvanceAmount : d.fields_dict.amount.last_value,
                                        doctype : "Customer"
                                    }
                                })
                            }
                        }
                    });
                    d.disable_primary_action();
                    d.show();
                }
            });
        }, __("Utilities"));
    }

})


function convertToIST(date) {
    let istOffset = 5.5 * 60;
    let localTime = new Date(date.getTime() + (istOffset * 60000));
    let formattedDate = localTime.toISOString().slice(0, 19).replace("T", " ");
    return formattedDate;
}
let date = new Date();
let formattedDate = convertToIST(date);
