/* =========================================================
   Case study pages + logo gallery — small shared script
   (theme, mobile nav, scroll state, table of contents)
   ========================================================= */
(function () {
  "use strict";

  const html = document.documentElement;
  const $ = (sel, ctx) => (ctx || document).querySelector(sel);
  const $$ = (sel, ctx) => Array.from((ctx || document).querySelectorAll(sel));

  /* ---------- Theme ---------- */
  const themeBtn = $("#theme-toggle");
  const metaTheme = document.querySelector('meta[name="theme-color"]');

  const setTheme = (theme, persist = true) => {
    html.dataset.theme = theme;
    const dark = theme === "dark";
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", String(dark));
      themeBtn.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    }
    if (metaTheme) metaTheme.setAttribute("content", dark ? "#05080f" : "#f4f7fd");
    if (persist) {
      try { localStorage.setItem("ad-theme", theme); } catch (error) { /* private mode */ }
    }
  };

  setTheme(html.dataset.theme === "dark" ? "dark" : "light", false);
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      setTheme(html.dataset.theme === "dark" ? "light" : "dark");
    });
  }

  /* ---------- Mobile navigation ---------- */
  const navToggle = $("#nav-toggle");
  const nav = $("#site-nav");

  const closeNav = () => {
    if (!nav || !navToggle) return;
    nav.classList.remove("is-open");
    navToggle.classList.remove("is-open");
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "Open menu");
    document.body.classList.remove("is-locked");
  };

  if (navToggle && nav) {
    navToggle.addEventListener("click", () => {
      const open = nav.classList.toggle("is-open");
      navToggle.classList.toggle("is-open", open);
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      document.body.classList.toggle("is-locked", open);
    });
    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) closeNav();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeNav();
    });
  }

  /* ---------- Header shadow ---------- */
  const header = $(".site-header");
  if (header) {
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- Footer year ---------- */
  const year = $("#year");
  if (year) year.textContent = String(new Date().getFullYear());

  /* ---------- Table of contents active state ---------- */
  const tocLinks = $$(".cs-toc a");
  const sections = tocLinks
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);

  if (sections.length && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          tocLinks.forEach((link) => {
            link.classList.toggle(
              "is-active",
              link.getAttribute("href") === `#${entry.target.id}`
            );
          });
        });
      },
      { rootMargin: "-20% 0px -65% 0px" }
    );
    sections.forEach((section) => observer.observe(section));
  }
})();

/* ---------- Case study filters (work/index.html) ---------- */
(function () {
  "use strict";
  const filters = document.querySelector(".cases-filters");
  const grid = document.getElementById("cases-grid");
  if (!filters || !grid) return;
  const cards = Array.from(grid.querySelectorAll(".case-card"));
  const empty = document.getElementById("cases-empty");

  filters.addEventListener("click", (event) => {
    const chip = event.target.closest("[data-case-filter]");
    if (!chip) return;
    const key = chip.dataset.caseFilter;
    filters.querySelectorAll("[data-case-filter]").forEach((item) => {
      const active = item === chip;
      item.classList.toggle("is-active", active);
      item.setAttribute("aria-pressed", String(active));
    });
    let shown = 0;
    cards.forEach((card) => {
      const match = key === "all" || (card.dataset.cats || "").split(" ").includes(key);
      card.hidden = !match;
      if (match) shown += 1;
    });
    if (empty) empty.hidden = shown > 0;
  });
})();

/* ---------------------------------------------------------
   Forms: send in place via FormSubmit, show an inline result
   --------------------------------------------------------- */
(function () {
  var PUBLIC_EMAIL = "abuzer@me.com";
  document.querySelectorAll("form[data-ajax-form]").forEach(function (form) {
    var button = form.querySelector('button[type="submit"]');
    var status = form.querySelector(".form-status");
    var label = button ? button.innerHTML : "";
    var setStatus = function (kind, html) {
      if (!status) return;
      status.className = "form-status" + (kind ? " is-" + kind : "");
      status.innerHTML = html || "";
    };
    var fields = form.querySelectorAll("input:not([type=hidden]), textarea, select");
    form.addEventListener("focusout", function (event) {
      if (event.target.matches && event.target.matches("input, textarea, select")) event.target.classList.add("is-touched");
    });
    form.addEventListener("reset", function () {
      fields.forEach(function (el) { el.classList.remove("is-touched"); });
    });
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      setStatus("", "");
      if (!form.checkValidity()) {
        fields.forEach(function (el) { el.classList.add("is-touched"); });
        form.reportValidity();
        return;
      }
      if (button) { button.disabled = true; button.textContent = "Sending…"; }
      var endpoint = form.action.replace("formsubmit.co/", "formsubmit.co/ajax/");
      fetch(endpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } })
        .then(function (response) {
          return response.json().catch(function () { return {}; }).then(function (result) {
            if (!response.ok || result.success === false || result.success === "false") {
              if (String(result.message || "").toLowerCase().indexOf("activat") !== -1) {
                console.info("FormSubmit: confirm the activation email in the inbox this form sends to.");
              }
              throw new Error(result.message || "failed");
            }
          });
        })
        .then(function () {
          form.reset();
          setStatus("success", "Thanks, your message was sent. I’ll reply soon.");
        })
        .catch(function () {
          setStatus("error", 'Couldn’t send just now. Please email <a href="mailto:' + PUBLIC_EMAIL + '">' + PUBLIC_EMAIL + "</a> instead.");
        })
        .then(function () {
          if (button) { button.disabled = false; button.innerHTML = label; }
        });
    });
  });
})();
