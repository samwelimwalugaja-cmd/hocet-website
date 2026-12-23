(function () {
  var form = document.querySelector("[data-order-lookup-form]");
  if (!form) return;

  var lookupUrl = form.getAttribute("data-lookup-url");
  var input = form.querySelector("[name='order_number']");
  var tokenInput = form.querySelector("[name='csrfmiddlewaretoken']");
  var button = form.querySelector("[type='submit']");
  var result = document.getElementById("order-result");
  var errorBox = document.getElementById("order-error");

  function setField(name, value, isLink) {
    var el = result.querySelector("[data-field='" + name + "']");
    if (!el) return;
    if (isLink) {
      el.setAttribute("href", value || "#");
    } else {
      el.textContent = value || "\u2014";
    }
  }

  function showError(message) {
    result.hidden = true;
    errorBox.textContent = message;
    errorBox.hidden = false;
  }

  function render(data) {
    errorBox.hidden = true;
    result.hidden = false;
    setField("order_number", data.order_number);
    setField("product", data.product);
    setField("quantity", data.quantity);
    setField("amount", data.amount + " TZS");
    setField("payment_status", data.payment_status_label);
    setField("payment_method", data.payment_method_label);
    setField("expires_at", data.expires_at);
    setField("detail_url", data.detail_url, true);
    setField("reorder_url", data.reorder_url, true);

    var expired = result.querySelector("[data-slot='expired']");
    if (expired) {
      expired.hidden = !data.expired;
      var message = expired.querySelector("[data-slot='expired-message']");
      if (message && data.message) message.textContent = data.message;
    }
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var number = (input.value || "").trim().toUpperCase();
    if (!number) {
      showError("Please enter your Order Number.");
      return;
    }

    var originalLabel = button ? button.textContent : "";
    if (button) {
      button.disabled = true;
      button.textContent = "Searching...";
    }
    result.hidden = true;
    errorBox.hidden = true;

    fetch(lookupUrl, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "X-CSRFToken": tokenInput ? tokenInput.value : "",
        "X-Requested-With": "XMLHttpRequest"
      },
      body: new URLSearchParams({ order_number: number })
    })
      .then(function (response) {
        return response
          .json()
          .catch(function () {
            return {};
          })
          .then(function (data) {
            return { ok: response.ok, data: data };
          });
      })
      .then(function (outcome) {
        if (outcome.ok && outcome.data.found) {
          render(outcome.data);
        } else if (outcome.data.error) {
          showError(outcome.data.error);
        } else {
          showError("Order Number not found. Please check again.");
        }
      })
      .catch(function () {
        showError("Something went wrong. Please try again.");
      })
      .then(function () {
        if (button) {
          button.disabled = false;
          button.textContent = originalLabel;
        }
      });
  });
})();
