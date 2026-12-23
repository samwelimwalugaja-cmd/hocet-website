(function () {
  var DELAY = 600;

  document
    .querySelectorAll('input[type="search"][name="q"]')
    .forEach(function (input) {
      if (input.hasAttribute("data-no-auto-search")) return;
      var form = input.closest("form");
      if (!form) return;
      var timer = null;

      input.addEventListener("input", function () {
        window.clearTimeout(timer);
        timer = window.setTimeout(function () {
          if (form.requestSubmit) {
            form.requestSubmit();
          } else {
            form.submit();
          }
        }, DELAY);
      });

      input.addEventListener("keydown", function (event) {
        if (event.key === "Enter") window.clearTimeout(timer);
      });
    });
})();
