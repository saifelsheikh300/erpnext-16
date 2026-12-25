"""دخول تلقائي لموقع عرض مؤقت (throwaway demo) — مش بيشتغل على أي موقع تاني.

بيتفعّل بس لو site_config فيه demo_auto_login = 1 (بنسيبه على سايت العرض المؤقت
بس). أي زائر من غير جلسة بيدخل كـdemo@example.com، وأي محاولة تعديل/حفظ/حذف
من المستخدم ده بترجع PermissionError.
"""
import frappe

DEMO_USER = "demo@example.com"


def _enabled():
    try:
        return bool(frappe.conf.get("demo_auto_login"))
    except Exception:
        return False


def auto_login():
    """يدخل الزائر كـdemo على صفحات الديسك بدل صفحة الدخول."""
    try:
        if not _enabled():
            return
        if frappe.session.user != "Guest":
            return
        req = getattr(frappe.local, "request", None)
        if req is None or getattr(req, "method", "GET") not in ("GET", "HEAD"):
            return
        path = getattr(req, "path", "/") or "/"
        if not (path == "/" or path.startswith("/desk") or path.startswith("/app")):
            return
        if not frappe.db.exists("User", DEMO_USER):
            return
        frappe.local.login_manager.login_as(DEMO_USER)
    except Exception:
        # أي مشكلة هنا متكسرش الموقع — الزائر يشوف صفحة الدخول العادية
        pass


def block_demo_writes(doc=None, method=None):
    """أي حفظ/ترحيل/إلغاء/حذف من مستخدم العرض مرفوض."""
    if not _enabled():
        return
    if frappe.session.user == DEMO_USER:
        frappe.throw(
            "ده موقع عرض تجريبي — التعديل مقفول. للنسخة الكاملة كلّم صاحب النظام.",
            frappe.PermissionError,
        )
