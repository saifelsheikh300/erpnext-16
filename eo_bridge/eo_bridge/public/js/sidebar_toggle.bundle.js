/* SHRH: sidebar collapse toggle, reference grid-row submenu motion, one-blue tiles.
 *
 * Toggle: a panel glyph in the sidebar foot, pushed to the inner edge (left in RTL)
 * and pinned to that edge on desktop, per the ERP Pro dashboard source Saif sent.
 * Collapse: width on the aside; labels fade with a slight delay so the width leads.
 * Submenus: the row track is 0fr from the start and the transition is declared with
 * it, so both endpoints are fr values and the browser interpolates the row. The
 * padding lives on the inner wrapper, never on the animated track.
 * Tiles: Frappe's desktop template only knows logo_url or a grey letter box, so the
 * tile is pointed at the sprite icon and painted ERPNext's own blue here.
 */
(function () {
  var KEY = "shrh_sidebar_collapsed";
  var BTN = "shrh-sidebar-toggle";

  function tileColor() {
    var v = getComputedStyle(document.documentElement).getPropertyValue("--blue-500").trim();
    return v || "#0d8ef8";
  }

  function sidebar() {
    return document.querySelector(".body-sidebar");
  }

  function container() {
    return document.querySelector(".body-sidebar-container") || (sidebar() && sidebar().parentElement);
  }

  function sync() {
    var c = container();
    if (!c) return;
    var collapsed = c.classList.contains("shrh-collapsed");
    document.body.classList.toggle("shrh-sidebar-collapsed", collapsed);
    var btn = document.querySelector("." + BTN);
    if (btn) {
      btn.setAttribute("aria-expanded", collapsed ? "false" : "true");
      btn.setAttribute("aria-label", collapsed ? "توسيع القائمة الجانبية" : "طي القائمة الجانبية");
      btn.setAttribute("title", collapsed ? "توسيع القائمة" : "طي القائمة");
    }
  }

  function setCollapsed(collapsed, persist) {
    var c = container();
    if (!c) return;
    if (collapsed) {
      c.classList.add("shrh-collapsed");
      c.classList.remove("expanded");
    } else {
      c.classList.remove("shrh-collapsed");
      c.classList.add("expanded");
    }
    sync();
    if (persist) {
      try { localStorage.setItem(KEY, collapsed ? "1" : "0"); } catch (e) {}
    }
  }

  /* شريط الفوتر كان بيطلع أغمق من السايدبار في السكرين شوت. الحل: نقيس لون
   السايدبار الفعلي ونحطه على الفوتر نفسه، ونشيل أي border/shadow. */
  function paintFoot(foot) {
    if (!foot) return;
    var sb = document.querySelector(".body-sidebar") ||
             document.querySelector(".standard-sidebar") ||
             document.querySelector(".body-sidebar-container");
    if (!sb) return;
    var col = getComputedStyle(sb).backgroundColor;
    if (col && col !== "rgba(0, 0, 0, 0)" && col !== "transparent") {
      foot.style.background = col;
    }
    foot.style.borderTop = "0";
    foot.style.boxShadow = "none";
  }

  function mountToggle() {
    var sb = sidebar();
    if (!sb) return;
    var btn = document.querySelector("." + BTN);
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-reset " + BTN;
      btn.setAttribute("aria-label", "طي القائمة");
      var hasSprite = !!document.getElementById("icon-panel-right-close");
      btn.innerHTML = hasSprite
        ? '<svg class="icon icon-sm" aria-hidden="true"><use href="#icon-panel-right-close"></use></svg>'
        : '<svg class="icon icon-sm" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/><path d="m8 9 3 3-3 3"/></svg>';
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        var c = container();
        if (!c) return;
        setCollapsed(!c.classList.contains("shrh-collapsed"), true);
      });
    }
    var foot = sb.querySelector(".shrh-sidebar-foot");
    if (!foot) {
      foot = document.createElement("div");
      foot.className = "shrh-sidebar-foot";
      sb.appendChild(foot);
    }
    paintFoot(foot);
    var line = foot.querySelector(".shrh-foot-line");
    if (!line) {
      line = document.createElement("div");
      line.className = "shrh-foot-line";
      foot.appendChild(line);
    }
    if (btn.parentElement !== line) line.appendChild(btn);
    var saved = "0";
    try { saved = localStorage.getItem(KEY) || "0"; } catch (e) {}
    setCollapsed(saved === "1", false);
  }

  /* One child wrapper per group: the animated grid track stays empty of padding. */
  function wrapGroups() {
    var groups = document.querySelectorAll(".body-sidebar .sidebar-child-item");
    for (var i = 0; i < groups.length; i++) {
      var g = groups[i];
      if (g.querySelector(":scope > .shrh-submenu-inner")) continue;
      var inner = document.createElement("div");
      inner.className = "shrh-submenu-inner";
      while (g.firstChild) inner.appendChild(g.firstChild);
      g.appendChild(inner);
    }
  }

  function fixTile(a) {
    var name = a.getAttribute("data-icon");
    if (name) {
      var use = a.querySelector(".icon-container svg use");
      if (use && use.getAttribute("href") !== "#icon-" + name && document.getElementById("icon-" + name)) {
        use.setAttribute("href", "#icon-" + name);
        var svg = use.closest("svg");
        if (svg) {
          svg.classList.remove("desktop-alphabet");
          svg.setAttribute("fill", "none");
          svg.setAttribute("stroke", "currentColor");
          svg.setAttribute("stroke-width", "1.75");
          svg.setAttribute("stroke-linecap", "round");
          svg.setAttribute("stroke-linejoin", "round");
        }
      }
    }
    var box = a.querySelector(".icon-container");
    if (box) {
      var color = tileColor();
      if (box.style.backgroundColor !== color && !box.dataset.shrhColor) {
        box.style.backgroundColor = color;
        box.dataset.shrhColor = "1";
      }
      var glyph = box.querySelector("svg");
      if (glyph) glyph.style.color = "#ffffff";
    }
  }

  function scan() {
    var tiles = document.querySelectorAll("a.desktop-icon");
    for (var i = 0; i < tiles.length; i++) fixTile(tiles[i]);
  }

  /* شعار Frappe في أعلى يمين النافبار: في هذا البناء صورة ساكنة بدون أي
   * معالج ضغط، فبيدو إنه زرار ومش بيعمل حاجة. بنخليه يرجع للرئيسية. */
  function navbarLogo() {
    var box = document.querySelector(".navbar-home");
    if (!box || box.dataset.shrhBound) return;
    box.dataset.shrhBound = "1";
    box.setAttribute("role", "button");
    box.setAttribute("tabindex", "0");
    box.setAttribute("title", "\u0627\u0644\u0631\u0626\u064a\u0633\u064a\u0629");
    box.style.cursor = "pointer";
    var go = function () {
      if (window.frappe && frappe.set_route) frappe.set_route("");
      else window.location.href = "/desk";
    };
    box.addEventListener("click", go);
    box.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); }
    });
  }

  /* Frappe Charts بيسيب <div style="position:absolute;top:-9999px;left:-9999px">
     بعد قياس النص. في صفحة RTL العنصر ده بيمدّ عرض الصفحة لـ~11 ألف بكسل،
     فبيظهر سكرول بار أفقي تحت كل صفحة. بنشيله من مصدره. */
  function killMeasureDivs() {
    var kids = document.body ? document.body.children : [];
    for (var i = kids.length - 1; i >= 0; i--) {
      var el = kids[i];
      if (el.tagName !== "DIV" || el.id || (el.className || "").toString()) continue;
      var st = el.getAttribute("style") || "";
      if (st.indexOf("-9999px") === -1) continue;
      if (getComputedStyle(el).visibility !== "hidden") continue;
      el.parentNode.removeChild(el);
    }
  }

  /* شريط التحجيم القابل للسحب في حرف السايدبار: بيتشال من الصفحة نهائيًا. */
  function killResizeHandles() {
    var sel = ".sidebar-edge, .sidebar-resize-handle, .list-resize-handle";
    var els = document.querySelectorAll(sel);
    for (var i = 0; i < els.length; i++) {
      if (els[i].parentElement) els[i].parentElement.removeChild(els[i]);
    }
  }

  function boot() {
    killMeasureDivs();
    killResizeHandles();
    navbarLogo();
    mountToggle();
    wrapGroups();
    scan();
    new MutationObserver(function () {
      if (!document.querySelector("." + BTN)) mountToggle();
      killMeasureDivs();
      killResizeHandles();
      navbarLogo();
      wrapGroups();
      scan();
    }).observe(document.body, { childList: true, subtree: true });
    if (window.frappe && frappe.router && frappe.router.on) {
      frappe.router.on("change", function () { setTimeout(function () { killMeasureDivs(); killResizeHandles(); navbarLogo(); mountToggle(); scan(); var f = document.querySelector(".shrh-sidebar-foot"); if (f) paintFoot(f); }, 350); });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
