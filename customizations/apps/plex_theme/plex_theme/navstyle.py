"""شكل القائمة v15/v16 — لكل مستخدم، والافتراضي من إعدادات الموقع."""
import frappe

FIELD = "plex_nav_style"
DEFAULT = "v15"


def site_default():
    try:
        return (frappe.conf.get(FIELD) or DEFAULT)
    except Exception:
        return DEFAULT


def for_user(user=None):
    user = user or frappe.session.user
    try:
        val = frappe.db.get_value("User", user, FIELD)
    except Exception:
        val = None
    return val or site_default()


def boot_session(bootinfo):
    """بيوصل للواجهة مع أول تحميل، فمفيش فلاش بين الشكلين."""
    try:
        bootinfo.plex_nav_style = for_user()
        bootinfo.plex_nav_default = site_default()
    except Exception:
        pass


@frappe.whitelist()
def set_style(style=None):
    """أي مستخدم مسجّل يقدر يغيّر شكله هو — مفيش صلاحيات مطلوبة غير إنه داخل."""
    style = (style or "").strip()
    if style not in ("v15", "v16", ""):
        frappe.throw("قيمة غير معروفة")
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("لازم تسجل دخول الأول")
    frappe.db.set_value("User", user, FIELD, style or None, update_modified=False)
    frappe.db.commit()
    # الـ bootinfo متخزن في الكاش لكل مستخدم، فلازم يتمسح عشان الشكل الجديد يبان فورًا
    try:
        frappe.cache.hdel("bootinfo", user)
    except Exception:
        pass
    return {"style": style or site_default()}
