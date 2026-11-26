/**
 * NeurON Liquid Glass — scroll compact, section indicators, refraction gate.
 * Keep under ~200 lines; do not touch i18n / price / analytics logic.
 */
(function () {
  "use strict";

  const root = document.documentElement;
  const header = document.getElementById("header");
  const headerInner = header && header.querySelector(".header-inner");
  const nav = header && header.querySelector(".nav");
  const langSwitch = header && header.querySelector(".lang-switch");
  const tabbar = document.querySelector(".lg-tabbar");
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const reduceTransp = matchMedia("(prefers-reduced-transparency: reduce)").matches;

  const isChromium = !!(
    navigator.userAgentData &&
    navigator.userAgentData.brands &&
    navigator.userAgentData.brands.some(function (b) { return b.brand === "Chromium"; })
  );
  const lowEnd =
    (navigator.deviceMemory && navigator.deviceMemory <= 2) ||
    (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4) ||
    (navigator.connection && navigator.connection.saveData);

  if (lowEnd) root.classList.add("lg-lite");

  /* ---- sliding indicator helper ---- */
  function moveIndicator(indicator, target, container) {
    if (!indicator || !container) return;
    if (!target || !target.offsetWidth) {
      indicator.style.opacity = "0";
      return;
    }
    const cRect = container.getBoundingClientRect();
    const tRect = target.getBoundingClientRect();
    /* absolute children are placed from the padding box → drop the border */
    const left = tRect.left - cRect.left - container.clientLeft + container.scrollLeft;
    indicator.style.opacity = "";
    indicator.style.width = tRect.width + "px";
    indicator.style.transform = "translateX(" + left + "px)";
  }

  /* ---- nav indicator ---- */
  let navIndicator = null;
  if (nav) {
    navIndicator = document.createElement("span");
    navIndicator.className = "lg-nav-indicator";
    navIndicator.setAttribute("aria-hidden", "true");
    nav.prepend(navIndicator);
  }

  /* ---- lang indicator ---- */
  let langIndicator = null;
  var syncLang = null;
  if (langSwitch) {
    langSwitch.classList.add("lg-surface", "lg-surface--pill", "lg-has-indicator");
    langIndicator = document.createElement("span");
    langIndicator.className = "lg-lang-indicator";
    langIndicator.setAttribute("aria-hidden", "true");
    langSwitch.prepend(langIndicator);
    syncLang = function () {
      const active =
        langSwitch.querySelector("a.is-active, a[aria-pressed='true']") ||
        langSwitch.querySelector("a");
      moveIndicator(langIndicator, active, langSwitch);
    };
    syncLang();
    langSwitch.addEventListener("click", function () {
      requestAnimationFrame(syncLang);
    });
    window.addEventListener("neuron:langchange", function () {
      requestAnimationFrame(syncLang);
    });
    /* i18n applies the saved/URL language on DOMContentLoaded without an event */
    if ("MutationObserver" in window) {
      new MutationObserver(function () { requestAnimationFrame(syncLang); })
        .observe(langSwitch, { subtree: true, attributes: true, attributeFilter: ["class", "aria-pressed"] });
    }
  }

  /* ---- section observer (desktop nav + mobile tabbar) ---- */
  const sectionIds = ["services", "prices", "doctors", "about", "tech", "contacts"];
  const sectionEls = sectionIds
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean)
    .sort(function (a, b) {
      /* DOM order (prices sit after FAQ), not menu order */
      return a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1;
    });

  function setActiveSection(id) {
    if (nav) {
      nav.querySelectorAll("a").forEach(function (a) {
        const match = a.getAttribute("href") === "#" + id;
        if (match) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      });
      const active = nav.querySelector('a[aria-current="true"]');
      moveIndicator(navIndicator, active, nav);
    }
    if (tabbar) {
      const tabs = tabbar.querySelectorAll(".lg-tab");
      let activeTab = null;
      tabs.forEach(function (tab) {
        const match = tab.getAttribute("href") === "#" + id;
        if (match) {
          tab.setAttribute("aria-current", "true");
          activeTab = tab;
        } else {
          tab.removeAttribute("aria-current");
        }
      });
      const indicator = tabbar.querySelector(".lg-tabbar__indicator");
      moveIndicator(indicator, activeTab, tabbar);
    }
  }

  /* Active section = last one whose top passed 40% of the viewport.
     Nothing is active over the hero; the last section wins at page bottom. */
  let activeId = undefined;
  function computeActive() {
    if (!sectionEls.length) return;
    const line = window.innerHeight * 0.4;
    let id = null;
    sectionEls.forEach(function (el) {
      if (el.getBoundingClientRect().top <= line) id = el.id;
    });
    const doc = document.documentElement;
    if (window.innerHeight + (window.scrollY || 0) >= doc.scrollHeight - 4) {
      id = sectionEls[sectionEls.length - 1].id;
    }
    if (id !== activeId) {
      activeId = id;
      setActiveSection(id);
    }
  }
  function resyncIndicators() {
    activeId = undefined;
    computeActive();
    if (activeId === null) setActiveSection(null);
    if (langSwitch && typeof syncLang === "function") syncLang();
  }

  /* ---- scroll direction → compact header / tabbar ---- */
  let lastY = window.scrollY || 0;
  let ticking = false;

  function onScroll() {
    const y = window.scrollY || 0;
    if (!reduceMotion) {
      if (header) {
        if (y > 120 && y > lastY) header.classList.add("is-compact");
        else if (y < lastY || y < 80) header.classList.remove("is-compact");
      }
      if (y > lastY && y > 80) root.classList.add("lg-scrolling-down");
      else root.classList.remove("lg-scrolling-down");
    }
    lastY = y;
    computeActive();
    ticking = false;
  }

  {
    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          requestAnimationFrame(onScroll);
          ticking = true;
        }
      },
      { passive: true }
    );
  }

  /* ---- button specular under cursor ---- */
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) {
    document.addEventListener(
      "pointermove",
      function (e) {
        const btn = e.target.closest && e.target.closest(".btn-primary");
        if (!btn) return;
        const r = btn.getBoundingClientRect();
        btn.style.setProperty("--mx", e.clientX - r.left + "px");
        btn.style.setProperty("--my", e.clientY - r.top + "px");
      },
      { passive: true }
    );
  }

  /* ---- Chromium desktop refraction (header capsule only) ---- */
  function makeDisplacementMap(w, h, radius, edge) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const ctx = c.getContext("2d");
    if (!ctx) return "";
    const img = ctx.createImageData(w, h);
    const data = img.data;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const qx = Math.max(Math.abs(x - w / 2) - (w / 2 - radius), 0);
        const qy = Math.max(Math.abs(y - h / 2) - (h / 2 - radius), 0);
        const hypot = Math.hypot(qx, qy) || 1;
        const d = radius - hypot;
        const k = d < edge ? Math.pow(1 - d / edge, 2) : 0;
        const nx = Math.sign(x - w / 2) * (qx > 0 ? qx / hypot : 0);
        const ny = Math.sign(y - h / 2) * (qy > 0 ? qy / hypot : 0);
        const i = (y * w + x) * 4;
        data[i] = 128 - nx * k * 127;
        data[i + 1] = 128 - ny * k * 127;
        data[i + 2] = 128;
        data[i + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    return c.toDataURL();
  }

  if (
    isChromium &&
    !lowEnd &&
    !reduceTransp &&
    matchMedia("(min-width: 981px)").matches &&
    headerInner
  ) {
    headerInner.classList.add("lg-refract");
    const map = document.getElementById("lg-refract-map");
    if (map) {
      const build = function () {
        const rect = headerInner.getBoundingClientRect();
        const w = Math.max(1, Math.round(rect.width));
        const h = Math.max(1, Math.round(rect.height));
        const href = makeDisplacementMap(w, h, Math.min(h / 2, 30), 14);
        map.setAttribute("width", String(w));
        map.setAttribute("height", String(h));
        map.setAttribute("href", href);
        map.setAttributeNS("http://www.w3.org/1999/xlink", "href", href);
        headerInner.classList.add("is-refracting");
      };
      build();
      if ("ResizeObserver" in window) {
        let t;
        new ResizeObserver(function () {
          clearTimeout(t);
          t = setTimeout(build, 150);
        }).observe(headerInner);
      }
    }
  }

  /* ---- ensure header / contacts / footer glass classes ---- */
  if (headerInner) {
    headerInner.classList.add("lg-surface", "lg-surface--pill");
  }
  const footer = document.querySelector("footer.footer");
  if (footer) footer.classList.add("lg-surface");
  const contactsBox = document.querySelector("#contacts aside.callback-box, #contacts .callback-box");
  if (contactsBox) contactsBox.classList.add("lg-surface", "lg-surface--strong");

  /* Indicator positions depend on layout that changes after this script runs:
     i18n texts (DOMContentLoaded), web fonts, the preloader/GSAP intro, resize,
     header compact transition. Re-measure on all of them. */
  requestAnimationFrame(resyncIndicators);
  document.addEventListener("DOMContentLoaded", function () { requestAnimationFrame(resyncIndicators); });
  window.addEventListener("load", resyncIndicators);
  window.addEventListener("neuron:langchange", function () { setTimeout(resyncIndicators, 50); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(resyncIndicators);
  let resizeT;
  window.addEventListener("resize", function () {
    clearTimeout(resizeT);
    resizeT = setTimeout(resyncIndicators, 120);
  });
  if (header) header.addEventListener("transitionend", function (e) {
    if (e.propertyName === "height" || e.propertyName === "max-width") resyncIndicators();
  });
  if ("MutationObserver" in window && document.body) {
    new MutationObserver(function () { setTimeout(resyncIndicators, 60); })
      .observe(document.body, { attributes: true, attributeFilter: ["class"] });
  }
})();
