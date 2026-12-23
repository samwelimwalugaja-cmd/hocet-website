(function () {
  "use strict";

  var DEFAULT_MAX_KB = 500;

  function targetBytes(container) {
    var kb = parseInt(container.getAttribute("data-max-kb"), 10);
    return (isNaN(kb) || kb <= 0 ? DEFAULT_MAX_KB : kb) * 1024;
  }

  function formatKb(bytes) {
    return Math.max(1, Math.round(bytes / 1024)) + "KB";
  }

  function readAsDataURL(file) {
    return new Promise(function (resolve, reject) {
      var reader = new FileReader();
      reader.onload = function () { resolve(reader.result); };
      reader.onerror = function () { reject(new Error("The file could not be read.")); };
      reader.readAsDataURL(file);
    });
  }

  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      var image = new Image();
      image.onload = function () { resolve(image); };
      image.onerror = function () { reject(new Error("The image could not be loaded.")); };
      image.src = src;
    });
  }

  function canvasToBlob(canvas, type, quality) {
    return new Promise(function (resolve, reject) {
      try {
        canvas.toBlob(function (blob) {
          if (blob) resolve(blob);
          else reject(new Error("The browser could not encode this image."));
        }, type, quality);
      } catch (error) {
        reject(error);
      }
    });
  }

  function setInputFile(input, file, index) {
    if (!input) return false;
    try {
      var transfer = new DataTransfer();
      var files = input.files ? Array.prototype.slice.call(input.files) : [];
      if (typeof index === "number" && index >= 0 && index < files.length) {
        files.forEach(function (item, i) { transfer.items.add(i === index ? file : item); });
      } else {
        transfer.items.add(file);
      }
      input.files = transfer.files;
    } catch (error) {
      return false;
    }
    input.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }

  function findControl(container, selector) {
    var direct = container.querySelector(selector);
    if (direct) return direct;
    if (selector === 'input[type="file"]' && container.dataset.fieldId) {
      var byId = document.getElementById(container.dataset.fieldId);
      if (byId) return byId;
    }
    var scope = container.closest("[data-field-wrapper], .ce-field, .mb-3") || container.parentElement;
    while (scope) {
      var found = scope.querySelector(selector);
      if (found) return found;
      scope = scope.parentElement;
    }
    return null;
  }

  function toolButton(container, attribute, id) {
    return container.querySelector("[" + attribute + "]") ||
      (id ? document.getElementById(id) : null);
  }

  function currentFile(container) {
    var input = findControl(container, 'input[type="file"]');
    return input && input.files && input.files[0] ? input.files[0] : null;
  }

  function setStatus(container, message, kind) {
    var hint = container.querySelector("[data-media-hint]");
    if (!hint) {
      hint = document.createElement("span");
      hint.className = "w-full text-[11px]";
      hint.setAttribute("data-media-hint", "");
      container.appendChild(hint);
    }
    hint.classList.remove("text-ink/50", "text-hocet", "text-emerald-600", "text-red-600", "font-semibold");
    if (kind === "success") hint.classList.add("text-emerald-600", "font-semibold");
    else if (kind === "error") hint.classList.add("text-red-600", "font-semibold");
    else if (kind === "info") hint.classList.add("text-hocet");
    else hint.classList.add("text-ink/50");
    hint.textContent = message;
  }

  function fileBaseName(name) {
    return String(name || "image").split("/").pop().split("?")[0].replace(/\.[^.]+$/, "") || "image";
  }

  function existingName(src) {
    var extension = /\.png($|\?)/i.test(src) ? ".png" : ".jpg";
    return fileBaseName(src) + extension;
  }

  function existingImage(container) {
    var fieldId = container.dataset.fieldId;
    var preview = null;
    if (fieldId) {
      preview = document.querySelector('[data-preview-for="' + fieldId + '"] img[src]');
    }
    if (!preview && container.parentElement) {
      preview = container.parentElement.querySelector(
        ".image-preview-wrap img[src], .ce-preview img[src], .profile-avatar-preview img[src]"
      );
    }
    if (preview && preview.getAttribute("src")) {
      return { src: preview.src, name: existingName(preview.getAttribute("src")) };
    }
    var direct = container.dataset.existingImage;
    if (direct) {
      var src = /^(https?:\/\/|\/)/i.test(direct) ? direct : "/" + direct;
      return { src: src, name: existingName(src) };
    }
    return null;
  }

  function sourceType(name) {
    return /\.png$/i.test(name) ? "image/png" : "image/jpeg";
  }

  function resolveSource(container) {
    var input = findControl(container, 'input[type="file"]');
    if (!input) return Promise.resolve(null);
    var file = input.files && input.files[0];
    if (file && file.type && file.type.indexOf("image/") === 0) {
      return readAsDataURL(file).then(function (src) {
        return { src: src, name: file.name, type: file.type, input: input, index: 0 };
      });
    }
    var existing = existingImage(container);
    if (existing && input.type === "file") {
      return Promise.resolve({
        src: existing.src,
        name: existing.name,
        type: sourceType(existing.name),
        input: input,
        index: -1
      });
    }
    return Promise.resolve(null);
  }

  function updatePreview(container, file) {
    var preview = container.querySelector("[data-media-preview]");
    if (!preview) return;
    if (!file || !file.type || file.type.indexOf("image/") !== 0) {
      preview.classList.add("hidden");
      preview.removeAttribute("src");
      return;
    }
    readAsDataURL(file).then(function (src) {
      preview.src = src;
      preview.classList.remove("hidden");
    });
  }

  function updateFieldPreview(container, file) {
    var fieldId = container.dataset.fieldId;
    if (!fieldId || !file) return;
    var wrap = document.querySelector('[data-preview-for="' + fieldId + '"]');
    if (!wrap) return;
    readAsDataURL(file).then(function (src) {
      var img = wrap.querySelector("img");
      if (!img) {
        img = document.createElement("img");
        img.className = "h-16 w-16 rounded-lg border border-gray-100 object-cover";
        img.alt = "Current image";
        wrap.appendChild(img);
      }
      img.src = src;
    });
  }

  function checkSize(container) {
    var warning = container.querySelector("[data-size-warning]");
    var file = currentFile(container);
    if (!warning) return;
    if (file && file.size > targetBytes(container)) {
      warning.classList.remove("hidden");
    } else {
      warning.classList.add("hidden");
    }
  }

  function allowDownloadField(container) {
    var form = container.closest("form");
    return form ? form.querySelector('input[name$="allow_download"]') : null;
  }

  function extensionFor(type) {
    if (type === "image/png") return ".png";
    if (type === "image/webp") return ".webp";
    return ".jpg";
  }

  function finishConversion(container, source, blob, type, limit, label) {
    if (!blob) {
      setStatus(container, label + " failed: no image data was produced.", "error");
      return;
    }
    var output = new File([blob], fileBaseName(source.name) + extensionFor(type), {
      type: blob.type || type,
      lastModified: Date.now()
    });
    if (!setInputFile(source.input, output, source.index)) {
      setStatus(container, "Could not apply the new image in this browser.", "error");
      return;
    }
    updatePreview(container, output);
    updateFieldPreview(container, output);
    var message = label + ": " + formatKb(output.size);
    message += output.size <= limit
      ? " (within " + formatKb(limit) + " limit)."
      : " - still above " + formatKb(limit) + ". Try a smaller image.";
    setStatus(container, message, output.size <= limit ? "success" : "error");
  }

  function encodeAtScale(image, type, scale, quality) {
    var width = Math.max(1, Math.round((image.naturalWidth || image.width) * scale));
    var height = Math.max(1, Math.round((image.naturalHeight || image.height) * scale));
    var canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    var context = canvas.getContext("2d");
    if (!context) return Promise.reject(new Error("Canvas is not supported."));
    if (type === "image/jpeg") {
      context.fillStyle = "#ffffff";
      context.fillRect(0, 0, width, height);
    }
    context.drawImage(image, 0, 0, width, height);
    return canvasToBlob(canvas, type, quality);
  }

  function encodeWithinLimit(image, type, limit) {
    var scale = 1;
    var best = null;

    function tryScale() {
      var qualities = type === "image/png" ? [null] : [0.9, 0.8, 0.7, 0.6, 0.5, 0.4];
      var index = 0;

      function tryQuality() {
        if (index >= qualities.length) {
          if (scale <= 0.45) return Promise.resolve(best);
          scale *= 0.85;
          return tryScale();
        }
        var quality = qualities[index++];
        return encodeAtScale(image, type, scale, quality).then(function (blob) {
          if (!best || blob.size < best.size) best = blob;
          if (blob.size <= limit) return blob;
          return tryQuality();
        });
      }

      return tryQuality();
    }

    return tryScale();
  }

  function compressImage(container) {
    var limit = targetBytes(container);
    setStatus(container, "Compressing image...", "info");
    resolveSource(container).then(function (source) {
      if (!source) throw new Error("Choose an image first.");
      return loadImage(source.src).then(function (image) {
        var type = source.type === "image/png" ? "image/png" : "image/jpeg";
        return encodeWithinLimit(image, type, limit).then(function (blob) {
          finishConversion(container, source, blob, type, limit, "New size");
        });
      });
    }).catch(function (error) {
      setStatus(container, "Compression failed: " + (error && error.message ? error.message : "please try another image."), "error");
    });
  }

  function convertToWebP(container) {
    var limit = targetBytes(container);
    var download = allowDownloadField(container);
    if (download && download.checked) {
      setStatus(container, "Allow Download is on, so the image stays JPG/PNG. Untick it to convert to WebP.", "error");
      return;
    }
    setStatus(container, "Converting to WebP...", "info");
    resolveSource(container).then(function (source) {
      if (!source) throw new Error("Choose an image first.");
      return loadImage(source.src).then(function (image) {
        return encodeWithinLimit(image, "image/webp", limit).then(function (blob) {
          finishConversion(container, source, blob, "image/webp", limit, "Converted to WebP");
        });
      });
    }).catch(function (error) {
      setStatus(container, "WebP conversion failed: " + (error && error.message ? error.message : "please try another image."), "error");
    });
  }

  function cropImage(container) {
    resolveSource(container).then(function (source) {
      if (!source) throw new Error("Choose an image first.");
      return loadImage(source.src).then(function () {
        showCrop(container, source);
      });
    }).catch(function (error) {
      setStatus(container, "Cropping failed: " + (error && error.message ? error.message : "choose an image first."), "error");
    });
  }

  function showCrop(container, source) {
    var src = String(source.src).replace(/"/g, "&quot;");
    var target = container.dataset.cropSize || "";
    var match = /^(\d+)\s*[xÃ—]\s*(\d+)$/i.exec(target.trim());
    var targetWidth = match ? parseInt(match[1], 10) : 0;
    var targetHeight = match ? parseInt(match[2], 10) : 0;
    var targetRatio = targetWidth && targetHeight ? targetWidth / targetHeight : 0;
    var initialAdvice = targetRatio
      ? "AI advice: this image area works best at " + targetWidth + "Ã—" + targetHeight +
        " pixels. Drag the sides of the frame to resize it, then save the crop."
      : "AI advice: drag the sides of the frame to resize, then save the crop to update the image.";
    var overlay = document.createElement("div");
    overlay.className = "fixed inset-0 z-[9999] flex items-center justify-center bg-black/60 p-4";
    overlay.innerHTML =
      '<div class="flex max-h-[92vh] w-full max-w-3xl flex-col overflow-hidden rounded-xl bg-white shadow-2xl">' +
        '<div class="flex shrink-0 items-center justify-between border-b border-gray-100 px-5 py-3">' +
          '<h3 class="font-display text-base font-bold text-ink">Crop Image</h3>' +
          '<button type="button" data-crop-close aria-label="Close" class="grid h-8 w-8 place-items-center rounded-lg text-ink/50 hover:bg-gray-50">&#10005;</button>' +
        "</div>" +
        '<div class="relative min-h-0 flex-1 overflow-auto p-5" data-crop-stage>' +
          '<img src="' + src + '" alt="Crop preview" class="block max-h-[55vh] w-full select-none object-contain" draggable="false" data-crop-image>' +
          '<div data-crop-box class="absolute cursor-move border-2 border-white/90 bg-hocet/10 shadow-[0_0_0_9999px_rgba(0,0,0,0.45)]" style="left:10%;top:10%;width:70%;height:70%">' +
            '<span data-crop-edge="top" class="absolute -top-1.5 left-0 right-0 flex h-3 cursor-ns-resize items-center justify-center"><i class="h-0.5 w-8 rounded-full bg-white"></i></span>' +
            '<span data-crop-edge="bottom" class="absolute -bottom-1.5 left-0 right-0 flex h-3 cursor-ns-resize items-center justify-center"><i class="h-0.5 w-8 rounded-full bg-white"></i></span>' +
            '<span data-crop-edge="left" class="absolute -left-1.5 bottom-0 top-0 flex w-3 cursor-ew-resize items-center justify-center"><i class="h-8 w-0.5 rounded-full bg-white"></i></span>' +
            '<span data-crop-edge="right" class="absolute -right-1.5 bottom-0 top-0 flex w-3 cursor-ew-resize items-center justify-center"><i class="h-8 w-0.5 rounded-full bg-white"></i></span>' +
          "</div>" +
        "</div>" +
        '<div class="flex shrink-0 flex-col gap-2 border-t border-gray-100 bg-white px-5 py-3">' +
          '<p data-crop-advice class="rounded-lg bg-hocet-soft/50 px-3 py-2 text-xs font-medium leading-relaxed text-hocet">' + initialAdvice + "</p>" +
          '<div class="flex items-center justify-end gap-2">' +
            '<button type="button" data-crop-close class="rounded-lg border border-gray-200 bg-white px-4 py-2 text-sm font-semibold text-ink/70 hover:bg-gray-50">Cancel</button>' +
            '<button type="button" data-crop-apply class="rounded-lg bg-hocet px-5 py-2 text-sm font-semibold text-white hover:bg-hocet-dark" style="background-color:#0580c7;color:#ffffff">Save Crop</button>' +
          "</div>" +
        "</div>" +
      "</div>";
    document.body.appendChild(overlay);

    var stage = overlay.querySelector("[data-crop-stage]");
    var image = overlay.querySelector("[data-crop-image]");
    var box = overlay.querySelector("[data-crop-box]");
    var edges = overlay.querySelectorAll("[data-crop-edge]");
    var closed = false;

    function close() {
      if (closed) return;
      closed = true;
      document.removeEventListener("keydown", onKeyDown);
      if (overlay.parentNode) overlay.parentNode.removeChild(overlay);
    }
    function onKeyDown(event) {
      if (event.key === "Escape") close();
    }
    document.addEventListener("keydown", onKeyDown);
    overlay.querySelectorAll("[data-crop-close]").forEach(function (button) {
      button.addEventListener("click", close);
    });

    function updateAdvice() {
      var advice = overlay.querySelector("[data-crop-advice]");
      if (!advice || !targetRatio) return;
      var ratio = box.offsetWidth / Math.max(1, box.offsetHeight);
      var difference = Math.abs(ratio - targetRatio) / targetRatio;
      if (difference <= 0.12) {
        advice.textContent = "AI advice: this crop now matches the recommended " +
          targetWidth + "Ã—" + targetHeight + " pixel shape for this image area. Save Crop to apply it.";
        advice.className = "rounded-lg bg-emerald-50 px-3 py-2 text-xs font-semibold leading-relaxed text-emerald-700";
      } else {
        advice.textContent = "AI advice: drag the sides to resize the frame closer to " + targetWidth + "Ã—" +
          targetHeight + " pixels so the photo fits this section neatly.";
        advice.className = "rounded-lg bg-hocet-soft/50 px-3 py-2 text-xs font-medium leading-relaxed text-hocet";
      }
    }

    function pointerMove(event, mode) {
      var bounds = image.getBoundingClientRect();
      var stageBounds = stage.getBoundingClientRect();
      var left = box.offsetLeft;
      var top = box.offsetTop;
      var width = box.offsetWidth;
      var height = box.offsetHeight;
      var x = event.clientX - stageBounds.left;
      var y = event.clientY - stageBounds.top;
      var relX = image.offsetLeft;
      var relY = image.offsetTop;

      var minSize = 60;
      var right = relX + bounds.width;
      var bottom = relY + bounds.height;

      if (mode === "move") {
        left = Math.max(relX, Math.min(x - width / 2, right - width));
        top = Math.max(relY, Math.min(y - height / 2, bottom - height));
      } else if (mode === "resize-left") {
        var rightEdge = left + width;
        left = Math.max(relX, Math.min(x, rightEdge - minSize));
        width = rightEdge - left;
      } else if (mode === "resize-right") {
        width = Math.max(minSize, Math.min(x - left, right - left));
      } else if (mode === "resize-top") {
        var bottomEdge = top + height;
        top = Math.max(relY, Math.min(y, bottomEdge - minSize));
        height = bottomEdge - top;
      } else if (mode === "resize-bottom") {
        height = Math.max(minSize, Math.min(y - top, bottom - top));
      }
      box.style.left = left + "px";
      box.style.top = top + "px";
      box.style.width = width + "px";
      box.style.height = height + "px";
      updateAdvice();
    }

    function draggable(element, mode) {
      element.addEventListener("pointerdown", function (event) {
        event.preventDefault();
        if (mode !== "move") event.stopPropagation();
        element.setPointerCapture(event.pointerId);
        function move(e) { pointerMove(e, mode); }
        function up() {
          element.removeEventListener("pointermove", move);
          element.removeEventListener("pointerup", up);
          element.removeEventListener("pointercancel", up);
        }
        element.addEventListener("pointermove", move);
        element.addEventListener("pointerup", up);
        element.addEventListener("pointercancel", up);
      });
    }
    draggable(box, "move");
    edges.forEach(function (edge) {
      draggable(edge, "resize-" + edge.getAttribute("data-crop-edge"));
    });
    updateAdvice();

    overlay.querySelector("[data-crop-apply]").addEventListener("click", function () {
      var imageBounds = image.getBoundingClientRect();
      var boxBounds = box.getBoundingClientRect();
      if (!imageBounds.width || !imageBounds.height) {
        setStatus(container, "Cropping failed: the image is not visible.", "error");
        close();
        return;
      }
      var scaleX = image.naturalWidth / imageBounds.width;
      var scaleY = image.naturalHeight / imageBounds.height;
      var sx = Math.max(0, (boxBounds.left - imageBounds.left) * scaleX);
      var sy = Math.max(0, (boxBounds.top - imageBounds.top) * scaleY);
      var sw = Math.max(1, Math.min(boxBounds.width * scaleX, image.naturalWidth - sx));
      var sh = Math.max(1, Math.min(boxBounds.height * scaleY, image.naturalHeight - sy));
      var canvas = document.createElement("canvas");
      canvas.width = Math.round(sw);
      canvas.height = Math.round(sh);
      var context = canvas.getContext("2d");
      if (!context) {
        setStatus(container, "Cropping failed: canvas is not supported.", "error");
        close();
        return;
      }
      context.drawImage(image, sx, sy, sw, sh, 0, 0, canvas.width, canvas.height);
      var type = source.type === "image/png" ? "image/png" : "image/jpeg";
      canvasToBlob(canvas, type, 0.92).then(function (blob) {
        if (!blob) {
          setStatus(container, "Cropping failed: no image data was produced.", "error");
          return;
        }
        var output = new File([blob], fileBaseName(source.name) + extensionFor(type), {
          type: blob.type || type,
          lastModified: Date.now()
        });
        if (setInputFile(source.input, output, source.index)) {
          updatePreview(container, output);
          updateFieldPreview(container, output);
          setStatus(container, "Cropped image: " + formatKb(output.size), "success");
        } else {
          setStatus(container, "Could not apply the cropped image in this browser.", "error");
        }
        close();
      }).catch(function () {
        setStatus(container, "Cropping failed. Please try another image.", "error");
        close();
      });
    });
  }

  function initFileInputs() {
    document.querySelectorAll('input[type="file"]').forEach(function (input) {
      if (input.dataset.fileUiReady) return;
      input.dataset.fileUiReady = "true";
      input.classList.add("hocet-file-input");
      if (!input.id) input.id = "hocet-file-" + Math.random().toString(36).slice(2, 9);

      var tools = input.parentElement ? input.parentElement.querySelector("[data-image-tools]") : null;
      var nameLabel = tools ? tools.querySelector("[data-file-name]") : null;
      var chooseLabel = document.querySelector('label[for="' + input.id + '"]') || input.closest("label");

      if (!chooseLabel) {
        chooseLabel = document.createElement("label");
        chooseLabel.setAttribute("for", input.id);
        chooseLabel.className = "inline-flex cursor-pointer items-center gap-1.5 rounded-md bg-hocet px-3 py-2 text-xs font-semibold text-white transition-colors duration-200 hover:bg-[#04609a]";
        chooseLabel.textContent = "Choose Image";
        input.parentNode.insertBefore(chooseLabel, input);
      }

      if (!nameLabel) {
        nameLabel = document.createElement("span");
        nameLabel.className = "ml-2 text-[11px] text-ink/50";
        nameLabel.setAttribute("data-file-name", "");
        input.parentNode.insertBefore(nameLabel, input.nextSibling);
      }

      function updateName() {
        var files = input.files ? Array.prototype.slice.call(input.files) : [];
        nameLabel.textContent = files.length
          ? files.map(function (file) { return file.name + " (" + formatKb(file.size) + ")"; }).join(", ")
          : "No image selected";
      }

      input.addEventListener("change", updateName);
      updateName();
    });
  }

  function initMediaTools() {
    document.querySelectorAll("[data-image-tools], [data-media-tools]").forEach(function (container) {
      var input = findControl(container, 'input[type="file"]');
      if (!input || container.dataset.mediaReady) return;
      container.dataset.mediaReady = "true";

      input.addEventListener("change", function () {
        checkSize(container);
        updatePreview(container, currentFile(container));
      });

      var compressButton = toolButton(container, "data-compress-button", "compress-btn");
      var webpButton = toolButton(container, "data-webp-button", "webp-btn");
      var cropButton = toolButton(container, "data-crop-button", "crop-btn");
      var download = allowDownloadField(container);

      function refreshButtons() {
        var file = currentFile(container);
        var limit = targetBytes(container);
        var hasImage = !!file || !!existingImage(container);
        if (compressButton) {
          compressButton.title = file && file.size <= limit
            ? "Already under " + formatKb(limit) + "; compressing again may reduce it further."
            : "Compress the image to fit under " + formatKb(limit) + ".";
        }
        if (webpButton) {
          var blocked = download && download.checked;
          webpButton.title = blocked
            ? "Allow Download is on: the image stays JPG/PNG. Untick it to convert to WebP."
            : "Convert the image to WebP for a smaller file.";
        }
        if (cropButton) {
          cropButton.title = hasImage ? "Crop the image." : "Choose an image first.";
        }
      }

      if (compressButton) {
        compressButton.addEventListener("click", function () { compressImage(container); });
      }
      if (webpButton) {
        webpButton.addEventListener("click", function () { convertToWebP(container); });
      }
      if (cropButton) {
        cropButton.addEventListener("click", function () { cropImage(container); });
      }
      if (download) download.addEventListener("change", refreshButtons);
      input.addEventListener("change", refreshButtons);
      var file = currentFile(container);
      if (file) updatePreview(container, file);
      refreshButtons();
    });
  }

  function initAITools() {
    var endpoint = document.querySelector('meta[name="ai-suggest-url"]');
    var csrf = document.querySelector('meta[name="csrf-token"]');
    if (!endpoint) return;

    document.querySelectorAll("[data-ai-field]").forEach(function (container) {
      if (container.dataset.aiReady) return;
      var field = findControl(container, "textarea, input[type=text], input:not([type])");
      var tools = container.querySelector("[data-ai-tools]");
      var button = container.querySelector("[data-ai-button]");
      var hint = container.querySelector("[data-ai-hint]");
      if (!field || !tools || !button) return;
      container.dataset.aiReady = "true";

      function checkLength() {
        var words = (field.value || "").trim().split(/\s+/).filter(Boolean).length;
        if (words > 50) {
          tools.classList.remove("hidden");
          tools.classList.add("flex");
          if (hint) hint.textContent = "This text is too long for this field. Reduce it with AI?";
        } else {
          tools.classList.add("hidden");
          tools.classList.remove("flex");
        }
      }
      field.addEventListener("input", checkLength);
      checkLength();

      button.addEventListener("click", function () {
        if (button.disabled) return;
        button.disabled = true;
        var original = button.innerHTML;
        button.textContent = "Working...";
        fetch(endpoint.content, {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrf ? csrf.content : ""
          },
          body: JSON.stringify({ text: field.value, field: container.dataset.fieldLabel || "" })
        })
          .then(function (response) { return response.json(); })
          .then(function (data) {
            if (data.text) {
              field.value = data.text;
              field.dispatchEvent(new Event("input", { bubbles: true }));
            } else if (hint) {
              hint.textContent = data.error || "AI could not shorten this text.";
            }
          })
          .catch(function () {
            if (hint) hint.textContent = "AI is unavailable right now. Please edit manually.";
          })
          .finally(function () {
            button.disabled = false;
            button.innerHTML = original;
          });
      });
    });
  }

  var PHOSPHOR_ICONS = {
    "arrow-right": "arrow-right",
    heart: "heart",
    hands: "hands-clapping",
    graduation: "graduation-cap",
    book: "book-open",
    users: "users-three",
    health: "heartbeat",
    leaf: "leaf",
    home: "house",
    target: "target",
    trophy: "trophy",
    shield: "shield-check",
    palette: "palette",
    download: "download-simple",
    image: "image",
    briefcase: "briefcase",
    calendar: "calendar-blank",
    location: "map-pin",
    phone: "phone",
    mail: "envelope",
    lightbulb: "lightbulb",
    clock: "clock-clockwise",
    chart: "chart-bar",
    eye: "eye",
    check: "check",
    lock: "lock-key",
    edit: "pencil-simple",
    search: "magnifying-glass"
  };

  function renderIconPreview(picker) {
    var select = picker.querySelector("select[data-icon-select]");
    var preview = picker.querySelector("[data-icon-preview]");
    if (!select || !preview) return;
    var name = PHOSPHOR_ICONS[select.value];
    preview.innerHTML = name ? '<i class="ph ph-' + name + '"></i>' : "";
  }

  function initIconPickers() {
    var endpoint = document.querySelector('meta[name="ai-suggest-url"]');
    var csrf = document.querySelector('meta[name="csrf-token"]');
    document.querySelectorAll("[data-icon-picker]").forEach(function (picker) {
      if (picker.dataset.iconReady) {
        renderIconPreview(picker);
        return;
      }
      picker.dataset.iconReady = "true";
      var select = picker.querySelector("select[data-icon-select]");
      var button = picker.querySelector("[data-icon-suggest]");
      var hint = picker.querySelector("[data-icon-hint]");
      renderIconPreview(picker);

      if (select) {
        select.addEventListener("change", function () { renderIconPreview(picker); });
      }
      if (!button || !endpoint) return;

      button.addEventListener("click", function () {
        var form = picker.closest("[data-section-form], [data-cta-form]");
        if (!form) return;
        var labelSuffix = picker.getAttribute("data-label-suffix") || "";
        var contextSuffix = picker.getAttribute("data-context-suffix") || "";
        var labelField = form.querySelector('[name$="-' + labelSuffix + '"]');
        var contextField = form.querySelector('[name$="-' + contextSuffix + '"]');
        var label = labelField ? labelField.value : "";
        var context = contextField ? contextField.value : "";
        if (!label && !context) {
          if (hint) {
            hint.hidden = false;
            hint.textContent = "Add a button name or some text first.";
          }
          return;
        }
        button.disabled = true;
        var original = button.innerHTML;
        button.textContent = "Working...";
        fetch(endpoint.content, {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrf ? csrf.content : ""
          },
          body: JSON.stringify({ action: "icon", label: label, context: context })
        })
          .then(function (response) { return response.json(); })
          .then(function (data) {
            if (data.icon && select) {
              select.value = data.icon;
              renderIconPreview(picker);
              if (hint) {
                hint.hidden = false;
                hint.textContent = data.reason || ("Suggested: " + (data.label || data.icon));
              }
            } else if (hint) {
              hint.hidden = false;
              hint.textContent = data.error || "AI could not suggest an icon.";
            }
          })
          .catch(function () {
            if (hint) {
              hint.hidden = false;
              hint.textContent = "AI is unavailable right now. Choose an icon from the list.";
            }
          })
          .finally(function () {
            button.disabled = false;
            button.innerHTML = original;
          });
      });
    });
  }

  function init() {
    initFileInputs();
    initMediaTools();
    initAITools();
    initIconPickers();
  }

  window.HOCETMediaTools = {
    compressImage: function (container) { compressImage(container); },
    convertToWebP: function (container) { convertToWebP(container); },
    cropImage: function (container) { cropImage(container); },
    refresh: init
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
