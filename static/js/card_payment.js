(function () {
  "use strict";

  function digits(value) {
    return String(value || "").replace(/\D/g, "");
  }

  function luhnIsValid(number) {
    var value = digits(number);
    if (value.length < 13 || value.length > 19) return false;
    var checksum = 0;
    var reverse = value.split("").reverse();
    for (var i = 0; i < reverse.length; i++) {
      var digit = parseInt(reverse[i], 10);
      if (i % 2 === 1) {
        digit *= 2;
        if (digit > 9) digit -= 9;
      }
      checksum += digit;
    }
    return checksum % 10 === 0;
  }

  function expiryIsValid(value) {
    var match = /^(\d{1,2})\s*\/\s*(\d{2})$/.exec(String(value || "").trim());
    if (!match) return false;
    var month = parseInt(match[1], 10);
    var year = 2000 + parseInt(match[2], 10);
    if (month < 1 || month > 12) return false;
    var now = new Date();
    return year > now.getFullYear() || (year === now.getFullYear() && month >= now.getMonth() + 1);
  }

  function init() {
    document.querySelectorAll("[data-card-number]").forEach(function (input) {
      input.addEventListener("input", function () {
        var value = digits(input.value).slice(0, 19);
        input.value = value.replace(/(.{4})/g, "$1 ").trim();
      });
    });

    document.querySelectorAll("[data-card-expiry]").forEach(function (input) {
      input.addEventListener("input", function () {
        var value = digits(input.value).slice(0, 4);
        input.value = value.length >= 3 ? value.slice(0, 2) + "/" + value.slice(2) : value;
      });
    });

    document.querySelectorAll("[data-card-cvv]").forEach(function (input) {
      input.addEventListener("input", function () {
        input.value = digits(input.value).slice(0, 4);
      });
    });

    document.querySelectorAll("form").forEach(function (form) {
      var cardInput = form.querySelector("[data-card-number]");
      if (!cardInput) return;
      form.addEventListener("submit", function (event) {
        if (cardInput.offsetParent === null) return;
        var errorBox = form.querySelector("[data-card-error]");
        var message = "";
        if (!luhnIsValid(cardInput.value)) {
          message = "Enter a valid card number.";
        } else {
          var expiry = form.querySelector("[data-card-expiry]");
          if (expiry && !expiryIsValid(expiry.value)) {
            message = "Enter a valid expiry date (MM/YY).";
          }
        }
        if (message && errorBox) {
          errorBox.textContent = message;
          errorBox.classList.remove("hidden");
          event.preventDefault();
        } else if (errorBox) {
          errorBox.classList.add("hidden");
        }
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
