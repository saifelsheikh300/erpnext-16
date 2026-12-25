"""شكل القائمة v15/v16 — لكل مستخدم، والافتراضي من إعدادات الموقع."""
import frappe

FIELD = "plex_nav_style"
DEFAULT = "v16"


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
