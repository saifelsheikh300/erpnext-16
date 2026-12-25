/* شكل القائمة v15/v16 — لكل مستخدم. v15 = قائمة واحدة فيها كل الموديولات،
   من غير شريط رأسي ومن غير صفحة أيقونات. v16 = الوضع الحالي. */
(function () {
  function style() {
    try {
      return (window.frappe && frappe.boot && frappe.boot.plex_nav_style) || "v16";
    } catch (e) { return "v16"; }
  }

  function workspaceLinks() {
    var out = [], seen = {};
    try {
      var pages = (frappe.boot.workspaces && frappe.boot.workspaces.pages) || [];
      pages.forEach(function (p) {
        if (!p || !p.public || p.is_hidden) return;
        var name = p.name;
        if (!name || seen[name]) return;
        seen[name] = 1;
        out.push({ name: name, label: p.label || p.title || name });
      });
    } catch (e) {}
    return out;
  }

  function moduleList() {
    var box = document.getElementById("plex-v15-modules");
    if (box) return box;
    box = document.createElement("div");
    box.id = "plex-v15-modules";
    box.className = "plex-v15-modules";
    var head = document.createElement("div");
    head.className = "plex-v15-head";
    head.textContent = "كل الموديولات";
    box.appendChild(head);
    workspaceLinks().forEach(function (w) {
      var a = document.createElement("a");
      a.className = "plex-v15-item";
      a.href = "/desk/" + w.name.toLowerCase().replace(/\s+/g, "-");
      a.textContent = w.label;
      box.appendChild(a);
    });
    return box;
  }

  function mount() {
    if (style() !== "v15") { document.body.classList.remove("plex-v15"); return; }
    document.body.classList.add("plex-v15");
    var path = location.pathname;
    if (path === "/desk" || path === "/desk/" || path === "/desk/desktop") {
      location.replace("/desk/home");
      return;
    }
    var host = document.querySelector(".body-sidebar-top") || document.querySelector(".body-sidebar");
    if (host && !document.getElementById("plex-v15-modules")) {
      host.insertBefore(moduleList(), host.firstChild);
    }
  }

  function boot() {
    mount();
    try { new MutationObserver(function () { if (style() === "v15") mount(); })
      .observe(document.body, { childList: true, subtree: true }); } catch (e) {}
    if (window.frappe && frappe.router && frappe.router.on) {
      frappe.router.on("change", function () { setTimeout(mount, 300); });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
