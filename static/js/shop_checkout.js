(function () {
  "use strict";

  function initPaymentSwitch() {
    var root = document.querySelector("[data-payment-tabs]");
    if (!root) return;
    var radios = root.querySelectorAll('input[name="payment_method"]');
    var panels = root.querySelectorAll("[data-payment-panel]");

    function sync() {
      var selected = root.querySelector('input[name="payment_method"]:checked');
      var value = selected ? selected.value : "mobile_money";
      panels.forEach(function (panel) {
        panel.classList.toggle("hidden", panel.getAttribute("data-payment-panel") !== value);
      });
    }

    radios.forEach(function (radio) {
      radio.addEventListener("change", sync);
    });
    sync();
  }

  function statusClasses(status) {
    if (status === "paid") return "bg-emerald-50 text-emerald-700";
    if (status === "failed") return "bg-red-50 text-red-700";
    return "bg-amber-50 text-amber-700";
  }

  function initLookup() {
    var modal = document.querySelector("[data-lookup-modal]");
    if (!modal) return;

    var openers = document.querySelectorAll("[data-lookup-open]");
    var closers = modal.querySelectorAll("[data-lookup-close]");
    var form = modal.querySelector("[data-order-lookup-form]");
    var input = modal.querySelector('input[name="order_number"]');
    var result = modal.querySelector("[data-lookup-result]");
    var successTemplate = document.querySelector("[data-lookup-success-template]");
    var errorTemplate = document.querySelector("[data-lookup-error-template]");
    var submitButton = form ? form.querySelector('button[type="submit"]') : null;

    function open() {
      modal.classList.remove("hidden");
      modal.classList.add("flex");
      modal.setAttribute("aria-hidden", "false");
      if (input) input.focus();
    }

    function close() {
      modal.classList.add("hidden");
      modal.classList.remove("flex");
      modal.setAttribute("aria-hidden", "true");
    }

    openers.forEach(function (button) {
      button.addEventListener("click", open);
    });
    closers.forEach(function (button) {
      button.addEventListener("click", close);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !modal.classList.contains("hidden")) close();
    });

    function csrfToken() {
      var token = form ? form.querySelector('[name="csrfmiddlewaretoken"]') : null;
      return token ? token.value : "";
    }

    function renderError(message) {
      if (!errorTemplate) return;
      var node = errorTemplate.content.cloneNode(true);
      node.querySelector('[data-slot="message"]').textContent = message;
      result.innerHTML = "";
      result.appendChild(node);
    }

    function notifyPaid(button, container) {
      var orderNumber = button.getAttribute("data-order-number");
      var message = container.querySelector("[data-notify-message]");
      var badge = container.querySelector("[data-status-badge]");
      button.disabled = true;
      fetch(form.getAttribute("data-order-notify-url"), {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "X-CSRFToken": csrfToken(),
          "X-Requested-With": "XMLHttpRequest"
        },
        body: new URLSearchParams({ order_number: orderNumber })
      })
        .then(function (response) {
          return response.json().then(function (data) {
            return { ok: response.ok, data: data };
          });
        })
        .then(function (outcome) {
          button.parentElement.classList.add("hidden");
          if (message) {
            message.classList.remove("hidden");
            message.textContent = outcome.data.message || outcome.data.error || "";
            message.className = outcome.ok
              ? "mt-3 rounded-xl bg-emerald-50 px-3 py-2 text-xs font-semibold leading-relaxed text-emerald-700"
              : "mt-3 rounded-xl bg-red-50 px-3 py-2 text-xs font-semibold leading-relaxed text-red-700";
          }
          if (badge && outcome.data.payment_status_label) {
            badge.textContent = outcome.data.payment_status_label;
            badge.className =
              "inline-flex items-center rounded-full px-3 py-1 text-[11px] font-bold " +
              statusClasses(outcome.data.payment_status);
          }
        })
        .catch(function () {
          button.disabled = false;
          if (message) {
            message.classList.remove("hidden");
            message.className = "mt-3 rounded-xl bg-red-50 px-3 py-2 text-xs font-semibold leading-relaxed text-red-700";
            message.textContent = "Something went wrong. Please try again.";
          }
        });
    }

    function renderSuccess(data) {
      if (!successTemplate) return;
      var wrapper = document.createElement("div");
      wrapper.appendChild(successTemplate.content.cloneNode(true));

      wrapper.querySelector('[data-slot="order_number"]').textContent = data.order_number;
      wrapper.querySelector('[data-slot="product"]').textContent =
        data.product + " (" + data.quantity + ")";
      wrapper.querySelector('[data-slot="amount"]').textContent = data.amount + " TZS";

      var badge = wrapper.querySelector("[data-status-badge]");
      if (badge) {
        badge.textContent = data.payment_status_label;
        badge.className =
          "inline-flex items-center rounded-full px-3 py-1 text-[11px] font-bold " +
          statusClasses(data.payment_status);
      }

      var expiryRow = wrapper.querySelector("[data-expiry-row]");
      if (expiryRow && data.expires_at) {
        expiryRow.classList.remove("hidden");
        expiryRow.classList.add("flex");
        wrapper.querySelector('[data-slot="expires_at"]').textContent = data.expires_at;
      }

      if (data.expired) {
        var expiredBlock = wrapper.querySelector("[data-expired-block]");
        var reorderWrap = wrapper.querySelector('[data-slot="reorder_wrap"]');
        var reorderLink = wrapper.querySelector('[data-slot="reorder_link"]');
        if (expiredBlock) expiredBlock.classList.remove("hidden");
        if (reorderWrap) reorderWrap.classList.remove("hidden");
        if (reorderLink) reorderLink.setAttribute("href", data.reorder_url);
      }

      var notifyWrap = wrapper.querySelector('[data-slot="notify_wrap"]');
      var notifyButton = wrapper.querySelector('[data-slot="notify_button"]');
      if (notifyWrap && notifyButton && data.can_notify) {
        notifyWrap.classList.remove("hidden");
        notifyButton.setAttribute("data-order-number", data.order_number);
        notifyButton.addEventListener("click", function () {
          notifyPaid(notifyButton, wrapper);
        });
      }

      var detailLink = wrapper.querySelector('[data-slot="detail_link"]');
      if (detailLink) detailLink.setAttribute("href", data.detail_url);

      result.innerHTML = "";
      result.appendChild(wrapper);
    }

    if (!form) return;
    var orderNumberPattern = /^HOCET-[A-Z0-9]+-\d{4}-\d{4,}$/;
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var number = (input && input.value ? input.value : "").trim().toUpperCase();
      if (!number) return;
      if (!orderNumberPattern.test(number)) {
        renderError("Please enter a valid Order Number (Example: HOCET-EGG-2026-0001).");
        return;
      }
      var originalLabel = submitButton ? submitButton.textContent : "";
      if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = "...";
      }
      result.innerHTML = "";
      fetch(form.getAttribute("data-order-lookup-url"), {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "X-CSRFToken": csrfToken(),
          "X-Requested-With": "XMLHttpRequest"
        },
        body: new URLSearchParams({ order_number: number })
      })
        .then(function (response) {
          return response
            .json()
            .catch(function () { return {}; })
            .then(function (data) {
              return { ok: response.ok, status: response.status, data: data };
            });
        })
        .then(function (outcome) {
          if (outcome.ok && outcome.data.found) {
            renderSuccess(outcome.data);
          } else if (outcome.status === 404) {
            renderError("Order Number not found. Please check again.");
          } else if (outcome.status === 400) {
            renderError("Invoice has expired. Please re-order the item.");
          } else {
            renderError(outcome.data.error || "Something went wrong. Please try again.");
          }
        })
        .catch(function () {
          renderError("Something went wrong. Please try again.");
        })
        .then(function () {
          if (submitButton) {
            submitButton.disabled = false;
            submitButton.textContent = originalLabel.trim();
          }
        });
    });
  }

  function initCountdown() {
    var node = document.querySelector("[data-countdown]");
    if (!node) return;
    var expiresAt = new Date(node.getAttribute("data-expires-at")).getTime();
    if (isNaN(expiresAt)) return;

    function tick() {
      var remaining = expiresAt - Date.now();
      if (remaining <= 0) {
        node.textContent = "Invoice has expired. Please re-order the item.";
        if (!node.getAttribute("data-reloaded")) {
          node.setAttribute("data-reloaded", "1");
          setTimeout(function () {
            window.location.reload();
          }, 1500);
        }
        return;
      }
      var hours = Math.floor(remaining / 3600000);
      var minutes = Math.floor((remaining % 3600000) / 60000);
      var seconds = Math.floor((remaining % 60000) / 1000);
      node.textContent =
        "Invoice expires in " + hours + "h " + minutes + "m " + seconds + "s";
      setTimeout(tick, 1000);
    }

    tick();
  }

  function init() {
    initPaymentSwitch();
    initLookup();
    initCountdown();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
