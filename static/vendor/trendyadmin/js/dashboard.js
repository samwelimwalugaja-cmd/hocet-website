(function () {
  "use strict";

  var body = document.body;
  var root = document.documentElement;
  var DESKTOP_WIDTH = 1200;

  function toggleClass(element, className) {
    if (element) element.classList.toggle(className);
  }

  function isCollapsed() {
    return window.innerWidth >= DESKTOP_WIDTH
      ? body.classList.contains("sidebar-collapsed")
      : body.classList.contains("sidebar-open");
  }

  function setCollapsed(collapsed) {
    body.classList.toggle("sidebar-collapsed", window.innerWidth >= DESKTOP_WIDTH && collapsed);
    body.classList.toggle("sidebar-open", window.innerWidth < DESKTOP_WIDTH && collapsed);
    try {
      localStorage.setItem("hocet-sidebar-collapsed", collapsed ? "true" : "false");
    } catch (error) {
      /* storage may be unavailable */
    }
  }

  document.querySelectorAll(".sidebar-toggle").forEach(function (el) {
    el.addEventListener("click", function () {
      setCollapsed(!isCollapsed());
    });
  });

  document.querySelectorAll(".sidebar-close, .sidebar-overlay").forEach(function (el) {
    el.addEventListener("click", function () {
      setCollapsed(false);
    });
  });

  try {
    if (localStorage.getItem("hocet-sidebar-collapsed") === "true" && window.innerWidth >= DESKTOP_WIDTH) {
      body.classList.add("sidebar-collapsed");
    }
  } catch (error) {
    /* storage may be unavailable */
  }

  window.addEventListener("resize", function () {
    if (window.innerWidth < DESKTOP_WIDTH) body.classList.remove("sidebar-collapsed");
    else body.classList.remove("sidebar-open");
  });

  function setSubmenuOpen(item, open) {
    var submenu = item.querySelector(":scope > .nav-submenu");
    var link = item.querySelector(":scope > .nav-link");
    if (!submenu || !link) return;
    submenu.classList.toggle("show", open);
    item.classList.toggle("open", open);
    link.setAttribute("aria-expanded", open ? "true" : "false");
  }

  document.querySelectorAll(".sidebar .has-submenu > .nav-link").forEach(function (link) {
    link.addEventListener("click", function (event) {
      event.preventDefault();
      var item = link.closest(".has-submenu");
      var submenu = item.querySelector(":scope > .nav-submenu");
      if (!submenu) return;
      var shouldOpen = !submenu.classList.contains("show");
      var parentMenu = item.parentElement;
      if (parentMenu) {
        Array.prototype.forEach.call(parentMenu.children, function (sibling) {
          if (sibling !== item && sibling.classList.contains("has-submenu")) {
            setSubmenuOpen(sibling, false);
          }
        });
      }
      setSubmenuOpen(item, shouldOpen);
    });
  });

  document.querySelectorAll(".sidebar .nav-link.active").forEach(function (active) {
    var submenu = active.closest(".nav-submenu");
    while (submenu) {
      var owner = submenu.parentElement;
      if (owner && owner.classList.contains("has-submenu")) {
        setSubmenuOpen(owner, true);
        submenu = owner.parentElement && owner.parentElement.closest(".nav-submenu");
      } else {
        submenu = null;
      }
    }
  });

  document.querySelectorAll(".fullscreen-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      if (!document.fullscreenElement) {
        if (root.requestFullscreen) root.requestFullscreen();
      } else if (document.exitFullscreen) {
        document.exitFullscreen();
      }
    });
  });

  document.querySelectorAll(".search-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      toggleClass(document.querySelector(".mobile-search"), "active");
    });
  });

  document.querySelectorAll(".mobile-menu-toggle").forEach(function (button) {
    button.addEventListener("click", function () {
      toggleClass(document.querySelector(".mobile-header-menu"), "active");
    });
  });

  document.querySelectorAll(".notification-mark-read").forEach(function (link) {
    link.addEventListener("click", function (event) {
      event.preventDefault();
      document.querySelectorAll(".notification-item.unread").forEach(function (item) {
        item.classList.remove("unread");
      });
    });
  });
})();
