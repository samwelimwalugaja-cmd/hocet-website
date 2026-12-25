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

  var sidebarSearch = document.getElementById("sidebarNavSearch");
  var sidebarSearchEmpty = document.getElementById("sidebarNavSearchEmpty");
  function normalizeText(value) {
    return (value || "").toLowerCase().replace(/\s+/g, " ").trim();
  }
  function closestSubmenuItem(node) {
    var current = node;
    while (current) {
      if (current.classList && current.classList.contains("has-submenu")) return current;
      current = current.parentElement ? current.parentElement.closest("li") : null;
      if (current && !current.closest(".nav-submenu")) return null;
    }
    return null;
  }
  function filterSidebar(query) {
    var q = normalizeText(query);
    var sidebar = document.querySelector(".sidebar");
    if (!sidebar) return;
    var links = sidebar.querySelectorAll('.nav-menu a.nav-link[href]:not([href="#"])');
    var matched = 0;
    sidebar.querySelectorAll(".nav-menu li, .nav-menu .nav-heading").forEach(function (el) {
      el.style.display = "";
      el.dataset.searchMatch = "";
    });
    sidebar.querySelectorAll(".sidebar .has-submenu").forEach(function (item) {
      if (!q) {
        var hasActive = !!item.querySelector(".nav-link.active");
        setSubmenuOpen(item, hasActive);
      } else {
        setSubmenuOpen(item, false);
      }
    });
    if (!q) {
      if (sidebarSearchEmpty) { sidebarSearchEmpty.classList.add("hidden"); sidebarSearchEmpty.style.display = "none"; }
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
      return;
    }

    links.forEach(function (link) {
      var text = normalizeText(link.textContent);
      var li = link.closest("li");
      if (!li) return;
      var isMatch = text.indexOf(q) !== -1;
      li.dataset.searchMatch = isMatch ? "1" : "0";
      if (isMatch) {
        matched += 1;
        li.style.display = "";
        var parent = li.parentElement ? li.parentElement.closest(".has-submenu") : null;
        while (parent) {
          parent.style.display = "";
          parent.dataset.searchMatch = "1";
          setSubmenuOpen(parent, true);
          parent = parent.parentElement ? parent.parentElement.closest(".has-submenu") : null;
        }
      }
    });

    sidebar.querySelectorAll(".nav-menu li").forEach(function (li) {
      if (li.dataset.searchMatch === "1") {
        li.style.display = "";
        return;
      }
      if (li.classList.contains("has-submenu")) {
        if (li.querySelector('[data-search-match="1"]')) {
          li.style.display = "";
          return;
        }
      }
      var link = li.querySelector(":scope > a.nav-link[href]");
      if (link) li.style.display = "none";
      if (li.classList.contains("has-submenu") && !li.querySelector('[data-search-match="1"]')) {
        li.style.display = "none";
      }
    });

    sidebar.querySelectorAll(".nav-menu .nav-heading").forEach(function (heading) {
      var next = heading.nextElementSibling;
      var visible = false;
      while (next && !next.classList.contains("nav-heading")) {
        if (next.style.display !== "none") { visible = true; break; }
        next = next.nextElementSibling;
      }
      heading.style.display = visible ? "" : "none";
    });

    if (sidebarSearchEmpty) { sidebarSearchEmpty.classList.toggle("hidden", matched > 0); sidebarSearchEmpty.style.display = matched > 0 ? "none" : "block"; }
  }

  if (sidebarSearch) {
    sidebarSearch.addEventListener("input", function (event) {
      filterSidebar(event.target.value);
    });
    sidebarSearch.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        sidebarSearch.value = "";
        filterSidebar("");
      }
    });
  }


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
