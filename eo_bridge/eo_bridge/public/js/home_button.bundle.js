/* زرار الرئيسية: لوجو ERPNext اللي فوق بيرجّع لسطح المكتب (/desk/desktop). */
(function () {
  var TARGET = "/desk/desktop";
  var SEL = ".navbar-home, #brand-logo, .dock-logo, .sidebar-header .header-logo, .navbar .app-logo, .navbar-brand";

  function wire() {
    var nodes = document.querySelectorAll(SEL);
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (!el || el.getAttribute("data-plex-home") === "1") continue;
      el.setAttribute("data-plex-home", "1");
      el.style.cursor = "pointer";
      el.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        window.location.href = TARGET;
      }, true);
    }
  }

  function boot() {
    wire();
    try {
      new MutationObserver(wire).observe(document.body, { childList: true, subtree: true });
    } catch (e) {}
    if (window.frappe && frappe.router && frappe.router.on) {
      frappe.router.on("change", function () { setTimeout(wire, 300); });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
