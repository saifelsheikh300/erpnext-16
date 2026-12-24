/* SHARH: sidebar collapse toggle + soft submenu animation (v16 desk) */
(function () {
  var KEY = "shrh_sidebar_collapsed";
  var BTN = "shrh-sidebar-toggle";

  function getContainer() {
    var c = document.querySelector(".body-sidebar-container");
    if (c) return c;
    var sb = document.querySelector(".body-sidebar");
    return sb ? sb.parentElement : null;
  }

  function sync() {
    var c = getContainer();
    if (!c) return;
    var col = c.classList.contains("shrh-collapsed");
    document.body.classList.toggle("shrh-sidebar-collapsed", col);
    var btn = document.querySelector("." + BTN);
    if (btn) {
      btn.setAttribute("aria-expanded", col ? "false" : "true");
      btn.title = col ? "\u062a\u0648\u0633\u064a\u0639 \u0627\u0644\u0642\u0627\u0626\u0645\u0629" : "\u0637\u064a \u0627\u0644\u0642\u0627\u0626\u0645\u0629";
      var u = btn.querySelector("use");
      if (u) u.setAttribute("href", col ? "#icon-chevron-right" : "#icon-chevron-left");
    }
  }

  function setCollapsed(col, persist) {
    var c = getContainer();
    if (!c) return;
    if (col) { c.classList.add("shrh-collapsed"); c.classList.remove("expanded"); }
    else { c.classList.remove("shrh-collapsed"); c.classList.add("expanded"); }
    sync();
    if (persist) { try { localStorage.setItem(KEY, col ? "1" : "0"); } catch (e) {} }
  }

  function mountToggle() {
    var header = document.querySelector(".body-sidebar .sidebar-header") || document.querySelector(".body-sidebar");
    if (!header) return;
    if (!document.querySelector("." + BTN)) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "btn btn-ghost icon-btn " + BTN;
      b.setAttribute("aria-label", "\u0637\u064a \u0623\u0648 \u062a\u0648\u0633\u064a\u0639 \u0627\u0644\u0642\u0627\u0626\u0645\u0629 \u0627\u0644\u062c\u0627\u0646\u0628\u064a\u0629");
      b.innerHTML = '<svg class="icon icon-sm" aria-hidden="true"><use href="#icon-chevron-left"></use></svg>';
      b.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        var c = getContainer();
        if (!c) return;
        setCollapsed(!c.classList.contains("shrh-collapsed"), true);
      });
      header.appendChild(b);
    }
    var saved = "0";
    try { saved = localStorage.getItem(KEY) || "0"; } catch (e) {}
    setCollapsed(saved === "1", false);
  }

  /* soft open/close for sidebar submenu groups */
  function animateGroup(el) {
    if (!el || el.dataset.shrhAnim === "1") return;
    el.dataset.shrhAnim = "1";
    el.style.overflow = "hidden";
    if (!el.classList.contains("hidden")) el.style.maxHeight = "none";
    var mo = new MutationObserver(function () {
      var hidden = el.classList.contains("hidden");
      if (hidden) {
        if (el.style.maxHeight === "0px") return;
        var h = el.scrollHeight;
        el.style.maxHeight = h + "px";
        el.style.opacity = "1";
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            el.style.maxHeight = "0px";
            el.style.opacity = "0";
          });
        });
      } else {
        if (el.style.maxHeight === "none") return;
        el.style.maxHeight = el.scrollHeight + "px";
        el.style.opacity = "1";
        window.setTimeout(function () {
          if (!el.classList.contains("hidden")) el.style.maxHeight = "none";
        }, 300);
      }
    });
    mo.observe(el, { attributes: true, attributeFilter: ["class"] });
  }

  function scanGroups() {
    var list = document.querySelectorAll(".body-sidebar .sidebar-child-item, .body-sidebar .nested-container");
    for (var i = 0; i < list.length; i++) animateGroup(list[i]);
  }

  function boot() {
    mountToggle();
    scanGroups();
    if (window.frappe && frappe.router && frappe.router.on) {
      frappe.router.on("change", function () { setTimeout(function () { mountToggle(); scanGroups(); }, 350); });
    }
    var mo = new MutationObserver(function () {
      if (!document.querySelector("." + BTN)) mountToggle();
      scanGroups();
    });
    mo.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
