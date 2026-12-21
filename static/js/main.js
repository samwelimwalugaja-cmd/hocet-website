document.addEventListener("alpine:init", () => {
  Alpine.data("siteHeader", () => ({
    mobileOpen: false,
    section: "",
    scrolled: false,

    init() {
      this.onScroll();
    },

    onScroll() {
      this.scrolled = window.scrollY > 8;
    },

    toggleMobile() {
      this.mobileOpen = !this.mobileOpen;
      if (!this.mobileOpen) {
        this.section = "";
      }
    },

    closeAll() {
      this.mobileOpen = false;
      this.section = "";
    },

    toggleSection(name) {
      this.section = this.section === name ? "" : name;
    },

    handleResize() {
      if (window.innerWidth >= 1024) {
        this.closeAll();
      }
    },
  }));

  Alpine.data("navDropdown", () => ({
    open: false,

    toggle() {
      this.open = !this.open;
    },

    close() {
      this.open = false;
    },
  }));

  Alpine.data("languageSwitcher", () => ({
    open: false,
  }));

  Alpine.data("heroSlider", (totalSlides = 4) => ({
    active: 0,
    total: totalSlides || 1,
    timer: null,
    reducedMotion: false,

    init() {
      this.reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
      ).matches;

      if (!this.reducedMotion) {
        this.start();
      }
    },

    start() {
      this.stop();

      if (this.reducedMotion) {
        return;
      }

      this.timer = window.setInterval(() => {
        this.active = (this.active + 1) % this.total;
      }, 5200);
    },

    stop() {
      if (this.timer !== null) {
        window.clearInterval(this.timer);
        this.timer = null;
      }
    },

    goTo(index) {
      this.active = index;
      this.start();
    },

    get counterLabel() {
      return (
        String(this.active + 1).padStart(2, "0") +
        " / " +
        String(this.total).padStart(2, "0")
      );
    },

    destroy() {
      this.stop();
    },
  }));

  Alpine.data("contactForm", () => ({
    submitting: false,
    success: "",
    error: "",
    fieldErrors: {},
    idleLabel: "Send Message",
    sendingLabel: "Sending...",

    init() {
      this.idleLabel = this.$el.dataset.sendLabel || this.idleLabel;
      this.sendingLabel = this.$el.dataset.sendingLabel || this.sendingLabel;
    },

    submit() {
      if (this.submitting) {
        return;
      }

      const form = this.$el;
      this.submitting = true;
      this.success = "";
      this.error = "";
      this.fieldErrors = {};

      const body = new FormData(form);
      const csrf = body.get("csrfmiddlewaretoken") || "";

      fetch(form.action, {
        method: "POST",
        body: body,
        credentials: "same-origin",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          "X-CSRFToken": csrf,
          Accept: "application/json",
        },
      })
        .then(async (response) => {
          let data = {};
          try {
            data = await response.json();
          } catch (error) {
            data = {};
          }

          if (!response.ok || data.ok === false) {
            const failure = new Error(
              data.error || "Something went wrong. Please try again."
            );
            failure.data = data;
            throw failure;
          }
          return data;
        })
        .then((data) => {
          this.success = data.message || this.idleLabel;
          form.reset();
        })
        .catch((failure) => {
          this.error = failure.message || "Something went wrong. Please try again.";
          this.fieldErrors = (failure.data && failure.data.errors) || {};
        })
        .finally(() => {
          this.submitting = false;
        });
    },
  }));

  Alpine.data("dismissible", () => ({
    visible: true,
    timer: null,

    init() {
      this.timer = window.setTimeout(() => {
        this.visible = false;
        this.timer = null;
      }, 8000);
    },

    dismiss() {
      this.visible = false;
      if (this.timer !== null) {
        window.clearTimeout(this.timer);
        this.timer = null;
      }
    },

    destroy() {
      if (this.timer !== null) {
        window.clearTimeout(this.timer);
      }
    },
  }));

  Alpine.data("backToTop", () => ({
    visible: false,
    timer: null,

    init() {
      this.onScroll();
    },

    onScroll() {
      if (window.scrollY < 240) {
        this.hide();
        return;
      }

      if (this.visible || this.timer !== null) {
        return;
      }

      this.timer = window.setTimeout(() => {
        this.visible = true;
        this.timer = null;
      }, 1000);
    },

    hide() {
      if (this.timer !== null) {
        window.clearTimeout(this.timer);
        this.timer = null;
      }

      this.visible = false;
    },

    toTop() {
      const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
      ).matches;

      window.scrollTo({
        top: 0,
        behavior: reducedMotion ? "auto" : "smooth",
      });
    },

    destroy() {
      if (this.timer !== null) {
        window.clearTimeout(this.timer);
      }
    },
  }));

  Alpine.data("photoCarousel", () => ({
    atStart: true,
    atEnd: false,
    observer: null,
    frame: null,

    init() {
      this.frame = window.requestAnimationFrame(() => this.update());
      const track = this.$refs.track;

      if (track && window.ResizeObserver) {
        this.observer = new ResizeObserver(() => this.update());
        this.observer.observe(track);
      }
    },

    onScroll() {
      this.update();
    },

    update() {
      const track = this.$refs.track;

      if (!track) {
        return;
      }

      const maxScroll = track.scrollWidth - track.clientWidth;
      this.atStart = track.scrollLeft <= 4;
      this.atEnd = maxScroll <= 4 || track.scrollLeft >= maxScroll - 4;
    },

    step() {
      const track = this.$refs.track;

      if (!track) {
        return 0;
      }

      const card = track.querySelector("[data-photo-card]");

      if (!card) {
        return track.clientWidth * 0.85;
      }

      const styles = window.getComputedStyle(track);
      const gap = parseFloat(styles.columnGap || styles.gap) || 0;

      return card.getBoundingClientRect().width + gap;
    },

    slide(direction) {
      const track = this.$refs.track;

      if (!track) {
        return;
      }

      const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
      ).matches;

      track.scrollBy({
        left: this.step() * direction,
        behavior: reducedMotion ? "auto" : "smooth",
      });
    },

    scrollPrev() {
      this.slide(-1);
    },

    scrollNext() {
      this.slide(1);
    },

    destroy() {
      if (this.frame !== null) {
        window.cancelAnimationFrame(this.frame);
      }

      if (this.observer) {
        this.observer.disconnect();
      }
    },
  }));

  Alpine.data("photoLightbox", () => ({
    isOpen: false,
    photos: [],
    index: 0,
    touchStartX: 0,
    touchStartY: 0,

    init() {
      this.photos = Array.from(
        this.$el.querySelectorAll("[data-lightbox-photo]")
      ).map((image) => ({
        src: image.getAttribute("src"),
        name: image.getAttribute("data-download-name") || "hocet-photo.jpg",
        downloadable: image.getAttribute("data-allow-download") !== "false",
      }));

      this.$watch("isOpen", (value) => {
        document.body.style.overflow = value ? "hidden" : "";
      });
    },

    destroy() {
      document.body.style.overflow = "";
    },

    openAt(position) {
      if (!this.photos.length) {
        return;
      }
      this.index = position;
      this.isOpen = true;
    },

    startTouch(event) {
      const touch = event.changedTouches[0];
      if (!touch) {
        return;
      }
      this.touchStartX = touch.clientX;
      this.touchStartY = touch.clientY;
    },

    endTouch(event) {
      const touch = event.changedTouches[0];
      if (!touch) {
        return;
      }
      const deltaX = touch.clientX - this.touchStartX;
      const deltaY = touch.clientY - this.touchStartY;
      if (Math.abs(deltaX) < 50 || Math.abs(deltaX) < Math.abs(deltaY) * 1.5) {
        return;
      }
      if (deltaX < 0) {
        this.next();
      } else {
        this.prev();
      }
    },

    next() {
      if (!this.photos.length) {
        return;
      }
      this.index = (this.index + 1) % this.photos.length;
    },

    prev() {
      if (!this.photos.length) {
        return;
      }
      this.index = (this.index - 1 + this.photos.length) % this.photos.length;
    },
  }));

  Alpine.data("eventSearch", () => ({
    query: "",

    normalize(value) {
      return String(value || "")
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .trim();
    },

    matches(value) {
      const term = this.normalize(this.query);

      if (!term) {
        return false;
      }

      return this.normalize(value).includes(term);
    },

    countMatches(kind) {
      if (!this.isSearching) {
        return 0;
      }

      const results = this.$refs.results;

      if (!results) {
        return 0;
      }

      const elements = results.querySelectorAll(
        `[data-search-kind="${kind}"]`
      );

      return Array.from(elements).filter((element) =>
        this.matches(element.dataset.search)
      ).length;
    },

    get isSearching() {
      return this.normalize(this.query).length > 0;
    },

    get typeResultCount() {
      return this.countMatches("type");
    },

    get albumResultCount() {
      return this.countMatches("album");
    },

    get resultCount() {
      return this.typeResultCount + this.albumResultCount;
    },

    get hasResults() {
      return this.resultCount > 0;
    },

    clear() {
      this.query = "";
    },
  }));

  Alpine.data(
    "pledgeForm",
    (
      initialAmount,
      initialMethod = "mobile_money",
      initialNetwork = "",
      initialRecurring = false,
      initialInterval = "monthly"
    ) => ({
      amount: String(initialAmount || "20000"),
      paymentMethod: initialMethod || "mobile_money",
      mobileNetwork: initialNetwork || "",
      isRecurring: Boolean(initialRecurring),
      recurringInterval: initialInterval || "monthly",

      setAmount(value) {
        this.amount = String(value);
      },
    })
  );

  Alpine.data("orderForm", () => ({
    unit: "",
    quantity: 1,
    unitPrices: {},
    unitLabels: {},

    init() {
      const options = this.$el.querySelectorAll("[data-unit-option]");

      options.forEach((option) => {
        this.unitPrices[option.value] = Number(option.dataset.unitPrice) || 0;
        const label = option.closest("label");
        const labelText = label ? label.querySelector("[data-unit-label]") : null;
        this.unitLabels[option.value] = labelText ? labelText.textContent.trim() : "";
      });

      const initialUnit = this.$el.dataset.initialUnit || "";
      const hasInitialUnit = Array.from(options).some(
        (option) => option.value === initialUnit
      );

      this.unit = hasInitialUnit
        ? initialUnit
        : options.length
          ? options[0].value
          : initialUnit;

      const initialQuantity = Number(this.$el.dataset.initialQuantity);
      if (Number.isFinite(initialQuantity) && initialQuantity > 0) {
        this.quantity = Math.floor(initialQuantity);
      }
    },

    get currentPrice() {
      return Number(this.unitPrices[this.unit] || 0);
    },

    get currentUnitLabel() {
      return this.unitLabels[this.unit] || "";
    },

    get currentQuantity() {
      const value = parseInt(this.quantity, 10);
      return Number.isFinite(value) && value > 0 ? value : 1;
    },

    get totalPrice() {
      return this.currentPrice * this.currentQuantity;
    },

    get currentPriceLabel() {
      return this.formatPrice(this.currentPrice);
    },

    get totalPriceLabel() {
      return this.formatPrice(this.totalPrice);
    },

    formatPrice(value) {
      return new Intl.NumberFormat("en-TZ").format(value || 0);
    },

    decrease() {
      this.quantity = Math.max(1, this.currentQuantity - 1);
    },

    increase() {
      this.quantity = this.currentQuantity + 1;
    },

    normalize() {
      this.quantity = this.currentQuantity;
    },
  }));

  Alpine.data("paymentMethods", () => ({
    copied: "",
    timer: null,
    modal: null,
    cardDone: false,
    paypalDone: false,
    card: { name: "", number: "", month: "", year: "", cvv: "" },
    paypal: { email: "" },

    copy(value, key) {
      const done = () => {
        this.copied = key;
        this.reset();
      };

      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard
          .writeText(value)
          .then(done)
          .catch(() => this.fallbackCopy(value, done));
        return;
      }

      this.fallbackCopy(value, done);
    },

    fallbackCopy(value, done) {
      const field = document.createElement("textarea");
      field.value = value;
      field.setAttribute("readonly", "");
      field.style.position = "fixed";
      field.style.opacity = "0";
      document.body.appendChild(field);
      field.select();

      try {
        document.execCommand("copy");
        done();
      } catch (error) {
        this.copied = "";
      }

      document.body.removeChild(field);
    },

    reset() {
      if (this.timer !== null) {
        window.clearTimeout(this.timer);
      }

      this.timer = window.setTimeout(() => {
        this.copied = "";
        this.timer = null;
      }, 2200);
    },

    openCard() {
      this.cardDone = false;
      this.modal = "card";
    },

    openPaypal() {
      this.paypalDone = false;
      this.modal = "paypal";
    },

    closeModal() {
      this.modal = null;
      this.card = { name: "", number: "", month: "", year: "", cvv: "" };
      this.paypal = { email: "" };
    },

    submitCard() {
      this.cardDone = true;
      window.open("https://www.selcom.co.tz/", "_blank", "noopener");
    },

    submitPaypal() {
      this.paypalDone = true;
      window.open(
        "https://www.paypal.com/donate/?business=info%40hocet.ac.tz&currency_code=USD",
        "_blank",
        "noopener"
      );
    },

    destroy() {
      if (this.timer !== null) {
        window.clearTimeout(this.timer);
      }
    },
  }));

  Alpine.data("statCounters", (savedTargets = [20, 500, 4, 100]) => {
    const parsed = (Array.isArray(savedTargets) ? savedTargets : []).map((value) => {
      const number = parseFloat(String(value).replace(/[^0-9.-]/g, ""));
      return Number.isFinite(number) ? number : 0;
    });
    const targets = parsed.length ? parsed : [20, 500, 4, 100];

    return {
    started: false,
    observer: null,
    values: targets.map(() => 0),
    targets: targets,

    init() {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        this.values = [...this.targets];
        this.started = true;
        return;
      }

      this.observer = new IntersectionObserver(
        (entries) => {
          if (entries.some((entry) => entry.isIntersecting)) {
            this.start();
            this.observer.disconnect();
            this.observer = null;
          }
        },
        { threshold: 0.35 }
      );

      this.observer.observe(this.$el);
    },

    start() {
      if (this.started) {
        return;
      }

      this.started = true;

      const duration = 1800;
      const startTime = performance.now();

      const tick = (now) => {
        const progress = Math.min((now - startTime) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);

        this.values = this.targets.map((target) => Math.round(target * eased));

        if (progress < 1) {
          window.requestAnimationFrame(tick);
        }
      };

      window.requestAnimationFrame(tick);
    },

    destroy() {
      if (this.observer) {
        this.observer.disconnect();
      }
    },
    };
  });
});

document.addEventListener("DOMContentLoaded", () => {
  if (window.AOS) {
    window.AOS.init({
      duration: 750,
      easing: "ease-out-cubic",
      offset: 70,
      once: true,
      disable: window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    });
  }
});

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("img[data-blur-up]").forEach((image) => {
    const reveal = () => {
      image.classList.remove("opacity-0");
      image.classList.add("opacity-100");
    };
    if (image.complete && image.naturalWidth) {
      reveal();
    } else {
      image.addEventListener("load", reveal, { once: true });
    }
  });
});
