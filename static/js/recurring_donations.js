(function () {
  "use strict";

  function csrfToken(form) {
    var input = form.querySelector('[name="csrfmiddlewaretoken"]');
    return input ? input.value : "";
  }

  function postForm(url, form, data) {
    return fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "X-CSRFToken": csrfToken(form),
        "X-Requested-With": "XMLHttpRequest"
      },
      body: new URLSearchParams(data)
    }).then(function (response) {
      return response
        .json()
        .catch(function () { return {}; })
        .then(function (body) {
          return { ok: response.ok, data: body };
        });
    });
  }

  function init() {
    document.querySelectorAll("[data-recurring-quick]").forEach(function (button) {
      button.addEventListener("click", function () {
        var input = document.querySelector("[data-recurring-amount]");
        if (input) input.value = button.getAttribute("data-recurring-quick");
      });
    });

    var modal = document.querySelector("[data-recurring-modal]");
    if (!modal) return;
    var form = modal.querySelector("[data-recurring-lookup-form]");
    if (!form) return;
    var input = modal.querySelector('input[name="donation_code"]');
    var result = modal.querySelector("[data-recurring-result]");
    var cardTemplate = document.querySelector("[data-recurring-card-template]");
    var errorTemplate = document.querySelector("[data-recurring-error-template]");
    var lookupUrl = form.getAttribute("data-lookup-url");
    var actionUrl = form.getAttribute("data-action-url");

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

    document.querySelectorAll("[data-recurring-open]").forEach(function (button) {
      button.addEventListener("click", open);
    });
    modal.querySelectorAll("[data-recurring-close]").forEach(function (button) {
      button.addEventListener("click", close);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !modal.classList.contains("hidden")) close();
    });

    function showError(message) {
      if (!errorTemplate) return;
      var node = errorTemplate.content.cloneNode(true);
      node.querySelector('[data-slot="message"]').textContent = message;
      result.innerHTML = "";
      result.appendChild(node);
    }

    function statusClasses(status) {
      if (status === "active") return "bg-emerald-50 text-emerald-700";
      if (status === "cancelled") return "bg-red-50 text-red-700";
      return "bg-amber-50 text-amber-700";
    }

    function renderCard(data) {
      var wrapper = document.createElement("div");
      wrapper.appendChild(cardTemplate.content.cloneNode(true));
      wrapper.querySelector('[data-slot="code"]').textContent = data.donation_code;
      wrapper.querySelector('[data-slot="amount"]').textContent = data.amount + " TZS";
      wrapper.querySelector('[data-slot="duration"]').textContent = data.duration_label;
      wrapper.querySelector('[data-slot="remaining"]').textContent = data.months_remaining_label;
      var status = wrapper.querySelector('[data-slot="status"]');
      status.textContent = data.status_label;
      status.className =
        "inline-flex rounded-full px-3 py-1 text-[11px] font-bold " + statusClasses(data.status);

      var extend = wrapper.querySelector('[data-action="extend"]');
      var cancel = wrapper.querySelector('[data-action="cancel"]');
      if (!data.can_extend) extend.classList.add("hidden");
      if (!data.can_cancel) cancel.classList.add("hidden");
      [extend, cancel].forEach(function (button) {
        button.addEventListener("click", function () {
          button.disabled = true;
          postForm(actionUrl, form, {
            donation_code: data.donation_code,
            action: button.getAttribute("data-action")
          })
            .then(function (outcome) {
              if (outcome.data.found) {
                var card = renderCard(outcome.data);
                var message = card.querySelector('[data-slot="message"]');
                var text = outcome.data.message || outcome.data.error || "";
                if (text) {
                  message.textContent = text;
                  message.classList.remove("hidden");
                }
              } else {
                showError(outcome.data.error || "Donation code not found. Please check again.");
              }
            })
            .catch(function () {
              showError("Something went wrong. Please try again.");
            })
            .then(function () {
              button.disabled = false;
            });
        });
      });

      result.innerHTML = "";
      result.appendChild(wrapper);
      return wrapper;
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var code = (input && input.value ? input.value : "").trim().toUpperCase();
      if (!code) return;
      postForm(lookupUrl, form, { donation_code: code })
        .then(function (outcome) {
          if (outcome.ok && outcome.data.found) {
            renderCard(outcome.data);
          } else {
            showError(outcome.data.error || "Donation code not found. Please check again.");
          }
        })
        .catch(function () {
          showError("Something went wrong. Please try again.");
        });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
