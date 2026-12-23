(function () {
  var modal = document.getElementById("card-coming-soon");
  if (!modal) return;

  function open() {
    modal.hidden = false;
    document.body.classList.add("overflow-hidden");
    var ok = modal.querySelector("[data-card-modal-close]");
    if (ok) ok.focus();
  }

  function close() {
    modal.hidden = true;
    document.body.classList.remove("overflow-hidden");
  }

  document.addEventListener(
    "click",
    function (event) {
      if (event.target.closest("[data-card-modal-close], [data-card-modal-backdrop]")) {
        close();
        return;
      }
      var cardInput = event.target.closest(
        'input[type="radio"][value="card"]'
      );
      if (cardInput) {
        event.preventDefault();
        event.stopPropagation();
        open();
      }
    },
    true
  );

  document.addEventListener(
    "change",
    function (event) {
      var target = event.target;
      if (
        target.matches('select[name="payment_method"]') &&
        target.value === "card"
      ) {
        target.value = "mobile_money";
        open();
        return;
      }
      if (
        target.matches('input[type="radio"][value="card"]')
      ) {
        var mobile = document.querySelector(
          'input[type="radio"][name="' +
            target.name +
            '"][value="mobile_money"]'
        );
        if (mobile) {
          mobile.checked = true;
          mobile.dispatchEvent(new Event("change", { bubbles: true }));
        }
        open();
      }
    },
    true
  );

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !modal.hidden) close();
  });
})();
