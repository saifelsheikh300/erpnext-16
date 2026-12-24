/* SHRH: sidebar collapse toggle + soft submenu motion + coloured desktop tiles (v16 desk)
 *
 * 1. The toggle lives at the bottom of the sidebar, on its inner (left in RTL) edge,
 *    drawn with the desk's own .icon-btn language and the sprite's menu icon.
 * 2. Submenu groups open and close by animating grid-template-rows 0fr -> 1fr, which
 *    the compositor interpolates; nothing measures scrollHeight and nothing animates
 *    max-height, so the motion never snaps to a pixel value mid-flight.
 * 3. Frappe's desktop tile template only knows logo_url (an <img>) or a grey box with
 *    the label's first letter. Our tiles are workspace links with icon="landmark", so
 *    the tile is pointed at the sprite icon and given the colour treatment here.
 */
(function () {
  var KEY = "shrh_sidebar_collapsed";
  var BTN = "shrh-sidebar-toggle";

  /* ERPNext's own tile palette, in Saif's tile order. */
  var TILE_COLORS = [
    "#318AD8", "#2BB673", "#0EA5A4", "#FFA00A", "#7048E8", "#E64980",
    "#1F6FB2", "#2F9E44", "#F59F00", "#0B7285", "#7C7C7C", "#C2255C"
  ];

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

  function mountToggle() {
    var sb = sidebar();
    if (!sb) return;
    var btn = document.querySelector("." + BTN);
    if (!btn) {
      btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-reset " + BTN;
      btn.innerHTML = '<svg class="icon icon-sm" aria-hidden="true"><use href="#icon-menu"></use></svg>';
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        var c = container();
        if (!c) return;
        setCollapsed(!c.classList.contains("shrh-collapsed"), true);
      });
    }
    if (btn.parentElement !== sb) sb.appendChild(btn);
    var saved = "0";
    try { saved = localStorage.getItem(KEY) || "0"; } catch (e) {}
    setCollapsed(saved === "1", false);
  }

  /* One child wrapper per group so grid-template-rows has a single row to animate. */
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

  /* Tiles: real sprite icon + ERPNext palette colour. */
  function fixTile(a, index) {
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
      var color = TILE_COLORS[index % TILE_COLORS.length];
      if (box.style.backgroundColor !== color && !box.dataset.shrhColor) {
        box.style.backgroundColor = color;
        box.dataset.shrhColor = "1";
      }
    }
  }

  function scan() {
    var tiles = document.querySelectorAll("a.desktop-icon");
    for (var i = 0; i < tiles.length; i++) fixTile(tiles[i], i);
  }

  function boot() {
    mountToggle();
    wrapGroups();
    scan();
    new MutationObserver(function () {
      if (!document.querySelector("." + BTN)) mountToggle();
      wrapGroups();
      scan();
    }).observe(document.body, { childList: true, subtree: true });
    if (window.frappe && frappe.router && frappe.router.on) {
      frappe.router.on("change", function () { setTimeout(function () { mountToggle(); scan(); }, 350); });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
