(function () {
  "use strict";

  var RED = "border-red-500";
  var GREEN = "border-green-500";
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  function errorBox(input) {
    return document.querySelector('[data-error-for="' + input.id + '"]');
  }

  function showError(input, message) {
    input.classList.add("is-invalid", RED);
    input.classList.remove("is-valid", GREEN);
    input.setAttribute("aria-invalid", "true");
    var box = errorBox(input);
    if (box) box.textContent = message;
  }

  function showValid(input) {
    input.classList.remove("is-invalid", RED);
    input.classList.add("is-valid", GREEN);
    input.removeAttribute("aria-invalid");
    var box = errorBox(input);
    if (box) box.textContent = "";
  }

  function clearState(input) {
    input.classList.remove("is-invalid", "is-valid", RED, GREEN);
    input.removeAttribute("aria-invalid");
    var box = errorBox(input);
    if (box) box.textContent = "";
  }

  function validate(input, markValid) {
    if (input.disabled || input.type === "checkbox" || input.type === "hidden") return true;

    var value = String(input.value || "").trim();

    if (input.type === "file") {
      var file = input.files && input.files[0];
      var max = Number(input.dataset.maxSize || 0);
      if (file && max && file.size > max) {
        showError(input, input.dataset.errorFile || "Picha ni kubwa sana.");
        return false;
      }
      if (file) showValid(input);
      else clearState(input);
      return true;
    }

    if (input.dataset.required === "true" && !value) {
      showError(input, input.dataset.errorRequired || "Sehemu hii inahitajika.");
      return false;
    }

    if (!value) {
      clearState(input);
      return true;
    }

    if (input.dataset.type === "email" && !EMAIL_RE.test(value)) {
      showError(input, input.dataset.errorEmail || "Weka barua pepe halali.");
      return false;
    }

    if (input.dataset.min && input.dataset.min !== "" && Number(value) < Number(input.dataset.min)) {
      showError(input, input.dataset.errorMin || "Thamani ni ndogo sana.");
      return false;
    }

    if (markValid) showValid(input);
    else clearState(input);
    return true;
  }

  function previewImage(input) {
    var wrap = document.querySelector('[data-preview-for="' + input.id + '"]');
    if (!wrap) return;

    var file = input.files && input.files[0];
    if (!file) {
      wrap.innerHTML = wrap.dataset.initial || "";
      return;
    }

    if (!file.type || file.type.indexOf("image/") !== 0) {
      wrap.innerHTML = '<span class="text-danger small">Tafadhali chagua faili la picha.</span>';
      return;
    }

    var reader = new FileReader();
    reader.onload = function (event) {
      wrap.innerHTML =
        '<img src="' +
        event.target.result +
        '" alt="Preview" class="image-preview-img">';
    };
    reader.readAsDataURL(file);
  }

  document.querySelectorAll("form[data-live-form]").forEach(function (form) {
    var fields = Array.prototype.slice.call(
      form.querySelectorAll("[data-live-validate]")
    );

    fields.forEach(function (input) {
      if (input.dataset.imagePreview === "true") {
        var wrap = document.querySelector('[data-preview-for="' + input.id + '"]');
        if (wrap) wrap.dataset.initial = wrap.innerHTML;
      }

      input.addEventListener("blur", function () {
        validate(input, true);
      });
      input.addEventListener("keyup", function () {
        validate(input, true);
      });
      input.addEventListener("input", function () {
        validate(input, true);
      });
      input.addEventListener("change", function () {
        if (input.dataset.imagePreview === "true") previewImage(input);
        validate(input, true);
      });
    });

    form.addEventListener("submit", function (event) {
      var valid = true;
      fields.forEach(function (input) {
        if (!validate(input, false)) valid = false;
      });
      if (!valid) {
        event.preventDefault();
        var first = form.querySelector(".is-invalid");
        if (first) first.focus();
      }
    });
  });
})();
