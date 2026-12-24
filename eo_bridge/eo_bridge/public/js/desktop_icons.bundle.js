/* SHRH: draw the real ERPNext icon on every curated desktop tile.
 *
 * Frappe v16's desktop_icon template only has two branches: icon.logo_url renders an
 * <img>, anything else renders the first letter of the label as <use href="#X">. Our
 * tiles are workspace links with icon="landmark" and no logo_url, so a clean install
 * shows grey letter boxes. The icon itself is already in the page sprite as
 * #icon-landmark, so the tile only needs its <use> pointed at it, drawn the way the
 * rest of the desk draws lucide icons (stroke, no fill).
 */
(function () {
  function fixTile(a) {
    var name = a.getAttribute("data-icon");
    if (!name) return;
    var use = a.querySelector(".icon-container svg use");
    if (!use) return;
    var href = "#icon-" + name;
    if (use.getAttribute("href") === href) return;
    if (!document.getElementById("icon-" + name)) return;
    use.setAttribute("href", href);
    var svg = use.closest("svg");
    if (!svg) return;
    svg.classList.remove("desktop-alphabet");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "1.5");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");
  }

  function scan() {
    var tiles = document.querySelectorAll("a.desktop-icon[data-icon]");
    for (var i = 0; i < tiles.length; i++) fixTile(tiles[i]);
  }

  function boot() {
    scan();
    new MutationObserver(scan).observe(document.body, { childList: true, subtree: true });
    if (window.frappe && frappe.router && frappe.router.on) {
      frappe.router.on("change", function () { setTimeout(scan, 350); });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
