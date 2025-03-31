frappe.ui.form.on("Cash Collection Tool", {
    before_save: function (frm) {
      handleEmployeesData(frm);
    },
  
    on_submit: function (frm) {
      handleEmployeesData(frm);
    },
  
    refresh: function (frm) {
      frm.selectedPayCheckboxes = frm.selectedPayCheckboxes || new Set();
      frm.modifiedPayAmounts = frm.modifiedPayAmounts || {};
  
      if (frm.is_new()) {
        frm.fields_dict.employees_html.html("");
        frm.selectedPayCheckboxes.clear();
        frm.modifiedPayAmounts = {};
      } else {
        frm.fields_dict.employees_html.html(frm.doc.employees_data || "");
      }
      const wrapper = frm.fields_dict.employees_html.$wrapper;
      if (!frm.is_new()) {
        wrapper.find(".pay-amount").each(function () {
          const row = $(this).closest("tr");
          const cashCollectionName = row.find(".cash-collection-name").val();
  
          if (frm.modifiedPayAmounts[cashCollectionName] !== undefined) {
            $(this).val(frm.modifiedPayAmounts[cashCollectionName]);
          }
        });
      }
  
      frm.call("get_employee_id").then((r) => {
        if (r.message) {
          frm.set_value("employee", r.message.employee_id);
          frm.set_value("employee_designation", r.message.designation);
        }
      });
  
      if (frm.doc.from_employee) {
        frm.trigger("from_employee");
      }
  
      const isSubmitted = frm.doc.docstatus === 1;
      frm.toggle_display("employees_html", !isSubmitted);
      frm.toggle_display("employees_data", isSubmitted);
  
      if (!frm.is_new() && frm.doc.docstatus === 0) {
        const wrapper = frm.fields_dict.employees_html.$wrapper;
        wrapper.find(".generate-otp-btn").remove();
        if (!wrapper.find(".generate-otp-btn").length) {
          addOtpButton(frm);
        }
      }
  
      attachCheckboxListeners(frm);
    },
  
    from_employee: function (frm) {
      if (!frm.is_new()) return;
  
      frm.fields_dict.employees_html.html(`
              <table id="custom-data-table" class="table table-bordered">
                  <thead>
                      <tr>
                          <th>Sales Person</th>
                          <th>Cash Collection</th>
                          <th>Transaction Date</th>
                          <th>Mode Of Payment</th>
                          <th>Advance Amount</th>
                          <th>Grand Total</th>
                          <th>Collected Amt</th>
                          <th>Pay</th>
                      </tr>
                  </thead>
                  <tbody></tbody>
              </table>
          `);
  
      frappe.call({
        method:
          "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.get_cash_collections",
        args: { from_employee: frm.doc.from_employee },
        callback: function (response) {
          const data = response.message || [];
          const tableBody = document.querySelector("#custom-data-table tbody");
  
          data.forEach((row) => {
            const rowHtml = `
                          <tr>
                              <td><input type="text" class="form-control" value="${
                                row.receiver || ""
                              }" readonly></td>
                              <td><input type="text" class="form-control cash-collection-name" value="${
                                row.name || 0
                              }" readonly></td>
                              <td><input type="date" class="form-control" value="${
                                row.posting_date || ""
                              }" readonly></td>
                              <td>
                                  <select class="form-control" disabled>
                                      ${["Cash", "Card", "Online"]
                                        .map(
                                          (opt) =>
                                            `<option value="${opt}" ${
                                              row.mode_of_payment === opt
                                                ? "selected"
                                                : ""
                                            }>${opt}</option>`
                                        )
                                        .join("")}
                                  </select>
                              </td>
                              <td><input type="number" class="form-control advance-amount" value="${
                                row.amount || 0
                              }" readonly></td>
                              <td><input type="number" class="form-control" value="${
                                row.grand_total || 0
                              }" readonly></td>
                              <td><input type="number" class="form-control pay-amount" value="${
                                row.amount || ""
                              }" ></td>
                              <td><input type="checkbox" class="pay-checkbox" data-name="${
                                row.name
                              }" ${row.settled ? "checked" : ""}></td>
                          </tr>
                      `;
            tableBody.insertAdjacentHTML("beforeend", rowHtml);
          });
  
          attachCheckboxListeners(frm);
        },
      });
    },
  });
  
  function handleEmployeesData(frm) {
    const wrapper = frm.fields_dict.employees_html.$wrapper;
  
    wrapper.find(".pay-checkbox").each(function () {
      if (this.checked) {
        $(this).attr("checked", "checked");
      } else {
        $(this).removeAttr("checked");
      }
    });
  
    if (frm.modifiedPayAmounts) {
      wrapper.find(".pay-amount").each(function () {
        const row = $(this).closest("tr");
        const cashCollectionName = row.find(".cash-collection-name").val();
  
        if (frm.modifiedPayAmounts[cashCollectionName] !== undefined) {
          $(this).val(frm.modifiedPayAmounts[cashCollectionName]);
        }
      });
    }
  
    let updatedHtml = `
      <table id="custom-data-table" class="table table-bordered">
          <thead>
              <tr>
                  <th>Sales Person</th>
                  <th>Cash Collection</th>
                  <th>Transaction Date</th>
                  <th>Mode Of Payment</th>
                  <th>Advance Amount</th>
                  <th>Grand Total</th>
                  <th>Collected Amt</th>
                  <th>Pay</th>
              </tr>
          </thead>
          <tbody>`;
  
    wrapper.find("tr").each(function () {
      const cashCollectionName = $(this).find(".cash-collection-name").val();
  
      if (!cashCollectionName) return;
  
      const salesPerson = $(this).find("td:eq(0) input").val() || "";
      const postingDate = $(this).find("td:eq(2) input").val() || "";
      const modeOfPayment = $(this).find("td:eq(3) select").val() || "";
      const advanceAmount = $(this).find(".advance-amount").val() || "0";
      const grandTotal = $(this).find("td:eq(5) input").val() || "0";
      const payAmount = $(this).find(".pay-amount").val() || "0";
      const isChecked = $(this).find(".pay-checkbox").is(":checked")
        ? "checked"
        : "";
  
      updatedHtml += `
          <tr>
              <td><input type="text" class="form-control" value="${salesPerson}" readonly></td>
              <td><input type="text" class="form-control cash-collection-name" value="${cashCollectionName}" readonly></td>
              <td><input type="date" class="form-control" value="${postingDate}" readonly></td>
              <td>
                  <select class="form-control" disabled>
                      ${["Cash", "Card", "Online"]
                        .map(
                          (opt) =>
                            `<option value="${opt}" ${
                              modeOfPayment === opt ? "selected" : ""
                            }>${opt}</option>`
                        )
                        .join("")}
                  </select>
              </td>
              <td><input type="number" class="form-control advance-amount" value="${advanceAmount}" readonly></td>
              <td><input type="number" class="form-control" value="${grandTotal}" readonly></td>
              <td><input type="number" class="form-control pay-amount" value="${payAmount}"></td>
              <td><input type="checkbox" class="pay-checkbox" data-name="${cashCollectionName}" ${isChecked}></td>
          </tr>`;
    });
  
    updatedHtml += `</tbody></table>`;
  
    // Set the updated HTML to employees_data
    frm.set_value("employees_data", updatedHtml);
  }
  function attachCheckboxListeners(frm) {
    const wrapper = frm.fields_dict.employees_html.$wrapper;
  
    wrapper.find(".pay-checkbox").each(function () {
      this.addEventListener("change", (event) => {
        const nameKey = event.target.dataset.name;
  
        event.target.checked
          ? frm.selectedPayCheckboxes.add(nameKey)
          : frm.selectedPayCheckboxes.delete(nameKey);
        calculateTotal(frm);
      });
    });
  
    wrapper.find(".pay-amount").each(function () {
      this.addEventListener("input", (event) => {
        const row = $(event.target).closest("tr");
        const cashCollectionName = row.find(".cash-collection-name").val();
        const payAmount = event.target.value;
        console.log(payAmount);
  
        if (!frm.modifiedPayAmounts) {
          frm.modifiedPayAmounts = {};
        }
        frm.modifiedPayAmounts[cashCollectionName] = payAmount;
      });
    });
  }
  
  function calculateTotal(frm) {
    let total = 0;
    frm.fields_dict.employees_html.$wrapper
      .find(".pay-checkbox:checked")
      .each(function () {
        const row = $(this).closest("tr");
        const payAmount = parseFloat(row.find(".pay-amount").val()) || 0;
        total += payAmount;
      });
    frm.set_value("collected_amount", total);
  }
  
  function addOtpButton(frm) {
    const wrapper = frm.fields_dict.employees_html.$wrapper;
    // const wrapper = frm.doc.employees_data;
    console.log(wrapper);
    wrapper.find(".generate-otp-btn").remove();
    const otpBtn = `
          <button class="btn btn-danger btn-sm generate-otp-btn"
              data-docname="${frm.doc.doctype}"
              data-employee="${frm.doc.from_employee}"
              data-amount="${frm.doc.collected_amount}"
              data-name="${frm.doc.name}">
              Collect Amount
          </button>
      `;
  
    wrapper.append(otpBtn);
    document
      .querySelectorAll(".generate-otp-btn")
      .forEach((btn) => btn.addEventListener("click", handleOtpClick));
  }
  
  function handleOtpClick(event) {
    const btn = event.currentTarget;
    generateOtp(
      btn.dataset.docname,
      btn.dataset.employee,
      btn.dataset.amount,
      btn.dataset.name
    );
  }
  
  function generateOtp(doctype, employee, advanceAmount, name) {
    frappe.call({
      method: "silverblue_otp.py.send_otp_for_register.send_otp_via_sms",
      args: { doctype, AdvanceAmount: advanceAmount, employee },
      callback: function (response) {
        if (response.message) {
          let d = new frappe.ui.Dialog({
            title: "Enter OTP",
            fields: [
              { label: "OTP", fieldname: "otp", fieldtype: "Int", reqd: 1 },
            ],
            primary_action_label: "Verify OTP",
            primary_action: (values) =>
              verifyOtp(
                response.message[0],
                values.otp,
                advanceAmount,
                employee,
                doctype,
                d,
                name
              ),
          });
          d.show();
        } else {
          frappe.msgprint("Failed to send OTP. Please try again.");
        }
      },
    });
  }
  
  // Verify OTP & Update Cash Collection
  function verifyOtp(
    mobileNo,
    otp,
    advanceAmount,
    employee,
    doctype,
    dialog,
    name
  ) {
    frappe.call({
      method:
        "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.verify_otp",
      args: { employee, mobile_no: mobileNo, otp },
      callback: function (response) {
        if (response.message === "success") {
          frappe.msgprint("OTP Verified Successfully!");
          dialog.hide();
          createCashCollectionEntry(advanceAmount, employee, doctype, name);
          updateCashCollection();
          paidCashCollection(name);
          saveCheckedEmployeesData(name);
        } else {
          frappe.msgprint("Invalid OTP. Please try again.");
        }
      },
    });
  }
  
  // Update Cash Collection Status
  // function updateCashCollection() {
  //   let updates = [];
  
  //   setTimeout(() => {
  //     // Delay to allow UI to update checkbox state
  //     document.querySelectorAll("#custom-data-table tbody tr").forEach((row) => {
  //       const checkbox = row.querySelector(".pay-checkbox");
  //       const name = row.querySelector(".cash-collection-name").value;
  //       const settled = checkbox.checked ? 1 : 0;
  //       const advanceAmount = row.querySelector(".advance-amount").value || 0;
  //       const payAmount = row.querySelector(".pay-amount").value || 0;
  //       if (advanceAmount == payAmount) {
  //         settled = 1;
  
  //       }
  //       else{
  //         settled = 0;
  //         partially_settled=0;
  //       }
        
  //       updates.push({ name, settled });
  //     });
  
  //     frappe.call({
  //       method:
  //         "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.update_multiple_cash_collections",
  //       args: { updates },
  //       callback: function (response) {
  //         frappe.show_alert({
  //           message:
  //             response.message === "success"
  //               ? "All Cash Collections Updated Successfully!"
  //               : "Failed to Update Some Cash Collections!",
  //           indicator: response.message === "success" ? "green" : "red",
  //         });
  //       },
  //     });
  //   }, 50); // 50ms delay ensures we read the latest checkbox value
  // }
  
  function updateCashCollection() {
    let updates = [];
  
    setTimeout(() => {
      // Delay to allow UI to update checkbox state
      document.querySelectorAll("#custom-data-table tbody tr").forEach((row) => {
        const checkbox = row.querySelector(".pay-checkbox");
        const name = row.querySelector(".cash-collection-name").value;
        const advanceAmount = parseFloat(row.querySelector(".advance-amount").value) || 0;
        const payAmount = parseFloat(row.querySelector(".pay-amount").value) || 0;
  
        const settled = checkbox.checked ? 1 : 0;
  
        updates.push({ name, settled });
      });
  
      frappe.call({
        method: "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.update_multiple_cash_collections",
        args: { updates },
        callback: function (response) {
          frappe.show_alert({
            message: response.message === "success"
              ? "All Cash Collections Updated Successfully!"
              : "Failed to Update Some Cash Collections!",
            indicator: response.message === "success" ? "green" : "red",
          });
        },
      });
    }, 50);
  }
  
  
  
  
  function saveCheckedEmployeesData(name) {
    let updatedHtml = `
      <table id="checked-data-table" class="table table-bordered">
        <thead>
          <tr>
            <th>Sales Person</th>
            <th>Cash Collection</th>
            <th>Transaction Date</th>
            <th>Mode Of Payment</th>
            <th>Advance Amount</th>
            <th>Grand Total</th>
            <th>Collected Amt</th>
          </tr>
        </thead>
        <tbody>`;
  
    // Collect only checked rows
    $("#custom-data-table tbody tr").each(function () {
      const isChecked = $(this).find(".pay-checkbox").is(":checked");
  
      if (isChecked) {
        const salesPerson = $(this).find("td:eq(0) input").val() || "";
        const cashCollectionName = $(this).find(".cash-collection-name").val();
        const postingDate = $(this).find("td:eq(2) input").val() || "";
        const modeOfPayment = $(this).find("td:eq(3) select").val() || "";
        const advanceAmount = $(this).find(".advance-amount").val() || "0";
        const grandTotal = $(this).find("td:eq(5) input").val() || "0";
        const payAmount = $(this).find(".pay-amount").val() || "0";
  
        updatedHtml += `
          <tr>
            <td>${salesPerson}</td>
            <td>${cashCollectionName}</td>
            <td>${postingDate}</td>
            <td>${modeOfPayment}</td>
            <td>${advanceAmount}</td>
            <td>${grandTotal}</td>
            <td>${payAmount}</td>
          </tr>`;
      }
    });
  
    updatedHtml += `</tbody></table>`;
  
    frappe.call({
      method:
        "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.update_employees_data",
      args: {
        name: name,
        updated_html: updatedHtml,
      },
      callback: function (response) {
        if (response.message === "success") {
          frappe.msgprint("Employees Data Updated Successfully!");
  
          $("[data-fieldname='employees_data']").html(updatedHtml);
          window.location.reload();
        } else {
          frappe.msgprint("Failed to Update Employees Data.");
        }
      },
    });
  }
  
  function paidCashCollection(name) {
    console.log("✅", name);
  
    let updates = [];
  
    setTimeout(() => {
      const rows = document.querySelectorAll("#custom-data-table tbody tr");
      rows.forEach((row) => {
        const checkbox = row.querySelector(".pay-checkbox");
        if (checkbox.checked) {
          const receiver = row.querySelector("input[type='text']").value;
          const docname = row.querySelector(".cash-collection-name").value;
          const posting_date = row.querySelector("input[type='date']").value;
          const mode_of_payment = row.querySelector("select").value;
          const advance_amount =
            parseFloat(row.querySelector(".advance-amount").value) || 0;
          const grand_total =
            parseFloat(
              row.querySelector("input[type='number']:not(.advance-amount)").value
            ) || 0;
          const pay_amount =
            parseFloat(row.querySelector(".pay-amount").value) || 0;
          const settled = checkbox.checked ? 1 : 0;
            
          if (!updates.some((update) => update.docname === docname)) {
            updates.push({
              receiver,
              posting_date,
              mode_of_payment,
              advance_amount,
              grand_total,
              settled,
              docname,
              name,
              pay_amount,
            });
          }
        }
      });
  
      if (updates.length > 0) {
        console.log("Updating:", updates);
  
        frappe.call({
          method:
            "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.create_entry_paid_cashdata",
          args: { updates },
          callback: function (response) {
            frappe.show_alert({
              message:
                response.message === "success"
                  ? "All Cash Collections Updated Successfully!"
                  : "Failed to Update Some Cash Collections!",
              indicator: response.message === "success" ? "green" : "red",
            });
          },
        });
      } else {
        frappe.show_alert({
          message: "No Cash Collections Selected!",
          indicator: "orange",
        });
      }
    }, 50);
  }
  
  // Create Cash Collection Entry
  function createCashCollectionEntry(advanceAmount, employee, doctype, name) {
    frappe.call({
      method:
        "sbw_logistics.sbw_logistics.doctype.cash_collection_tool.cash_collection_tool.create_cash_collection",
      args: { advance_amount: advanceAmount, employee, doctype, name },
      callback: function (response) {
        frappe.msgprint(
          response.message === "success"
            ? "Cash Collection Entry Created Successfully!"
            : "Failed to Create Cash Collection Entry."
        );
      },
    });
  }
  