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

/* مفتاح الشكل لكل مستخدم: زرار صغير + نافذة فيها v16 / v15 */
(function () {
  if (window.__plexNavSwitch) return;
  window.__plexNavSwitch = 1;
  function current() {
    try { return (frappe.boot && frappe.boot.plex_nav_style) || "v16"; } catch (e) { return "v16"; }
  }
  function apply(style) {
    fetch("/api/method/plex_theme.navstyle.set_style", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ style: style }).toString()
    }).then(function () { location.reload(); }).catch(function () { location.reload(); });
  }
  function dialog() {
    var old = document.getElementById("plex-nav-switch");
    if (old) old.remove();
    var box = document.createElement("div");
    box.id = "plex-nav-switch";
    box.className = "plex-nav-switch";
    box.innerHTML = '<div class="plex-nav-switch-box">' +
      '<div class="plex-nav-switch-title">شكل القائمة</div>' +
      '<button class="btn btn-default plex-nav-opt" data-style="v16">v16 — سطح المكتب والشريط الجانبي</button>' +
      '<button class="btn btn-default plex-nav-opt" data-style="v15">v15 — قائمة واحدة بكل الموديولات</button>' +
      '<button class="btn btn-link plex-nav-close">إلغاء</button></div>';
    document.body.appendChild(box);
    box.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("button") : null;
      if (!b) { if (e.target === box) box.remove(); return; }
      if (b.classList.contains("plex-nav-close")) { box.remove(); return; }
      var st = b.getAttribute("data-style");
      if (st) apply(st);
    });
  }
  function mountButton() {
    if (document.getElementById("plex-nav-btn")) return;
    var b = document.createElement("button");
    b.id = "plex-nav-btn";
    b.className = "plex-nav-btn";
    b.title = "شكل القائمة";
    b.setAttribute("aria-label", "شكل القائمة");
    b.textContent = current() === "v15" ? "v15" : "v16";
    b.addEventListener("click", dialog);
    document.body.appendChild(b);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mountButton);
  else mountButton();
})();
