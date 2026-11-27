(function () {
  "use strict";

  function json(id) {
    var node = document.getElementById(id);
    if (!node) return null;
    try { return JSON.parse(node.textContent); } catch (error) { return null; }
  }

  var parsedDraft = json("pb-draft");
  if (!parsedDraft || typeof parsedDraft !== "object" || !Array.isArray(parsedDraft.sections)) {
    parsedDraft = { sections: [], page_style: {} };
  }
  var draft = parsedDraft;
  var SAVE_URL = json("pb-save-url") || "";
  var PUBLISH_URL = json("pb-publish-url") || "";
  var UPLOAD_URL = json("pb-upload-url") || "";
  var TOKEN = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";

  var frame = document.getElementById("pb-frame");
  var sectionList = document.getElementById("pb-section-list");
  var designTitle = null;
  var designBadge = null;
  var sectionStyles = null;
  var saveState = document.getElementById("pb-save-state");
  var toast = document.getElementById("pb-toast");
  var modal = document.getElementById("pb-modal");
  var modalTitle = document.getElementById("pb-modal-title");
  var modalBody = document.getElementById("pb-modal-body");
  var modalSave = document.getElementById("pb-modal-save");

  var selected = draft.sections.length ? draft.sections[0].id : null;
  var activeItemId = null;
  var elementMap = {};
  var sectionMap = {};
  var liveDoc = null;
  var undoStack = [];
  var redoStack = [];
  var saveTimer = null;
  var modalApply = null;
  var dirty = false;

  var SLIDERS = [
    ["padding_top", "Padding top", 0, 220],
    ["padding_bottom", "Padding bottom", 0, 220],
    ["padding_left", "Padding left", 0, 160],
    ["padding_right", "Padding right", 0, 160],
    ["margin_top", "Margin top", 0, 160],
    ["margin_bottom", "Margin bottom", 0, 160]
  ];

  function clone(value) { return JSON.parse(JSON.stringify(value)); }
  function findSection(id) {
    for (var i = 0; i < draft.sections.length; i += 1) {
      if (draft.sections[i].id === id) return draft.sections[i];
    }
    return null;
  }
  function findItem(section, id) {
    if (!section) return null;
    for (var i = 0; i < section.items.length; i += 1) {
      if (section.items[i].id === id) return section.items[i];
    }
    return null;
  }
  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function newId(prefix) { return prefix + "-" + Math.random().toString(36).slice(2, 9); }
  function snapshot() {
    undoStack.push(clone(draft));
    if (undoStack.length > 60) undoStack.shift();
    redoStack = [];
  }
  function markDirty() {
    dirty = true;
    saveState.className = "pb-save-state dirty";
    saveState.innerHTML = '<i class="ph ph-circle-notch"></i> Saving…';
    clearTimeout(saveTimer);
    saveTimer = setTimeout(function () { save(false); }, 800);
  }
  function showToast(message, isError) {
    toast.className = "pb-toast show" + (isError ? " error" : "");
    toast.innerHTML = '<i class="ph ph-' + (isError ? "warning-circle" : "check-circle") + '"></i><span>' + escapeHtml(message) + "</span>";
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(function () { toast.className = "pb-toast"; }, 3200);
  }
  function request(url, payload) {
    return fetch(url, {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": TOKEN },
      body: JSON.stringify(payload || {})
    }).then(function (response) {
      return response.json().catch(function () { return { ok: false }; });
    });
  }
  function save(silent) {
    clearTimeout(saveTimer);
    return request(SAVE_URL, { draft: draft }).then(function (data) {
      if (!data.ok) throw new Error("save failed");
      dirty = false;
      saveState.className = "pb-save-state";
      saveState.innerHTML = '<i class="ph ph-info"></i> Changes go live when you publish';
      if (!silent) showToast("Draft saved.");
      return data;
    }).catch(function () {
      saveState.className = "pb-save-state dirty";
      saveState.innerHTML = '<i class="ph ph-warning-circle"></i> Could not save';
      if (!silent) showToast("Could not save the draft. Please try again.", true);
    });
  }

  /* ---------- Live iframe canvas ---------- */

  function ensureIcons(doc) {
    if (doc.getElementById("pb-phosphor")) return;
    var link = doc.createElement("link");
    link.id = "pb-phosphor";
    link.rel = "stylesheet";
    link.href = "/static/vendor/trendyadmin/css/phosphor.css";
    doc.head.appendChild(link);
  }

  function applyStyles() {
    if (!liveDoc) return;
    var style = liveDoc.getElementById("pb-live-styles");
    if (!style) {
      style = liveDoc.createElement("style");
      style.id = "pb-live-styles";
      liveDoc.head.appendChild(style);
    }
    var page = draft.page_style || {};
    var css = "";
    if (page.accent_color) css += "body{--color-hocet:" + page.accent_color + ";--pb-accent:" + page.accent_color + "}";
    if (page.heading_color) css += "body{--color-heading:" + page.heading_color + "}";
    if (page.text_color) css += "body{--color-ink:" + page.text_color + "}";

    draft.sections.forEach(function (section) {
      var id = String(section.id || "").replace(/[^a-zA-Z0-9_-]/g, "");
      if (!id) return;
      var selector = '[data-pb-section="' + id + '"],[data-home-section="' + id + '"]';
      var rules = [];
      var s = section.style || {};
      [["padding_top", "padding-top"], ["padding_bottom", "padding-bottom"],
       ["padding_left", "padding-left"], ["padding_right", "padding-right"],
       ["margin_top", "margin-top"], ["margin_bottom", "margin-bottom"]].forEach(function (pair) {
        if (s[pair[0]] !== undefined && s[pair[0]] !== "") rules.push(pair[1] + ":" + s[pair[0]] + "px");
      });
      if (s.background) rules.push("background-color:" + s.background);
      if (s.text_color) rules.push("color:" + s.text_color);
      if (s.heading_color) rules.push("h1,h2,h3,h4,h5,h6{color:" + s.heading_color + "}");
      if (s.align) rules.push("text-align:" + s.align);
      if (s.radius) rules.push("border-radius:" + s.radius + "px");
      if (s.width) rules.push("max-width:" + s.width + "px");
      if (!section.visible) rules.push("display:none!important");
      if (rules.length) css += selector + "{" + rules.join(";") + "}";
    });
    style.textContent = css;
  }

  function sectionNodes(doc) {
    var nodes = doc.querySelectorAll("main > section, main section, [data-home-section]");
    var unique = [];
    Array.prototype.forEach.call(nodes, function (node) {
      if (unique.indexOf(node) === -1) unique.push(node);
    });
    return unique;
  }

  function mapSections(doc) {
    sectionMap = {};
    var nodes = sectionNodes(doc);
    draft.sections.forEach(function (section, index) {
      var node = doc.querySelector('[data-pb-section="' + section.id + '"]') ||
        doc.querySelector('[data-home-section="' + section.id + '"]') ||
        nodes[index];
      if (node) sectionMap[section.id] = node;
    });
  }

  function elementSection(el) {
    if (!el) return null;
    var node = el;
    while (node && node !== liveDoc.body) {
      var id = node.getAttribute && (node.getAttribute("data-pb-section") || node.getAttribute("data-home-section"));
      if (id && findSection(id)) return findSection(id);
      node = node.parentElement;
    }
    for (var key in sectionMap) {
      if (sectionMap[key].contains && sectionMap[key].contains(el)) return findSection(key);
    }
    return null;
  }

  function ensurePointsElements() {
    if (!liveDoc) return;
    Array.prototype.forEach.call(
      liveDoc.querySelectorAll('[data-pb-generated="points"]'),
      function (node) { if (node.parentElement) node.parentElement.removeChild(node); }
    );
    draft.sections.forEach(function (section) {
      var host = sectionMap[section.id];
      if (!host) return;
      section.items.forEach(function (item) {
        if (item.kind !== "points") return;
        var list = liveDoc.createElement("ul");
        list.className = "pb-points-preview";
        list.setAttribute("data-pb-generated", "points");
        list.setAttribute("data-pb-item-id", item.id);
        parsePoints(item).forEach(function (point) {
          var li = liveDoc.createElement("li");
          li.textContent = point;
          list.appendChild(li);
        });
        host.appendChild(list);
      });
    });
  }

  function findElementForItem(doc, item) {
    if (item.kind === "points") {
      return doc.querySelector('[data-pb-item-id="' + item.id + '"]');
    }
    if (item.kind === "image" && item.value) {
      var images = doc.querySelectorAll("img");
      for (var i = 0; i < images.length; i += 1) {
        var src = images[i].getAttribute("src") || "";
        if (src === item.value || src.indexOf(item.value) !== -1 || item.value.indexOf(src) !== -1 && src) return images[i];
      }
      return null;
    }
    var value = String(item.value || "").trim();
    if (!value) return null;
    var selectors = item.kind === "button"
      ? "main a,main button"
      : item.kind === "heading"
        ? "main h1,main h2,main h3,main h4,main h5,main h6"
        : "main p,main li,main figcaption,main blockquote,main a,main span";
    var nodes = doc.querySelectorAll(selectors);
    for (var j = 0; j < nodes.length; j += 1) {
      if ((nodes[j].textContent || "").trim() === value) return nodes[j];
    }
    return null;
  }

  function makeItem(kind) {
    var defaults = {
      heading: { kind: "heading", value: "New heading", level: 2, label: "Heading" },
      text: { kind: "text", value: "New paragraph text.", label: "Paragraph" },
      image: { kind: "image", value: "", alt: "", label: "Image" },
      button: { kind: "button", value: "Learn more", url: "/", label: "Button" },
      points: { kind: "points", value: JSON.stringify(["First point", "Second point"]), label: "Points" },
      spacer: { kind: "spacer", value: "", label: "Spacer" }
    };
    var base = defaults[kind] || defaults.text;
    return {
      id: newId(kind), kind: base.kind, label: base.label, value: base.value,
      path: "", model: "", model_pk: "", field: "", url_field: "",
      url: base.url || "", alt: base.alt || "", level: base.level || 2
    };
  }

  function ensureSectionBadges() {
    if (!liveDoc) return;
    draft.sections.forEach(function (section) {
      var node = sectionMap[section.id];
      if (!node) return;
      var position = liveDoc.defaultView.getComputedStyle(node).position;
      if (position === "static") node.style.position = "relative";
      var badge = node.querySelector(".pb-section-edit");
      if (!badge) {
        badge = liveDoc.createElement("button");
        badge.type = "button";
        badge.className = "pb-section-edit";
        badge.innerHTML = '<i class="ph ph-pencil-simple"></i> Edit';
        node.appendChild(badge);
      }
      badge.onclick = function (event) {
        event.preventDefault();
        event.stopPropagation();
        selected = section.id;
        renderSectionList();
        openSectionModal(section);
      };
    });
  }

  function parsePoints(item) {
    try {
      var value = JSON.parse(item.value);
      return Array.isArray(value) ? value : [];
    } catch (error) {
      return String(item.value || "").split("\n").filter(function (line) { return line.trim(); });
    }
  }

  function openSectionModal(section) {
    if (!section) return;
    var card = document.getElementById("pb-modal-card");
    if (card) card.classList.add("wide");
    openModal("Edit · " + (section.title || "Section"), [], function () {
      applySectionModal(section);
    });
    modalBody.innerHTML = "";

    if (!section.items.length) {
      var empty = document.createElement("p");
      empty.className = "pb-hint";
      empty.textContent = "This section has no content yet. Add a paragraph, points, heading, image or button below.";
      modalBody.appendChild(empty);
    }

    section.items.forEach(function (item, index) {
      var box = document.createElement("div");
      box.className = "pb-item-card";
      box.setAttribute("data-item-index", String(index));
      var head = document.createElement("div");
      head.className = "pb-item-card-head";
      head.innerHTML = "<strong>" + escapeHtml(item.label || item.kind) + "</strong>" +
        '<span class="pb-item-tools">' +
        '<button type="button" data-move-item="' + index + '" data-dir="-1" title="Move up"' + (index === 0 ? " disabled" : "") + '><i class="ph ph-arrow-up"></i></button>' +
        '<button type="button" data-move-item="' + index + '" data-dir="1" title="Move down"' + (index === section.items.length - 1 ? " disabled" : "") + '><i class="ph ph-arrow-down"></i></button>' +
        '<button type="button" data-remove-item="' + index + '"><i class="ph ph-trash"></i> Remove</button>' +
        "</span>";
      box.appendChild(head);

      if (item.kind === "image") {
        box.insertAdjacentHTML("beforeend",
          '<label>Image URL<input type="text" data-field="value" value="' + escapeHtml(item.value) + '"></label>' +
          '<label>Alt text<input type="text" data-field="alt" value="' + escapeHtml(item.alt || "") + '"></label>' +
          '<label>Or upload a new image<input type="file" accept="image/*" data-field="file"></label>');
      } else if (item.kind === "button") {
        box.insertAdjacentHTML("beforeend",
          '<label>Button label<input type="text" data-field="value" value="' + escapeHtml(item.value) + '"></label>' +
          '<label>Link URL<input type="text" data-field="url" value="' + escapeHtml(item.url || "") + '"></label>');
      } else if (item.kind === "points") {
        var pointsBox = document.createElement("div");
        pointsBox.className = "pb-points";
        parsePoints(item).forEach(function (point, pointIndex) {
          var row = document.createElement("div");
          row.className = "pb-point-row";
          row.innerHTML = '<span class="pb-point-no">' + (pointIndex + 1) + '</span>' +
            '<input type="text" data-point-index="' + pointIndex + '" value="' + escapeHtml(point) + '">' +
            '<button type="button" data-point-up="' + pointIndex + '" title="Move point up"' + (pointIndex === 0 ? " disabled" : "") + '><i class="ph ph-arrow-up"></i></button>' +
            '<button type="button" data-point-down="' + pointIndex + '" title="Move point down"><i class="ph ph-arrow-down"></i></button>' +
            '<button type="button" data-point-remove="' + pointIndex + '" title="Remove point"><i class="ph ph-trash"></i></button>';
          pointsBox.appendChild(row);
        });
        box.appendChild(pointsBox);
        var addPoint = document.createElement("button");
        addPoint.type = "button";
        addPoint.className = "pb-mini-btn mt-2";
        addPoint.dataset.addPoint = String(index);
        addPoint.innerHTML = '<i class="ph ph-plus"></i> Add point';
        box.appendChild(addPoint);
      } else if (item.kind !== "spacer") {
        box.insertAdjacentHTML("beforeend",
          '<label>Text<textarea data-field="value" rows="3">' + escapeHtml(item.value) + "</textarea></label>");
      }
      modalBody.appendChild(box);
    });

    var addRow = document.createElement("div");
    addRow.className = "pb-add-row";
    addRow.innerHTML =
      '<button type="button" data-add-item="text"><i class="ph ph-paragraph"></i> Add paragraph</button>' +
      '<button type="button" data-add-item="points"><i class="ph ph-list-bullets"></i> Add points</button>' +
      '<button type="button" data-add-item="heading"><i class="ph ph-text-h-one"></i> Add heading</button>' +
      '<button type="button" data-add-item="image"><i class="ph ph-image"></i> Add image</button>' +
      '<button type="button" data-add-item="button"><i class="ph ph-mouse-pointer-click"></i> Add button</button>';
    modalBody.appendChild(addRow);

    function rebuild() { openSectionModal(section); }

    addRow.querySelectorAll("[data-add-item]").forEach(function (button) {
      button.addEventListener("click", function () {
        snapshot();
        section.items.push(makeItem(button.dataset.addItem));
        rebuild();
      });
    });
    modalBody.querySelectorAll("[data-remove-item]").forEach(function (button) {
      button.addEventListener("click", function () {
        snapshot();
        section.items.splice(parseInt(button.dataset.removeItem, 10), 1);
        rebuild();
      });
    });
    modalBody.querySelectorAll("[data-move-item]").forEach(function (button) {
      button.addEventListener("click", function () {
        var from = parseInt(button.dataset.moveItem, 10);
        var to = from + parseInt(button.dataset.dir, 10);
        if (to < 0 || to >= section.items.length) return;
        var neighbour = section.items[to];
        snapshot();
        var moved = section.items.splice(from, 1)[0];
        section.items.splice(to, 0, moved);
        moveMappedElement(moved, neighbour);
        syncFrame();
        rebuild();
      });
    });
    modalBody.querySelectorAll("[data-add-point]").forEach(function (button) {
      button.addEventListener("click", function () {
        var item = section.items[parseInt(button.dataset.addPoint, 10)];
        var list = parsePoints(item);
        list.push("New point");
        item.value = JSON.stringify(list);
        rebuild();
      });
    });
    modalBody.querySelectorAll("[data-point-remove]").forEach(function (button) {
      button.addEventListener("click", function () {
        var index = parseInt(button.dataset.pointRemove, 10);
        var card = button.closest("[data-item-index]");
        var item = section.items[parseInt(card.dataset.itemIndex, 10)];
        var list = parsePoints(item);
        list.splice(index, 1);
        item.value = JSON.stringify(list);
        rebuild();
      });
    });
    [["point-up", -1], ["point-down", 1]].forEach(function (pair) {
      modalBody.querySelectorAll("[data-" + pair[0] + "]").forEach(function (button) {
        button.addEventListener("click", function () {
          var index = parseInt(button.getAttribute("data-" + pair[0]), 10);
          var card = button.closest("[data-item-index]");
          var item = section.items[parseInt(card.dataset.itemIndex, 10)];
          var list = parsePoints(item);
          var target = index + pair[1];
          if (target < 0 || target >= list.length) return;
          var moved = list.splice(index, 1)[0];
          list.splice(target, 0, moved);
          item.value = JSON.stringify(list);
          rebuild();
        });
      });
    });
  }

  function moveMappedElement(movedItem, neighbourItem) {
    var el = elementMap[movedItem.id];
    var neighbour = elementMap[neighbourItem.id];
    if (!el || !neighbour || !el.parentElement || el.parentElement !== neighbour.parentElement) return;
    var items = findSection(selected) ? findSection(selected).items : [];
    var movedIndex = items.indexOf(movedItem);
    var neighbourIndex = items.indexOf(neighbourItem);
    if (movedIndex < neighbourIndex) el.parentElement.insertBefore(el, neighbour.nextSibling);
    else el.parentElement.insertBefore(el, neighbour);
  }

  function applySectionModal(section) {
    snapshot();
    var boxes = modalBody.querySelectorAll("[data-item-index]");
    var uploads = [];
    Array.prototype.forEach.call(boxes, function (box) {
      var item = section.items[parseInt(box.dataset.itemIndex, 10)];
      if (!item) return;
      var value = box.querySelector('[data-field="value"]');
      var alt = box.querySelector('[data-field="alt"]');
      var url = box.querySelector('[data-field="url"]');
      var file = box.querySelector('[data-field="file"]');
      if (value) item.value = value.value.trim();
      if (alt) item.alt = alt.value.trim();
      if (url) item.url = url.value.trim();
      if (item.kind === "points") {
        var points = [];
        Array.prototype.forEach.call(box.querySelectorAll("[data-point-index]"), function (input) {
          if (input.value.trim()) points.push(input.value.trim());
        });
        item.value = JSON.stringify(points);
      }
      if (file && file.files.length) uploads.push({ item: item, file: file.files[0] });
    });

    function finish() {
      syncFrame();
      renderSectionList();
      markDirty();
      showToast("Section updated.");
    }
    if (!uploads.length) { finish(); return; }
    var pending = uploads.length;
    uploads.forEach(function (entry) {
      var data = new FormData();
      data.append("file", entry.file);
      fetch(UPLOAD_URL, {
        method: "POST", credentials: "same-origin",
        headers: { "X-CSRFToken": TOKEN }, body: data
      })
        .then(function (response) { return response.json(); })
        .then(function (result) {
          if (result.ok) entry.item.value = result.url;
          pending -= 1;
          if (!pending) finish();
        })
        .catch(function () { pending -= 1; if (!pending) finish(); });
    });
  }

  function toolbar(doc) {
    var bar = doc.getElementById("pb-float-toolbar");
    if (!bar) {
      bar = doc.createElement("div");
      bar.id = "pb-float-toolbar";
      bar.innerHTML = '<span class="pb-toolbar-label" id="pb-toolbar-label">Edit section</span>' +
        '<button type="button" data-pb-tool="edit" title="Edit this section"><i class="ph ph-pencil-simple"></i></button>' +
        '<button type="button" data-pb-tool="add" title="Add paragraph"><i class="ph ph-plus"></i></button>' +
        '<button type="button" data-pb-tool="delete" title="Remove this item"><i class="ph ph-trash"></i></button>';
      doc.body.appendChild(bar);
      bar.addEventListener("click", function (event) {
        var button = event.target.closest("[data-pb-tool]");
        if (!button) return;
        event.preventDefault();
        var action = button.dataset.pbTool;
        var section = findSection(selected);
        var item = findItem(section, activeItemId);
        if (action === "edit") { openSectionModal(section); return; }
        if (action === "add") {
          snapshot();
          section.items.push(makeItem(item && item.kind === "button" ? "button" : "text"));
          syncFrame(); markDirty();
          return;
        }
        if (!item) { showToast("Select a text, image or button first.", true); return; }
        if (action === "delete") deleteItem(item);
      });
    }
    return bar;
  }

  function showToolbar(el) {
    if (!liveDoc || !el) return;
    var bar = toolbar(liveDoc);
    var rect = el.getBoundingClientRect();
    var item = findItem(findSection(selected), activeItemId);
    var label = liveDoc.getElementById("pb-toolbar-label");
    if (label) {
      var names = { button: "Button", image: "Image", heading: "Heading", text: "Paragraph", spacer: "Spacer" };
      label.textContent = (item && names[item.kind] ? names[item.kind] : "Section") + " · Edit";
      var addButton = bar.querySelector('[data-pb-tool="add"]');
      if (addButton) addButton.title = item && item.kind === "button" ? "Add button" : "Add paragraph";
    }
    bar.style.display = "flex";
    bar.style.left = Math.max(6, rect.left + 8) + "px";
    bar.style.top = Math.max(6, rect.top - 40) + "px";
  }
  function hideToolbar() {
    if (!liveDoc) return;
    var bar = docToolbar();
    if (bar) bar.style.display = "none";
  }
  function docToolbar() { return liveDoc ? liveDoc.getElementById("pb-float-toolbar") : null; }

  function startEditing(el, item) {
    if (!el || !item) return;
    hideToolbar();
    el.setAttribute("contenteditable", "true");
    el.classList.add("pb-editing");
    el.focus();
    var range = liveDoc.createRange();
    range.selectNodeContents(el);
    var selection = liveDoc.defaultView.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    function finish() {
      el.removeEventListener("blur", finish);
      el.removeAttribute("contenteditable");
      el.classList.remove("pb-editing");
      var value = (el.textContent || "").trim();
      if (value !== item.value) {
        snapshot();
        item.value = value;
        markDirty();
      }
    }
    el.addEventListener("blur", finish);
  }

  function linkElements() {
    if (!liveDoc) return;
    elementMap = {};
    mapSections(liveDoc);
    ensureIcons(liveDoc);
    ensureSectionBadges();

    draft.sections.forEach(function (section) {
      section.items.forEach(function (item) {
        var el = findElementForItem(liveDoc, item);
        if (!el) return;
        elementMap[item.id] = el;
        if (el.dataset.pbEditBound) return;
        el.dataset.pbEditBound = "1";
        el.dataset.pbItemId = item.id;
        if (el.tagName === "A") {
          el.addEventListener("click", function (event) { event.preventDefault(); });
        }
        el.addEventListener("mouseenter", function () { el.classList.add("pb-hovered"); });
        el.addEventListener("mouseleave", function () { el.classList.remove("pb-hovered"); });
        el.addEventListener("click", function (event) {
          event.preventDefault();
          event.stopPropagation();
          activeItemId = item.id;
          var owner = elementSection(el);
          if (owner) selectSection(owner.id, true);
          showToolbar(el);
        });
        el.addEventListener("dblclick", function (event) {
          event.preventDefault();
          event.stopPropagation();
          activeItemId = item.id;
          var owner = elementSection(el);
          if (owner) { selected = owner.id; renderSectionList(); }
          openSectionModal(owner || findSection(selected));
        });
      });
    });

    Array.prototype.forEach.call(liveDoc.querySelectorAll("main a"), function (link) {
      if (!link.dataset.pbBound) {
        link.dataset.pbBound = "1";
        link.addEventListener("click", function (event) { event.preventDefault(); });
      }
    });

    if (liveDoc.documentElement.dataset.pbDocBound) return;
    liveDoc.documentElement.dataset.pbDocBound = "1";
    liveDoc.addEventListener("click", function (event) {
      if (!event.target.closest("#pb-float-toolbar")) hideToolbar();
      var section = elementSection(event.target);
      if (section && !event.target.dataset.pbItemId && !event.target.closest("[data-pb-item-id]")) {
        selectSection(section.id, true);
      }
    });
  }

  function syncFrame() {
    if (!frame) return;
    liveDoc = frame.contentDocument || (frame.contentWindow && frame.contentWindow.document);
    if (!liveDoc || !liveDoc.body) return;
    applyStyles();
    mapSections(liveDoc);
    ensurePointsElements();
    linkElements();
    highlightSection();
  }

  function highlightSection() {
    if (!liveDoc) return;
    Array.prototype.forEach.call(liveDoc.querySelectorAll(".pb-selected"), function (node) {
      node.classList.remove("pb-selected");
    });
    var node = sectionMap[selected];
    if (node) node.classList.add("pb-selected");
  }

  /* ---------- Side panels ---------- */

  function renderSectionList() {
    sectionList.innerHTML = "";
    draft.sections.forEach(function (section, index) {
      var row = document.createElement("div");
      row.className = "pb-section-item" + (section.id === selected ? " active" : "") + (section.visible ? "" : " is-hidden");
      row.setAttribute("data-section-id", section.id);
      row.innerHTML = '<span class="pb-section-index">' + (index + 1) + '</span>' +
        '<span class="pb-section-name">' + escapeHtml(section.title || "Section " + (index + 1)) + '</span>' +
        '<span class="pb-section-tools">' +
        '<button type="button" data-list-act="up" title="Move up"><i class="ph ph-arrow-up"></i></button>' +
        '<button type="button" data-list-act="down" title="Move down"><i class="ph ph-arrow-down"></i></button>' +
        '<button type="button" data-list-act="toggle" title="Show or hide"><i class="ph ph-' + (section.visible ? "eye" : "eye-slash") + '"></i></button>' +
        '<button type="button" class="danger" data-list-act="delete" title="Delete"><i class="ph ph-trash"></i></button>' +
        '</span>';
      sectionList.appendChild(row);
    });
  }

  function renderSliders() {
    if (!sectionStyles) return;
    var section = findSection(selected);
    sectionStyles.innerHTML = "";
    if (!section) {
      sectionStyles.innerHTML = '<p class="pb-hint">Select a section to change its spacing.</p>';
      return;
    }
    SLIDERS.forEach(function (entry) {
      var value = parseInt(section.style[entry[0]], 10) || 0;
      var wrap = document.createElement("label");
      wrap.className = "pb-field";
      wrap.innerHTML = '<span>' + entry[1] + '</span><span class="pb-slider-row">' +
        '<input type="range" min="' + entry[2] + '" max="' + entry[3] + '" value="' + value + '" data-slider="' + entry[0] + '">' +
        '<input type="number" min="' + entry[2] + '" max="' + entry[3] + '" value="' + value + '" data-number="' + entry[0] + '"></span>';
      sectionStyles.appendChild(wrap);
    });
  }

  function syncDesignPanel() {
    if (!designTitle) return;
    var section = findSection(selected);
    designTitle.textContent = section ? (section.title || "Section") : "Page design";
    designBadge.textContent = section ? "Section" : "Page";
    document.querySelectorAll('[data-style][data-scope="page"]').forEach(function (input) {
      input.value = (draft.page_style || {})[input.dataset.style] || "#0580c7";
      var text = document.querySelector('[data-style-text="' + input.dataset.style + '"][data-scope="page"]');
      if (text) text.value = (draft.page_style || {})[input.dataset.style] || "";
    });
    document.querySelectorAll('[data-style][data-scope="section"]').forEach(function (input) {
      var value = section && section.style ? section.style[input.dataset.style] : "";
      input.value = value || "#ffffff";
      var text = document.querySelector('[data-style-text="' + input.dataset.style + '"][data-scope="section"]');
      if (text) text.value = value || "";
    });
    document.querySelectorAll("#pb-align button").forEach(function (button) {
      button.classList.toggle("active", !!section && (section.style.align || "left") === button.dataset.align);
    });
    renderSliders();
  }

  function selectSection(id, keepToolbar) {
    selected = id;
    if (!keepToolbar) hideToolbar();
    renderSectionList();
    syncDesignPanel();
    highlightSection();
  }

  function moveSection(id, direction) {
    var index = draft.sections.findIndex(function (s) { return s.id === id; });
    var target = index + direction;
    if (index < 0 || target < 0 || target >= draft.sections.length) return;
    snapshot();
    var item = draft.sections.splice(index, 1)[0];
    draft.sections.splice(target, 0, item);
    syncFrame(); renderSectionList(); markDirty();
  }
  function deleteSection(id) {
    snapshot();
    draft.sections = draft.sections.filter(function (s) { return s.id !== id; });
    if (selected === id) selected = draft.sections.length ? draft.sections[0].id : null;
    syncFrame(); renderSectionList(); syncDesignPanel(); markDirty();
    showToast("Section removed. Publish to update the website.");
  }
  function addSection() {
    openModal("New section", [{ key: "title", label: "Section name", type: "text", value: "New section" }], function (values) {
      snapshot();
      var section = {
        id: newId("section"), title: values.title || "New section", visible: true,
        style: { padding_top: 80, padding_bottom: 80, padding_left: 0, padding_right: 0,
                 margin_top: 0, margin_bottom: 0, background: "", text_color: "",
                 heading_color: "", align: "left", radius: 0, width: 1280 },
        items: [{ id: newId("text"), kind: "text", label: "Text", value: "Write your text here.",
                  path: "", model: "", model_pk: "", field: "", url_field: "", url: "", alt: "", level: 2 }]
      };
      draft.sections.push(section);
      selected = section.id;
      syncFrame(); renderSectionList(); syncDesignPanel(); markDirty();
      showToast("Section added.");
    });
  }
  function addWidget(kind) {
    var section = findSection(selected);
    if (!section) { showToast("Select a section first.", true); return; }
    snapshot();
    var defaults = {
      heading: { kind: "heading", value: "New heading", level: 2, label: "Heading", tag: "h2" },
      text: { kind: "text", value: "New paragraph text.", label: "Text", tag: "p" },
      image: { kind: "image", value: "", alt: "", label: "Image", tag: "figure" },
      button: { kind: "button", value: "Learn more", url: "/", label: "Button", tag: "a" },
      spacer: { kind: "spacer", value: "", label: "Spacer", tag: "div" }
    };
    var base = defaults[kind] || defaults.text;
    var item = { id: newId(kind), kind: base.kind, label: base.label, value: base.value,
                 path: "", model: "", model_pk: "", field: "", url_field: "",
                 url: base.url || "", alt: base.alt || "", level: base.level || 2 };
    section.items.push(item);
    if (liveDoc && sectionMap[selected]) {
      var node = liveDoc.createElement(base.tag);
      if (base.kind === "image") {
        node.innerHTML = '<img src="" alt="" style="max-width:100%;border-radius:12px">';
      } else if (base.kind === "button") {
        node.className = "inline-flex items-center rounded-full bg-hocet px-5 py-2 text-sm font-semibold text-white";
        node.textContent = base.value;
        node.href = base.url;
      } else {
        node.textContent = base.value;
      }
      sectionMap[selected].appendChild(node);
    }
    syncFrame(); markDirty();
    showToast(kind.charAt(0).toUpperCase() + kind.slice(1) + " widget added.");
  }
  function deleteItem(item) {
    snapshot();
    var section = findSection(selected);
    section.items = section.items.filter(function (entry) { return entry.id !== item.id; });
    var el = elementMap[item.id];
    if (el && el.parentElement) el.parentElement.removeChild(el);
    hideToolbar();
    syncFrame(); markDirty();
  }

  function openModal(title, fields, apply) {
    modalTitle.textContent = title;
    modalBody.innerHTML = "";
    fields.forEach(function (field) {
      var label = document.createElement("label");
      label.textContent = field.label;
      if (field.type === "textarea") {
        var area = document.createElement("textarea");
        area.dataset.field = field.key; area.value = field.value || "";
        label.appendChild(area);
      } else {
        var input = document.createElement("input");
        input.type = field.type || "text";
        input.dataset.field = field.key;
        input.value = field.value || "";
        if (field.type === "file") input.accept = "image/*";
        label.appendChild(input);
      }
      modalBody.appendChild(label);
    });
    modalApply = apply;
    modal.hidden = false;
  }
  function closeModal() {
    modal.hidden = true;
    modalApply = null;
    var card = document.getElementById("pb-modal-card");
    if (card) card.classList.remove("wide");
  }
  function readModal() {
    var values = {};
    modalBody.querySelectorAll("[data-field]").forEach(function (input) {
      values[input.dataset.field] = input.files && input.files.length ? input.files[0] : input.value;
    });
    return values;
  }
  function editImage(item) {
    openModal("Change image", [
      { key: "url", label: "Image URL", type: "text", value: item.value || "" },
      { key: "alt", label: "Alt text", type: "text", value: item.alt || "" },
      { key: "file", label: "Or upload a new image", type: "file" }
    ], function (values) {
      function finish(url) {
        snapshot();
        item.value = url || item.value;
        item.alt = values.alt || "";
        syncFrame(); markDirty();
        showToast("Image updated.");
      }
      if (values.file && values.file.size) {
        var data = new FormData();
        data.append("file", values.file);
        fetch(UPLOAD_URL, { method: "POST", credentials: "same-origin", headers: { "X-CSRFToken": TOKEN }, body: data })
          .then(function (r) { return r.json(); })
          .then(function (result) {
            if (!result.ok) { showToast(result.error || "Upload failed.", true); return; }
            finish(result.url);
          }).catch(function () { showToast("Upload failed.", true); });
      } else finish(values.url);
    });
  }
  function editButton(item) {
    openModal("Edit button", [
      { key: "label", label: "Button label", type: "text", value: item.value || "" },
      { key: "url", label: "Link URL", type: "text", value: item.url || "" }
    ], function (values) {
      snapshot();
      item.value = values.label;
      item.url = values.url;
      syncFrame(); markDirty();
      showToast("Button updated.");
    });
  }

  function setStyleValue(key, scope, value) {
    var target = scope === "page" ? draft.page_style : (findSection(selected) || {}).style;
    if (!target) return;
    target[key] = value;
    applyStyles(); syncDesignPanel(); markDirty();
  }
  function undo() {
    if (!undoStack.length) return;
    redoStack.push(clone(draft));
    draft = undoStack.pop();
    syncFrame(); renderSectionList(); syncDesignPanel(); markDirty();
  }
  function redo() {
    if (!redoStack.length) return;
    undoStack.push(clone(draft));
    draft = redoStack.pop();
    syncFrame(); renderSectionList(); syncDesignPanel(); markDirty();
  }

  /* ---------- Wiring ---------- */

  function bind() {
    sectionList.addEventListener("click", function (event) {
      var button = event.target.closest("[data-list-act]");
      var row = event.target.closest("[data-section-id]");
      if (!row) return;
      var id = row.getAttribute("data-section-id");
      if (!button) { selectSection(id); return; }
      event.stopPropagation();
      var action = button.dataset.listAct;
      if (action === "up") moveSection(id, -1);
      else if (action === "down") moveSection(id, 1);
      else if (action === "delete") deleteSection(id);
      else if (action === "toggle") {
        var section = findSection(id);
        if (section) { snapshot(); section.visible = !section.visible; syncFrame(); renderSectionList(); markDirty(); }
      }
    });

    document.getElementById("pb-add-section").addEventListener("click", addSection);
    document.querySelectorAll("[data-widget]").forEach(function (button) {
      button.addEventListener("click", function () { addWidget(button.dataset.widget); });
    });
    document.querySelectorAll("[data-panel-tab]").forEach(function (tab) {
      tab.addEventListener("click", function () {
        document.querySelectorAll("[data-panel-tab]").forEach(function (item) { item.classList.remove("active"); });
        tab.classList.add("active");
        var sections = tab.dataset.panelTab === "sections";
        document.getElementById("pb-sections-panel").classList.toggle("hidden", !sections);
        document.getElementById("pb-widgets-panel").classList.toggle("hidden", sections);
      });
    });
    document.querySelectorAll(".pb-accordion-head").forEach(function (head) {
      head.addEventListener("click", function () { head.parentElement.classList.toggle("open"); });
    });
    if (sectionStyles) sectionStyles.addEventListener("input", function (event) {
      var key = event.target.dataset.slider || event.target.dataset.number;
      if (!key) return;
      var section = findSection(selected);
      if (!section) return;
      snapshot();
      section.style[key] = parseInt(event.target.value, 10) || 0;
      applyStyles(); renderSliders(); markDirty();
    });
    document.querySelectorAll('[data-style][data-scope="page"], [data-style][data-scope="section"]').forEach(function (input) {
      input.addEventListener("input", function () {
        var text = document.querySelector('[data-style-text="' + input.dataset.style + '"][data-scope="' + input.dataset.scope + '"]');
        if (text) text.value = input.value;
        snapshot();
        setStyleValue(input.dataset.style, input.dataset.scope, input.value);
      });
    });
    document.querySelectorAll('[data-style-text][data-scope="page"], [data-style-text][data-scope="section"]').forEach(function (input) {
      input.addEventListener("change", function () {
        var value = input.value.trim();
        var picker = document.querySelector('[data-style="' + input.dataset.styleText + '"][data-scope="' + input.dataset.scope + '"]');
        if (picker && /^#[0-9a-f]{6}$/i.test(value)) picker.value = value;
        snapshot();
        setStyleValue(input.dataset.styleText, input.dataset.scope, value);
      });
    });
    document.querySelectorAll("#pb-align button").forEach(function (button) {
      button.addEventListener("click", function () {
        var section = findSection(selected);
        if (!section) return;
        snapshot();
        section.style.align = button.dataset.align;
        applyStyles(); syncDesignPanel(); markDirty();
      });
    });
    document.querySelectorAll(".pb-device").forEach(function (button) {
      button.addEventListener("click", function () {
        document.querySelectorAll(".pb-device").forEach(function (item) { item.classList.remove("active"); });
        button.classList.add("active");
        var canvas = document.getElementById("pb-canvas");
        canvas.classList.remove("desktop", "tablet", "mobile");
        canvas.classList.add(button.dataset.device);
        document.getElementById("pb-stage-size").textContent =
          button.dataset.device.charAt(0).toUpperCase() + button.dataset.device.slice(1) + " · " +
          (button.dataset.device === "desktop" ? "1280" : button.dataset.device === "tablet" ? "768" : "390") + " px";
      });
    });

    document.getElementById("pb-undo").addEventListener("click", undo);
    document.getElementById("pb-redo").addEventListener("click", redo);
    document.getElementById("pb-publish").addEventListener("click", function () {
      var button = this;
      button.disabled = true;
      button.innerHTML = '<i class="ph ph-spinner-gap"></i> Publishing…';
      request(PUBLISH_URL, { draft: draft }).then(function (result) {
        button.disabled = false;
        button.innerHTML = '<i class="ph ph-rocket-launch"></i> Publish';
        if (!result.ok) { showToast("Publishing failed.", true); return; }
        dirty = false;
        saveState.className = "pb-save-state";
        saveState.innerHTML = '<i class="ph ph-check-circle"></i> Published';
        showToast("Successfully published — your changes are live on the website.");
      }).catch(function () {
        button.disabled = false;
        button.innerHTML = '<i class="ph ph-rocket-launch"></i> Publish';
        showToast("Publishing failed. Please try again.", true);
      });
    });
    modal.querySelectorAll("[data-modal-close]").forEach(function (button) { button.addEventListener("click", closeModal); });
    modalSave.addEventListener("click", function () {
      if (!modalApply) return;
      var apply = modalApply;
      var values = readModal();
      closeModal();
      apply(values);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !modal.hidden) closeModal();
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "s") { event.preventDefault(); save(true); }
    });
    window.addEventListener("beforeunload", function (event) {
      if (!dirty) return;
      event.preventDefault();
      event.returnValue = "";
    });
    if (frame) frame.addEventListener("load", syncFrame);
  }

  function intro() {
    var overlay = document.getElementById("pb-intro");
    var welcome = document.getElementById("pb-intro-welcome");
    setTimeout(function () { welcome.classList.add("show"); }, 900);
    setTimeout(function () { overlay.classList.add("done"); }, 3000);
  }

  renderSectionList();
  syncDesignPanel();
  bind();
  syncFrame();
  intro();
})();
