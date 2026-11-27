(function () {
  "use strict";

  var activeSection = 0;

  function sectionForms() {
    return Array.prototype.slice.call(
      document.querySelectorAll("#section-forms [data-section-form]")
    );
  }

  function totalInput() {
    return document.querySelector('input[name$="-TOTAL_FORMS"]');
  }

  function labelFor(form, index) {
    var title = form.querySelector('input[name$="-title"]');
    var name = title && title.value ? title.value.trim() : "";
    return name ? name : "Section " + (index + 1);
  }

  function renderTabs() {
    var tabs = document.querySelector("[data-section-tabs]");
    if (!tabs) return;
    var forms = sectionForms();
    tabs.innerHTML = forms
      .map(function (form, index) {
        var deleted = form.classList.contains("section-deleted") ? " is-deleted" : "";
        var active = index === activeSection ? " active" : "";
        return (
          '<button type="button" class="ce-section-tab' + active + deleted +
          '" data-section-tab="' + index + '">' + labelFor(form, index) + "</button>"
        );
      })
      .join("");
  }

  function showSection(index) {
    var forms = sectionForms();
    if (!forms.length) return;
    activeSection = Math.max(0, Math.min(index, forms.length - 1));
    forms.forEach(function (form, position) {
      form.style.display = position === activeSection ? "" : "none";
    });
    renderTabs();
  }

  function renumber() {
    var forms = sectionForms();
    forms.forEach(function (form, index) {
      var heading = form.querySelector("[data-section-title]");
      if (heading) heading.textContent = "Section " + (index + 1);
      var order = form.querySelector('input[name$="-order"]');
      if (order) order.value = String(index);
      var up = form.querySelector("[data-move-up]");
      var down = form.querySelector("[data-move-down]");
      if (up) up.disabled = index === 0;
      if (down) down.disabled = index === forms.length - 1;
    });
  }

  function previewSource(form) {
    var input = form.querySelector('input[type="file"][name$="-image"]');
    if (!input) return "";
    if (input.files && input.files[0]) {
      if (!input.dataset.previewUrl) {
        var reader = new FileReader();
        reader.onload = function () {
          input.dataset.previewUrl = reader.result;
          updateLivePreview(form);
        };
        reader.readAsDataURL(input.files[0]);
      }
      return input.dataset.previewUrl || "";
    }
    var existing = form.querySelector('[data-preview-for="' + input.id + '"] img');
    return existing ? existing.src : "";
  }

  function updateLivePreview(form) {
    var preview = form.querySelector("[data-live-preview]");
    if (!preview) return;
    var styleSelect = form.querySelector('select[name$="-image_style"]');
    var collageSelect = form.querySelector('select[name$="-collage_layout"]');
    var layoutSelect = form.querySelector('select[name$="-layout"]');
    var borderInput = form.querySelector('input[name$="-border_width"]');
    var style = styleSelect ? styleSelect.value : "plain";
    var collage = collageSelect ? collageSelect.value : "grid";
    var layout = layoutSelect ? layoutSelect.value : "";
    var border = borderInput ? parseInt(borderInput.value, 10) || 0 : 0;
    var output = form.querySelector("[data-border-value]");
    if (output) output.textContent = border + "px";
    var src = previewSource(form);
    var tiles = "";

    preview.className = "ce-live-preview";
    preview.removeAttribute("data-collage");
    preview.removeAttribute("data-layout");

    if (style === "collage") {
      preview.classList.add("preview-collage");
      preview.setAttribute("data-collage", collage);
      if (collage === "mosaic") {
        preview.setAttribute("data-layout", layout);
        var main = src ? '<img src="' + src + '" alt="">' : "<span></span>";
        var side = "";
        for (var sideIndex = 0; sideIndex < 2; sideIndex += 1) {
          side += src ? '<img src="' + src + '" alt="">' : "<span></span>";
        }
        tiles = src
          ? main + '<span class="preview-collage-side">' + side + "</span>"
          : "<span>Choose an image to preview</span>";
      } else {
        var count = collage === "strip" ? 3 : 4;
        for (var i = 0; i < count; i += 1) {
          tiles += src ? '<img src="' + src + '" alt="">' : "<span></span>";
        }
        if (!src) tiles = "<span>Choose an image to preview</span>";
      }
    } else {
      if (style !== "plain") preview.classList.add("preview-" + style);
      tiles = src
        ? '<img src="' + src + '" alt="" style="border-width:' + border + 'px">'
        : "<span>Choose an image to preview</span>";
    }
    preview.innerHTML = tiles;
  }

  function syncDesign(form) {
    var styleSelect = form.querySelector('select[name$="-image_style"]');
    var layoutSelect = form.querySelector('select[name$="-collage_layout"]');
    var layout = form.querySelector('select[name$="-layout"]');
    var editor = form.querySelector("[data-layout-editor]");
    var block = form.querySelector("[data-collage-block]");
    var heading = form.querySelector("[data-heading-block]");
    var textColumn = form.querySelector(".ce-section-text");
    var imageColumn = form.querySelector(".ce-section-image");
    var sideSelect = form.querySelector('select[name$="-heading_side"]');
    var pageLayout = form.querySelector('select[name$="-layout"]');
    var style = styleSelect ? styleSelect.value : "";
    if (block) block.classList.toggle("hidden", style !== "collage");
    if (heading && textColumn && imageColumn && sideSelect) {
      var showBesideImage = sideSelect.value === "image" &&
        (!pageLayout || pageLayout.value !== "text");
      var target = showBesideImage ? imageColumn : textColumn;
      if (heading.parentElement !== target) target.insertBefore(heading, target.firstChild);
    }
    if (editor && layout) editor.dataset.layout = layout.value;
    var modeSelect = form.querySelector('select[name$="-display_mode"]');
    var cardsBlock = form.querySelector("[data-cards-block]");
    if (modeSelect && cardsBlock) {
      cardsBlock.classList.toggle("hidden", modeSelect.value !== "cards");
    }
    var cardCountField = form.querySelector('select[name$="-card_count"]');
    var cardCount = cardCountField ? parseInt(cardCountField.value, 10) || 0 : 0;
    form.querySelectorAll("[data-card-slot]").forEach(function (slot) {
      slot.classList.toggle("hidden", parseInt(slot.dataset.index, 10) > cardCount);
    });
    var cardButtonToggle = form.querySelector('input[name$="-card_button_enabled"]');
    var cardButtonsVisible = !cardButtonToggle || cardButtonToggle.checked;
    form.querySelectorAll(".ce-card-button-field").forEach(function (field) {
      field.classList.toggle("hidden", !cardButtonsVisible);
    });
    form.querySelectorAll("[data-style-samples] [data-style]").forEach(function (button) {
      button.classList.toggle("active", button.dataset.style === style);
    });
    var collage = layoutSelect ? layoutSelect.value : "";
    form.querySelectorAll("[data-collage-samples] [data-collage]").forEach(function (button) {
      button.classList.toggle("active", button.dataset.collage === collage);
    });
    updateLivePreview(form);
  }

  function refreshDesign(root) {
    var scope = root || document;
    scope.querySelectorAll("[data-section-form]").forEach(syncDesign);
  }

  function refreshAll(root) {
    renumber();
    refreshDesign(root);
    showSection(activeSection);
  }

  function setChoice(button, attribute, selector) {
    var form = button.closest("[data-section-form]");
    if (!form) return;
    var select = form.querySelector(selector);
    if (!select) return;
    select.value = button.getAttribute(attribute);
    select.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function copySectionValues(source, target) {
    if (!source || !target) return;
    function key(name) { return String(name || "").replace(/^sections-\d+-/, ""); }
    var originals = {};
    source.querySelectorAll("input, select, textarea").forEach(function (field) {
      originals[key(field.name)] = field;
    });
    target.querySelectorAll("input, select, textarea").forEach(function (field) {
      var name = key(field.name);
      if (name === "id" || name === "DELETE" || field.type === "file") return;
      var original = originals[name];
      if (!original) return;
      if (field.type === "checkbox" || field.type === "radio") field.checked = original.checked;
      else field.value = original.value;
    });
  }

  function addSection() {
    var template = document.getElementById("section-empty-template");
    var total = totalInput();
    var list = document.getElementById("section-forms");
    if (!template || !total || !list) return;
    var index = parseInt(total.value, 10) || 0;
    var holder = document.createElement("div");
    holder.innerHTML = template.innerHTML.trim();
    var node = holder.firstElementChild;
    if (!node) return;
    node.innerHTML = node.innerHTML.replace(/__prefix__/g, String(index));
    Array.prototype.forEach.call(node.attributes, function (attribute) {
      attribute.value = attribute.value.replace(/__prefix__/g, String(index));
    });
    list.appendChild(node);
    var forms = sectionForms();
    copySectionValues(forms[forms.length - 2], node);
    total.value = String(index + 1);
    activeSection = forms.length - 1;
    refreshAll(list);
    if (window.HOCETMediaTools) window.HOCETMediaTools.refresh();
    node.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  function move(form, direction) {
    var forms = sectionForms();
    var index = forms.indexOf(form);
    var target = index + direction;
    if (index < 0 || target < 0 || target >= forms.length) return;
    var parent = form.parentElement;
    if (!parent) return;
    activeSection = target;
    if (direction < 0) parent.insertBefore(form, forms[target]);
    else parent.insertBefore(forms[target], form);
    refreshAll(parent);
  }

  function escapeHtml(value) {
    return String(value || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function ctaForms() {
    return Array.prototype.slice.call(
      document.querySelectorAll("#cta-forms [data-cta-form]")
    );
  }

  function ctaValue(form, suffix) {
    var field = form.querySelector('[name$="-' + suffix + '"]');
    return field ? field.value : "";
  }

  function syncCtaSlots(form) {
    var countField = form.querySelector('select[name$="-button_count"]');
    var count = countField ? parseInt(countField.value, 10) || 0 : 0;
    form.querySelectorAll("[data-button-slot]").forEach(function (slot) {
      slot.classList.toggle("hidden", parseInt(slot.dataset.index, 10) > count);
    });
  }

  function updateCtaPreview(form) {
    var preview = form.querySelector("[data-cta-preview]");
    if (!preview) return;
    syncCtaSlots(form);
    var background = ctaValue(form, "background_color") || "#0580c7";
    var second = ctaValue(form, "gradient_color_2") || "#046ea9";
    var color = ctaValue(form, "text_color") || "#ffffff";
    var titleColor = ctaValue(form, "title_color") || "#ffffff";
    var gradient = form.querySelector('input[name$="-gradient_enabled"]');
    var direction = ctaValue(form, "gradient_direction") || "right";
    var angle = direction === "down" ? "180deg" : direction === "diagonal" ? "135deg" : "90deg";
    var backgroundStyle = gradient && gradient.checked
      ? "background-image:linear-gradient(" + angle + "," + background + "," + second + ")"
      : "background-color:" + background;
    var countField = form.querySelector('select[name$="-button_count"]');
    var count = countField ? parseInt(countField.value, 10) || 0 : 0;
    var buttons = "";
    for (var index = 1; index <= count; index += 1) {
      var label = ctaValue(form, "button" + index + "_label");
      if (!label) continue;
      var buttonColor = ctaValue(form, "button" + index + "_color") || "#ffffff";
      var text = ctaValue(form, "button" + index + "_text_color") || "#0580c7";
      buttons += '<span style="background-color:' + buttonColor + ";color:" + text + '">' +
        escapeHtml(label) + "</span>";
    }
    preview.setAttribute("style", backgroundStyle + ";color:" + color);
    preview.innerHTML =
      '<h4 style="color:' + titleColor + '">' + escapeHtml(ctaValue(form, "title")) + "</h4>" +
      "<p>" + escapeHtml(ctaValue(form, "body")) + "</p>" +
      '<div class="ce-cta-preview-actions">' + buttons + "</div>";
  }

  function addCta() {
    var template = document.getElementById("cta-empty-template");
    var total = document.querySelector('input[name="cta-TOTAL_FORMS"]');
    var list = document.getElementById("cta-forms");
    if (!template || !total || !list) return;
    var index = parseInt(total.value, 10) || 0;
    var holder = document.createElement("div");
    holder.innerHTML = template.innerHTML.trim();
    var node = holder.firstElementChild;
    if (!node) return;
    node.innerHTML = node.innerHTML.replace(/__prefix__/g, String(index));
    Array.prototype.forEach.call(node.attributes, function (attribute) {
      attribute.value = attribute.value.replace(/__prefix__/g, String(index));
    });
    list.appendChild(node);
    total.value = String(index + 1);
    updateCtaPreview(node);
    if (window.HOCETMediaTools) window.HOCETMediaTools.refresh();
    node.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  function homeRows() {
    return Array.prototype.slice.call(
      document.querySelectorAll("#home-section-rows [data-home-section-row]")
    );
  }

  function renumberHomeRows() {
    var rows = homeRows();
    rows.forEach(function (row, index) {
      var input = row.querySelector('input[name^="section-order-"]');
      if (input) input.value = String(index);
      var up = row.querySelector("[data-row-up]");
      var down = row.querySelector("[data-row-down]");
      if (up) up.disabled = index === 0;
      if (down) down.disabled = index === rows.length - 1;
    });
  }

  function moveHomeRow(row, direction) {
    var rows = homeRows();
    var index = rows.indexOf(row);
    var target = index + direction;
    if (index < 0 || target < 0 || target >= rows.length) return;
    var parent = row.parentElement;
    if (!parent) return;
    if (direction < 0) parent.insertBefore(row, rows[target]);
    else parent.insertBefore(rows[target], row);
    renumberHomeRows();
  }

  document.addEventListener("click", function (event) {
    var tab = event.target.closest("[data-section-tab]");
    if (tab) {
      event.preventDefault();
      showSection(parseInt(tab.dataset.sectionTab, 10) || 0);
      return;
    }
    var styleButton = event.target.closest("[data-style-samples] [data-style]");
    if (styleButton) {
      event.preventDefault();
      setChoice(styleButton, "data-style", 'select[name$="-image_style"]');
      return;
    }
    var layoutButton = event.target.closest("[data-collage-samples] [data-collage]");
    if (layoutButton) {
      event.preventDefault();
      setChoice(layoutButton, "data-collage", 'select[name$="-collage_layout"]');
      return;
    }
    var rowUp = event.target.closest("[data-row-up]");
    if (rowUp) {
      event.preventDefault();
      moveHomeRow(rowUp.closest("[data-home-section-row]"), -1);
      return;
    }
    var rowDown = event.target.closest("[data-row-down]");
    if (rowDown) {
      event.preventDefault();
      moveHomeRow(rowDown.closest("[data-home-section-row]"), 1);
      return;
    }
    var preset = event.target.closest("[data-gradient-preset]");
    if (preset) {
      event.preventDefault();
      var box = preset.closest("[data-cta-form]");
      if (box) {
        function setCta(name, value) {
          var field = box.querySelector('[name$="-' + name + '"]');
          if (field) {
            field.value = value;
            var code = field.parentElement ? field.parentElement.querySelector("code") : null;
            if (code) code.textContent = value;
          }
        }
        setCta("background_color", preset.dataset.color1);
        setCta("gradient_color_2", preset.dataset.color2);
        setCta("gradient_direction", preset.dataset.direction);
        var toggle = box.querySelector('input[name$="-gradient_enabled"]');
        if (toggle) toggle.checked = true;
        var countSelect = box.querySelector('select[name$="-button_count"]');
        if (countSelect) countSelect.dispatchEvent(new Event("change", { bubbles: true }));
        updateCtaPreview(box);
      }
      return;
    }
    var changeButtons = event.target.closest("[data-cta-add-button], [data-cta-remove-button]");
    if (changeButtons) {
      event.preventDefault();
      var boxForm = changeButtons.closest("[data-cta-form]");
      var select = boxForm ? boxForm.querySelector('select[name$="-button_count"]') : null;
      if (select) {
        var next = parseInt(select.value, 10) || 0;
        next += changeButtons.hasAttribute("data-cta-add-button") ? 1 : -1;
        select.value = String(Math.max(0, Math.min(4, next)));
        select.dispatchEvent(new Event("change", { bubbles: true }));
      }
      return;
    }
    var addCtaButton = event.target.closest("[data-add-cta]");
    if (addCtaButton) {
      event.preventDefault();
      addCta();
      return;
    }
    var add = event.target.closest("[data-add-section]");
    if (add) {
      event.preventDefault();
      addSection();
      return;
    }
    var up = event.target.closest("[data-move-up]");
    if (up) {
      event.preventDefault();
      move(up.closest("[data-section-form]"), -1);
      return;
    }
    var down = event.target.closest("[data-move-down]");
    if (down) {
      event.preventDefault();
      move(down.closest("[data-section-form]"), 1);
    }
  });

  document.addEventListener("change", function (event) {
    var target = event.target;
    if (!target || !target.name) return;
    var form = target.closest("[data-section-form]");
    if (!form) return;
    if (/-DELETE$/.test(target.name)) {
      form.classList.toggle("section-deleted", target.checked);
      renderTabs();
    }
    if (/-title$/.test(target.name)) renderTabs();
    if (/-image_style$/.test(target.name) || /-collage_layout$/.test(target.name) ||
        /-layout$/.test(target.name) || /-border_width$/.test(target.name) ||
        /-heading_side$/.test(target.name) ||
        /-display_mode$/.test(target.name) || /-card_count$/.test(target.name) ||
        /-card_button_enabled$/.test(target.name)) {
      syncDesign(form);
    }
    if (target.closest("[data-cta-form]")) {
      if (target.type === "color") {
        var code = target.parentElement ? target.parentElement.querySelector("code") : null;
        if (code) code.textContent = target.value;
      }
      updateCtaPreview(form);
    }
  });

  function init() {
    refreshAll(document);
    ctaForms().forEach(function (form) {
      form.querySelectorAll('input[type="color"]').forEach(function (input) {
        var code = input.parentElement ? input.parentElement.querySelector("code") : null;
        if (code) code.textContent = input.value;
      });
      updateCtaPreview(form);
    });
    if (homeRows().length) renumberHomeRows();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
