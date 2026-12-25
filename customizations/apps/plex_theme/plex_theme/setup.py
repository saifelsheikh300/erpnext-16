import importlib.util, json, os
import frappe


FIELDS = [
    {"dt": "Item Group", "fieldname": "custom_item_group_code", "fieldtype": "Data", "label": "كود المجموعة", "insert_after": "item_group_name", "in_list_view": 1},
    {"dt": "Stock Settings", "fieldname": "custom_item_code_mode", "fieldtype": "Select", "label": "طريقة كود السلعة", "options": "Hierarchical\nPlain", "default": "Hierarchical", "insert_after": "item_naming_by"},
]

# مجموعات السلع الأساسية: (الاسم الإنجليزي اللي ERPNext بينشئه على أي تثبيت جديد,
# الاسم العربي اللي موجود على الموقع الشغال, الكود)
# كود الصنف = كود المجموعة الأم (2) + كود المجموعة (2) + مسلسل (4)
STANDARD_GROUPS = [
    ("Products", "المنتجات", "01"),
    ("Services", "الخدمات", "02"),
    ("Raw Material", "المواد الخام", "03"),
    ("Sub Assemblies", "المجمعات الفرعية", "04"),
    ("Consumables", "مستهلك", "05"),
]

ROOT_GROUP = "All Item Groups"

# أسماء عربية للـWorkspaces اللي بتيجي جاهزة من hrms.
# الـWorkspace الجاي من تطبيق تاني بيتكتب بالإنجليزي، وبيرجع إنجليزي مع كل migrate،
# فبنعيد تسميته هنا بعد كل تثبيت أو تحديث.
WORKSPACE_NAMES = {
    "Integrations": "التكاملات",
    "Shipping Custody": "الشحن والعهد",
    "HR": "الموارد البشرية",
    "Payroll": "الرواتب",
    "Leaves": "الإجازات",
    "Expense Claims": "مطالبات المصروفات",
    "Performance": "الأداء",
    "Recruitment": "التوظيف",
    "Shift & Attendance": "الورديات والحضور",
    "Employee Lifecycle": "دورة حياة الموظف",
    "Salary Payout": "صرف الرواتب",
    "Tax & Benefits": "الضرائب والمزايا",
    "CRM": "إدارة العملاء",
    "Invoicing": "الفوترة",
    "Payments": "المدفوعات",
    "Financial Reports": "التقارير المالية",
    "Expenses": "المصروفات",
    "Support": "الدعم",
    "Users": "المستخدمون",
    "Website": "الموقع الإلكتروني",
    "ERPNext Settings": "إعدادات النظام المتقدمة",
    "Flow": "التدفق",
    "Build": "البناء",
    "Tenure": "مدة الخدمة",
}

# بطاقات الشيكات وتوزيع الأرباح بتتحط جوه بند «المحاسبة» اللي موجود في ERPNext
# أصلًا، مش كـWorkspace مستقل، عشان القائمة الجانبية تفضل قصيرة ومنظمة.
ACCOUNTING_CARDS = [
    ("الشيكات", [
        ("إعدادات الحسابات الإضافية", "Accounting Extras Settings", "DocType", 0),
        ("الشيكات", "Cheque", "DocType", 0),
        ("سجل الشيكات", "Cheque Log", "DocType", 0),
        ("مراجع الشيكات", "Cheque Reference", "DocType", 0),
        ("أرصدة الشيكات", "Cheque Balances", "Report", 1),
        ("الشيكات المستحقة قريبًا", "Cheques Due Soon", "Report", 1),
    ]),
    ("توزيع الأرباح", [
        ("الشركاء", "Partner", "DocType", 0),
        ("توزيع الأرباح", "Profit Distribution", "DocType", 0),
        ("حصص الأرباح", "Profit Share", "DocType", 0),
        ("حصة الشريك", "Partner Equity", "Report", 1),
    ]),
]

# كروت التكاملات بتتحط جوه Workspace «Integrations» الأصلي بتاع ERPNext
# (النسخ الاحتياطي، جوجل، المصادقة، الويب هوك) — مش Workspace جديد بنفس الاسم.
INTEGRATION_CARDS = [
    ("إيزي أوردرز", [
        ("إعدادات إيزي أوردرز", "EO Bridge Settings", "DocType", 0),
        ("أوردرات إيزي أوردرز", "EO Order Link", "DocType", 0),
        ("ربط الأصناف", "EO Stock Sync Item", "DocType", 0),
        ("سجل المزامنة", "EO Stock Sync Log", "DocType", 0),
        ("دليل التكامل للمبرمج", "Integration Guide", "DocType", 0),
    ]),
    ("الفاتورة الإلكترونية", [
        ("إعدادات الفاتورة الإلكترونية", "ETA Settings", "DocType", 0),
        ("سجل الإرسال للمصلحة", "ETA Submission Log", "DocType", 0),
    ]),
    ("النسخ الاحتياطية", [
        ("تحميل نسخة احتياطية", "restore_backups", "Page", 0),
        ("رفع نسخة احتياطية", "Database Restore", "DocType", 0),
    ]),
    # التوثيق: دليل النسخ الاحتياطي والاسترجاع (مصدره docs/BACKUP-RESTORE.md)
    ("التوثيق", [
        ("النسخ الاحتياطي والاسترجاع", "Backup Guide", "DocType", 0),
    ]),
]

# الـWorkspaces القديمة اللي كانت لوحدها قبل ما ننقلهم جوه المحاسبة
OLD_EXTRA_WORKSPACES = ("Cheques", "Equity")


def fields():
    n = 0
    for f in FIELDS:
        if frappe.db.exists("Custom Field", f["dt"] + "-" + f["fieldname"]):
            continue
        d = frappe.new_doc("Custom Field"); d.update(f); d.insert(ignore_permissions=True); n += 1
    return n


def scripts(repo):
    def rd(p):
        with open(os.path.join(repo, "item-codes", p), encoding="utf-8") as h:
            return h.read()
    jobs = [("Item Code Auto Hierarchical", "Server Script", {"script_type": "DocType Event", "doctype_event": "Before Insert", "reference_doctype": "Item", "script": rd("server_script.py")}),
            ("Item Code Auto From Group", "Client Script", {"dt": "Item", "view": "Form", "script": rd("client_script.js")}),
            ("Item Group Code Hint", "Client Script", {"dt": "Item Group", "view": "Form", "script": rd("item_group_client.js")})]
    for name, dt, payload in jobs:
        if frappe.db.exists(dt, name):
            d = frappe.get_doc(dt, name); d.update(payload); d.flags.ignore_permissions = True; d.save()
        else:
            d = frappe.new_doc(dt); d.name = name; d.update(payload); d.insert(ignore_permissions=True)
    return len(jobs)


def groups():
    """تأكيد إن المجموعات الأساسية موجودة، وإن كل واحدة ليها كود.

    التثبيت الجديد بيعمل المجموعات بالأسماء الإنجليزية، والموقع الشغال بالأسماء
    العربية. فبندور على العربي الأول، وبعده الإنجليزي، ولو الاتنين مش موجودين
    بننشئ المجموعة بالإنجليزي. الكود بيتحط مرة واحدة بس ومش بيتمسح ولا بيتغيّر.
    """
    created, coded, untouched = [], [], []
    for en, ar, code in STANDARD_GROUPS:
        name = None
        for cand in (ar, en):
            if frappe.db.exists("Item Group", cand):
                name = cand
                break
        if not name:
            doc = frappe.new_doc("Item Group")
            doc.item_group_name = en
            if frappe.db.exists("Item Group", ROOT_GROUP):
                doc.parent_item_group = ROOT_GROUP
            doc.insert(ignore_permissions=True)
            name = doc.name
            created.append(name)
        if not frappe.db.get_value("Item Group", name, "custom_item_group_code"):
            frappe.db.set_value("Item Group", name, "custom_item_group_code", code)
            coded.append(name + " = " + code)
        other = en if name == ar else ar
        if other != name and frappe.db.exists("Item Group", other):
            untouched.append(other)
    return {"created": created, "coded": coded, "same_code_left_alone": untouched}


def _has_arabic(text):
    return any("\u0600" <= ch <= "\u06FF" for ch in (text or ""))


def workspaces():
    """الـtitle هو اللي بيعمل راوت القائمة الجانبية: href = /app/ + slug(title).

    فلازم title/label يبقوا زي الـname الإنجليزي بالظبط، والعربي ييجي من الترجمة
    (workspace_translations) اللي بتغيّر النص المعروض بس:
        <span class="sidebar-item-label">${__(item.title)}</span>
    وده نفس اللي ERPNext بيعمله مع «Accounting» → «المحاسبة» وراوت /app/accounting.

    وكمان بتنضّف أي title عربي قديم سيبه إصدار قبل كده، وتخفي workspace إيزي أوردرز
    القديم اللي بقى Integrations.
    """
    fixed = {}
    try:
        rows = frappe.get_all("Workspace", fields=["name", "title", "label", "public", "is_hidden"])
        for r in rows:
            want = {}
            if r.name in WORKSPACE_NAMES:
                if r.get("title") != r.name:
                    want["title"] = r.name
                if r.get("label") != r.name:
                    want["label"] = r.name
                if not r.get("public"):
                    want["public"] = 1
                if r.get("is_hidden"):
                    want["is_hidden"] = 0
            elif _has_arabic(r.get("title")):
                # عنوان عربي على workspace اسمه إنجليزي = راوت عربي وPage not found
                want["title"] = r.name
                if _has_arabic(r.get("label")):
                    want["label"] = r.name
            if want:
                frappe.db.set_value("Workspace", r.name, want, update_modified=False)
                fixed[r.name] = want
        if frappe.db.exists("Workspace", "EasyOrders"):
            frappe.db.set_value("Workspace", "EasyOrders", {"is_hidden": 1, "public": 0}, update_modified=False)
            fixed["EasyOrders"] = "hidden"
        frappe.clear_cache()
    except Exception as e:
        return {"fixed": fixed, "error": str(e)}
    return fixed


def workspace_translations():
    """ترجمة أسماء الـWorkspaces للعربي من غير ما نلمس الـtitle (اللي بيعمل الراوت)."""
    added = {}
    try:
        for name, ar in WORKSPACE_NAMES.items():
            nm = frappe.db.get_value("Translation", {"language": "ar", "source_text": name})
            if nm:
                if frappe.db.get_value("Translation", nm, "translated_text") != ar:
                    frappe.db.set_value("Translation", nm, "translated_text", ar, update_modified=False)
            else:
                frappe.get_doc({"doctype": "Translation", "language": "ar",
                                "source_text": name, "translated_text": ar}).insert(ignore_permissions=True)
            added[name] = ar
        frappe.clear_cache()
    except Exception as e:
        return {"translations": added, "error": str(e)}
    return added


def integrations_workspace():
    """كروت إيزي أوردرز والفاتورة الإلكترونية جوه Workspace «Integrations» الأصلي.

    «Integrations» موجود أصلًا في ERPNext (النسخ الاحتياطي، جوجل، المصادقة، الويب هوك)،
    وكان عندنا Workspace تاني بنفس الاسم فبيتعارض معاه و`/app/integrations` بيفتح
    واحد منهم بس. فبقينا نحط كروتنا جوه الأصلي، والـWorkspace القديم «EasyOrders»
    بيتخفي. البطاقات بتتضاف مرة واحدة بس (بنفحص الـCard Break بالاسم).
    """
    out = {}
    if frappe.db.exists("Workspace", "EasyOrders"):
        frappe.db.set_value("Workspace", "EasyOrders", {"is_hidden": 1, "public": 0}, update_modified=False)
        out["hidden"] = ["EasyOrders"]
    # الـWorkspace المستقل «النسخ الاحتياطية» بيتخفي: مكانه بقى جوه أدوات (Integrations).
    if frappe.db.exists("Workspace", "النسخ الاحتياطية"):
        frappe.db.set_value("Workspace", "النسخ الاحتياطية", {"is_hidden": 1, "public": 0}, update_modified=False)
        out.setdefault("hidden", []).append("النسخ الاحتياطية")
    if not frappe.db.exists("Workspace", "Integrations"):
        out["error"] = "مفيش Workspace اسمه Integrations"
        return out
    # لو نسخة قديمة من التطبيق كانت عملت Workspace بنفس الاسم وغيّرت محتواه،
    # نرجّع نسخة ERPNext الأصلية الأول (best-effort: لو المسار مش موجود بنكمّل عادي).
    for module in ("ERPNext", "Setup", "erpnext", "setup"):
        try:
            frappe.reload_doc(module, "workspace", "integrations", force=True)
            out["restored_from"] = module
            break
        except Exception:
            continue
    ws = frappe.get_doc("Workspace", "Integrations")
    have = {r.label for r in ws.links if r.type == "Card Break"}
    added = []
    for card, links in INTEGRATION_CARDS:
        if card in have:
            continue
        ws.append("links", {"type": "Card Break", "label": card, "link_count": len(links),
                            "hidden": 0, "onboard": 0, "is_query_report": 0})
        for label, to, link_type, is_report in links:
            ws.append("links", {"type": "Link", "label": label, "link_to": to, "link_type": link_type,
                                "is_query_report": is_report, "dependencies": "", "hidden": 0, "onboard": 0})
        added.append(card)
    if added:
        try:
            blocks = frappe.parse_json(ws.content) if ws.content else []
        except Exception:
            blocks = []
        if not isinstance(blocks, list):
            blocks = []
        cards_there = {b.get("data", {}).get("card_name") for b in blocks
                       if isinstance(b, dict) and b.get("type") == "card"}
        for card in added:
            if card in cards_there:
                continue
            blocks.append({"id": "igx-" + str(len(blocks)), "type": "card",
                           "data": {"card_name": card, "col": 6}})
        ws.content = frappe.as_json(blocks)
        ws.flags.ignore_permissions = True
        ws.save()
    out["added"] = added
    return out


TOOLS_LABEL = "Tools"
TOOLS_TITLE_AR = "\u0623\u062f\u0648\u0627\u062a"


def _link_exists(link_type, link_to):
    try:
        return bool(frappe.db.exists(link_type, link_to))
    except Exception:
        return False


def tools_workspace():
    """Our cards live in our own Workspace Tools; the Arabic label comes from a Translation row.

    Frappe v16 refuses direct content edits on standard workspaces (Integrations,
    Accounting) and throws. So we own a workspace instead; /app/tools keeps working
    because the title stays English while the sidebar label is translated.
    """
    out = {}
    try:
        nm = frappe.db.get_value("Translation", {"language": "ar", "source_text": TOOLS_LABEL})
        if nm:
            if frappe.db.get_value("Translation", nm, "translated_text") != TOOLS_TITLE_AR:
                frappe.db.set_value("Translation", nm, "translated_text", TOOLS_TITLE_AR, update_modified=False)
        else:
            frappe.get_doc({"doctype": "Translation", "language": "ar",
                            "source_text": TOOLS_LABEL, "translated_text": TOOLS_TITLE_AR}).insert(ignore_permissions=True)
        out["translation"] = TOOLS_TITLE_AR
    except Exception as e:
        out["translation_error"] = str(e)

    if frappe.db.exists("Workspace", TOOLS_LABEL):
        ws = frappe.get_doc("Workspace", TOOLS_LABEL)
    else:
        ws = frappe.new_doc("Workspace")
        ws.name = TOOLS_LABEL
        ws.label = TOOLS_LABEL
        ws.title = TOOLS_LABEL
        ws.module = "Plex Theme"
        ws.public = 1
        ws.is_hidden = 0
        ws.parent_page = None
        ws.sequence_id = 90.0
        ws.icon = "tool"
        ws.content = frappe.as_json([])
        out["created"] = TOOLS_LABEL

    have = {r.label for r in ws.links if r.type == "Card Break"}
    added = []
    skipped = []
    for card, links in INTEGRATION_CARDS:
        good = [l for l in links if _link_exists(l[2], l[1])]
        for l in links:
            if l not in good:
                skipped.append(card + " / " + l[0] + " -> " + l[1])
        if not good or card in have:
            continue
        ws.append("links", {"type": "Card Break", "label": card, "link_count": len(good),
                            "hidden": 0, "onboard": 0, "is_query_report": 0})
        for label, to, link_type, is_report in good:
            ws.append("links", {"type": "Link", "label": label, "link_to": to, "link_type": link_type,
                                "is_query_report": is_report, "dependencies": "", "hidden": 0, "onboard": 0})
        added.append(card)

    if added or ws.is_new():
        try:
            blocks = frappe.parse_json(ws.content) if ws.content else []
        except Exception:
            blocks = []
        if not isinstance(blocks, list):
            blocks = []
        cards_there = {b.get("data", {}).get("card_name") for b in blocks
                       if isinstance(b, dict) and b.get("type") == "card"}
        for card in added:
            if card in cards_there:
                continue
            blocks.append({"id": "tls-" + str(len(blocks)), "type": "card",
                           "data": {"card_name": card, "col": 6}})
        ws.content = frappe.as_json(blocks)
        ws.flags.ignore_permissions = True
        ws.save()

    for legacy in ("\u0627\u0644\u0646\u0633\u062e \u0627\u0644\u0627\u062d\u062a\u064a\u0627\u0637\u064a\u0629", "EasyOrders"):
        if frappe.db.exists("Workspace", legacy):
            frappe.db.set_value("Workspace", legacy, {"is_hidden": 1, "public": 0}, update_modified=False)
            out.setdefault("hidden", []).append(legacy)

    out["added"] = added
    out["skipped"] = skipped
    return out


def accounting_workspace():

    """تضيف بطاقات الشيكات وتوزيع الأرباح جوه بند «المحاسبة»، وتخفي الـWorkspaces القديمة.

    بتشتغل بس لو accounting_extras متثبت، وآمنة تتشغّل كل مرة.
    """
    out = {}
    if "accounting_extras" not in frappe.get_installed_apps():
        return {"skipped": "accounting_extras مش متثبت"}
    for name in OLD_EXTRA_WORKSPACES:
        if frappe.db.exists("Workspace", name):
            frappe.db.set_value("Workspace", name, {"is_hidden": 1, "public": 0}, update_modified=False)
            out.setdefault("hidden", []).append(name)
    if not frappe.db.exists("Workspace", "Accounting"):
        out["error"] = "مفيش Workspace اسمه Accounting"
        return out
    ws = frappe.get_doc("Workspace", "Accounting")
    have = {r.label for r in ws.links if r.type == "Card Break"}
    added = []
    for card, links in ACCOUNTING_CARDS:
        if card in have:
            continue
        ws.append("links", {"type": "Card Break", "label": card, "link_count": len(links),
                            "hidden": 0, "onboard": 0, "is_query_report": 0})
        for label, to, link_type, is_report in links:
            ws.append("links", {"type": "Link", "label": label, "link_to": to, "link_type": link_type,
                                "is_query_report": is_report, "dependencies": "", "hidden": 0, "onboard": 0})
        added.append(card)
    if added:
        try:
            blocks = frappe.parse_json(ws.content) if ws.content else []
        except Exception:
            blocks = []
        if not isinstance(blocks, list):
            blocks = []
        cards_there = {b.get("data", {}).get("card_name") for b in blocks
                       if isinstance(b, dict) and b.get("type") == "card"}
        for card in added:
            if card in cards_there:
                continue
            blocks.append({"id": "acx-" + str(len(blocks)), "type": "card",
                           "data": {"card_name": card, "col": 4}})
        ws.content = frappe.as_json(blocks)
        ws.flags.ignore_permissions = True
        ws.save()
    out["added"] = added
    return out


UOMS = [
    ("Nos", 1),
    ("Unit", 1),
    ("Kg", 0),
    ("Meter", 0),
    ("Box", 1),
    ("Pair", 1),
]


def uoms():
    """وحدات القياس الأساسية اللي erpnext بيفترض إنها موجودة.

    سايتات كتير بتطلع و`tabUOM` فاضية (الـfixtures مش اتحمّلت)، وأي صنف جديد
    بيفشل بـ «Could not find Default Unit of Measure: Nos». فبنعملها هنا.
    """
    created, existing = [], []
    try:
        for name, whole in UOMS:
            if frappe.db.exists("UOM", name):
                existing.append(name)
                continue
            frappe.get_doc({
                "doctype": "UOM",
                "uom_name": name,
                "enabled": 1,
                "must_be_whole_number": whole,
            }).insert(ignore_permissions=True)
            created.append(name)
        frappe.db.commit()
    except Exception as e:
        return {"created": created, "existing": existing, "error": str(e)}
    return {"created": created, "existing": existing}


# البيانات الأساسية اللي erpnext بيفترض إنها موجودة: (doctype, name, parent, is_group)
MASTERS = [
    ("Customer Group", "All Customer Groups", None, 1),
    ("Customer Group", "Individual", "All Customer Groups", 0),
    ("Customer Group", "Commercial", "All Customer Groups", 0),
    ("Territory", "All Territories", None, 1),
    ("Territory", "Egypt", "All Territories", 0),
]


def masters():
    """مجموعات العملاء والمناطق ووحدات القياس — الجذور الأول وبعدها الأبناء.

    على سايت جديد الـfixtures ساعات مش بتتحمّل، فـtabCustomer Group وtabTerritory
    بيطلعوا فاضيين تمامًا (ولا حتى الجذور)، وأول عميل بيفشل بـ
    «Could not find Customer Group: Individual» أو «Could not find Territory: Egypt».
    """
    created, existing, errors = [], [], []
    for doctype, name, parent, is_group in MASTERS:
        try:
            if frappe.db.exists(doctype, name):
                existing.append(name)
                continue
            doc = {"doctype": doctype, "is_group": is_group}
            if doctype == "Customer Group":
                doc["customer_group_name"] = name
                if parent:
                    doc["parent_customer_group"] = parent
            elif doctype == "Territory":
                doc["territory_name"] = name
                if parent:
                    doc["parent_territory"] = parent
            else:
                doc["name"] = name
                if parent:
                    doc[parent[0]] = parent[1]
            frappe.get_doc(doc).insert(ignore_permissions=True)
            created.append(name)
        except Exception as e:
            errors.append("%s/%s: %s" % (doctype, name, e))
    out = {"created": created, "existing": existing, "errors": errors}
    try:
        out["uoms"] = uoms()
    except Exception as e:
        out["uoms"] = "خطأ: " + str(e)
    try:
        frappe.db.commit()
    except Exception:
        pass
    return out


def languages():
    """الترجمة العربية مبتتطبقش غير لما لغة السايت ولغة المستخدم تبقى ar.

    فبنخليها ar من هنا عشان أي تثبيت جديد يطلع عربي من غير خطوة يدوية.
    ملاحظة: ده بيغيّر لغة العرض بس — أسماء الـworkspaces بتفضل إنجليزي في الداتابيز
    فالروابط تفضل /app/<english-name>.
    """
    out = {}
    try:
        frappe.db.set_single_value("System Settings", "language", "ar")
        out["system_settings"] = "ar"
    except Exception as e:
        out["system_settings"] = "خطأ: " + str(e)
    try:
        users = frappe.get_all("User", filters={"enabled": 1, "user_type": "System User"}, pluck="name")
        for u in users:
            frappe.db.set_value("User", u, "language", "ar", update_modified=False)
        out["users"] = {"count": len(users), "sample": users[:5]}
    except Exception as e:
        out["users"] = "خطأ: " + str(e)
    try:
        frappe.db.commit()
    except Exception:
        pass
    return out


def apply_workspaces():
    """بند واحد بيتنادى من after_migrate: أسماء الموارد البشرية + بطاقات المحاسبة."""
    out = {}
    for name, fn in (("masters", masters), ("names", workspaces), ("translations", workspace_translations), ("tools", tools_workspace), ("accounting", accounting_workspace)):
        try:
            out[name] = fn()
        except Exception as e:
            out[name] = "خطأ: " + str(e)
    try:
        frappe.clear_cache()
    except Exception:
        pass
    return out


def translations(repo):
    p = os.path.join(repo, "translations", "apply_translations.py")
    spec = importlib.util.spec_from_file_location("shrh_tr", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return {"rows": m.translations(), "labels": m.labels()}


def check():
    """فحص سريع بعد التثبيت: بيرجع True/False لكل حاجة المفروض تكون موجودة."""
    rows = frappe.get_all("Item Group", fields=["name", "custom_item_group_code"])
    coded = {r["name"]: r["custom_item_group_code"] for r in rows if r["custom_item_group_code"]}
    missing = sorted(r["name"] for r in rows if not r["custom_item_group_code"] and r["name"] != ROOT_GROUP)
    return {
        "server_script_enabled": int(bool(frappe.conf.get("server_script_enabled"))),
        "app_installed": "plex_theme" in frappe.get_installed_apps(),
        "field_item_group_code": bool(frappe.db.exists("Custom Field", "Item Group-custom_item_group_code")),
        "field_item_code_mode": bool(frappe.db.exists("Custom Field", "Stock Settings-custom_item_code_mode")),
        "server_script": bool(frappe.db.exists("Server Script", "Item Code Auto Hierarchical")),
        "client_script_item": bool(frappe.db.exists("Client Script", "Item Code Auto From Group")),
        "client_script_item_group": bool(frappe.db.exists("Client Script", "Item Group Code Hint")),
        "groups_with_code": coded,
        "groups_without_code": missing,
    }


# نصوص إنجليزي لسه بتظهر في واجهة v16 (مش موجودة في ar.po اللي جاي مع Frappe).
# بنحطها كـTranslation في الداتابيز، فبتتترجم على طول من غير build.
UI_STRINGS = {
    "Add attachment": "إرفاق ملف",
    "Additional Allowed MCP Roles": "أدوار MCP الإضافية المسموحة",
    "Agent Instructions": "تعليمات الوكيل",
    "All apps": "كل التطبيقات",
    "Allowed Doctypes for Guest Uploads": "أنواع المستندات المسموح للزائر برفعها",
    "A bill to a customer for what you sold.": "فاتورة للعميل عن اللي بعته.",
    "Background Task": "مهمة في الخلفية",
    "Background color": "لون الخلفية",
    "Backup Guide": "دليل النسخ الاحتياطي",
    "Breadcrumb": "مسار التنقل",
    "Classic": "كلاسيكي",
    "Clear Link": "مسح الربط",
    "Clear all filters": "مسح كل الفلاتر",
    "Clear the filters to see all records.": "امسح الفلاتر عشان تشوف كل السجلات.",
    "Collapse sidebar": "طي القائمة الجانبية",
    "Company Letterhead - Grey": "ترويسة الشركة - رمادي",
    "Connect MCP clients to": "وصّل عملاء MCP بـ",
    "Enable Combobox Fields (Beta)": "تفعيل حقول القوائم المنسدلة (تجريبي)",
    "Enable MCP": "تفعيل MCP",
    "Enable Snapshot Reports": "تفعيل تقارير اللقطات",
    "Flow": "التدفق",
    "Font size": "حجم الخط",
    "Geo": "الموقع الجغرافي",
    "Get Advances Received": "جلب الدفعات المقدمة المستلمة",
    "Integration Guide": "دليل التكامل",
    "Item": "صنف",
    "Last Edited By You": "آخر تعديل بواسطتك",
    "More Options": "خيارات أكثر",
    "No New Notifications": "مفيش إشعارات جديدة",
    "Not sent": "لم تُرسل",
    "Notification categories": "أنواع الإشعارات",
    "Quotation": "عرض سعر",
    "Search": "بحث",
    "Server Name": "اسم السيرفر",
    "Sidebar Menu": "قائمة الشريط الجانبي",
    "Snapshot Reports": "تقارير اللقطات",
    "Sort": "ترتيب",
    "Submission Queue Timeout": "مهلة طابور الإرسال",
    "Sync Timeout (Seconds)": "مهلة المزامنة (ثانية)",
    "Text color": "لون النص",
    "Text style": "نمط النص",
    "These roles can connect to MCP in addition to Desk User.": "الأدوار دي تقدر تتصل بـMCP بالإضافة لمستخدم سطح المكتب.",
    "Today": "النهاردة",
    "Update Auto Repeat Reference": "تحديث مرجع التكرار التلقائي",
    "Use Classic Charts": "استخدم الرسوم الكلاسيكية",
    "User": "مستخدم",
    "View Documentation": "عرض التوثيق",
    "You have no new notifications": "مفيش إشعارات جديدة عندك",
    "Company": "الشركة",
    "Access": "الوصول",
    "Rep Custody": "عهدة المندوب",
    "Shipping Company": "شركة الشحن",
    "Shipping Settings": "إعدادات الشحن",
    "Shipping Settlement": "تسوية الشحن",
    "Shipment Follow Up": "متابعة الشحنات",
    "Rep Custody On Hand": "عهدة المندوب المتاحة",
    "Shipping Settlement Summary": "ملخص تسويات الشحن",
    "Masters": "البيانات الأساسية",
    "Expense Claims (This Month)": "مطالبات المصروفات (هذا الشهر)",
    "Approved Claims (This Month)": "مطالبات معتمدة (هذا الشهر)",
    "Rejected Claims (This Month)": "مطالبات مرفوضة (هذا الشهر)",
    "Holiday List Assignment": "إسناد قائمة الأجازات",
    "Leave Setup": "إعداد الإجازات",
    "Employee CTC Break-up": "تفصيل إجمالي تكلفة الموظف",
    "Total Outgoing Salary(Last month)": "إجمالي الرواتب المصروفة (الشهر الماضي)",
    "Total Salary Structure": "إجمالي هياكل الرواتب",
    "Total Incentive Given(Last month)": "إجمالي الحوافز الممنوحة (الشهر الماضي)",
    "Hiring Pipeline": "مسار التوظيف",
    "Job Portal": "بوابة الوظائف",
    "Job Applicant Pipeline": "مسار المتقدمين",
    "Total Applicants (This month)": "إجمالي المتقدمين (هذا الشهر)",
    "Job Offers (This Month)": "عروض العمل (هذا الشهر)",
    "Employee Exits (This Year)": "خروج الموظفين (هذا العام)",
    "Promotions (This Month)": "الترقيات (هذا الشهر)",
    "Support issues opened each month.": "مشاكل الدعم المفتوحة كل شهر.",
    "Profiles": "الملفات الشخصية",
    "Your customers, ranked by what you deliver to them.": "عملاؤك مرتبين حسب اللي بتوصله لهم.",
    "Agents": "الوكلاء",
    "Flow Agent": "وكيل التدفق",
    "Flow Tool": "أداة التدفق",
    "Flow Trigger": "مشغّل التدفق",
    "Knowledge": "المعرفة",
    "Flow Knowledge Base": "قاعدة معرفة التدفق",
    "Flow Knowledge Source": "مصدر معرفة التدفق",
    "Conversations": "المحادثات",
    "Flow Session": "جلسة تدفق",
    "Flow Run": "تشغيل تدفق",
    "Flow Model": "نموذج تدفق",
    "Flow Provider": "مزوّد تدفق",
    "Flow Knowledge Settings": "إعدادات معرفة التدفق",
    "Flow Skill": "مهارة تدفق",
    "Today": "النهاردة",
    "Complete Work Order Based On": "أمر العمل مكتمل بناءً على",
    "No dashboard named Home": "مفيش لوحة تحكم اسمها الرئيسية",
    "Check the link, or open one from the dashboard list.": "اتأكد من اللينك، أو افتح لوحة من قائمة اللوحات.",
    "Dashboard List": "قائمة لوحات التحكم",
    "1 filter applied": "فلتر واحد مطبّق",
    "A company or person you buy goods or services from.": "شركة أو شخص بتشتري منه سلع أو خدمات.",
    "A company or person you sell goods or services to.": "شركة أو شخص بتبيع له سلع أو خدمات.",
    "A customer's confirmed order.": "أمر مؤكد من العميل.",
    "A direct entry in your books, for anything without its own form.": "قيد مباشر في دفاترك لأي حاجة ملهاش شاشة خاصة.",
    "A legal entity with its own books, like your business or a subsidiary.": "كيان قانوني له دفاتره، زي شركتك أو شركة تابعة.",
    "A product or service you buy, sell or keep in stock.": "منتج أو خدمة بتشتريها أو بتبيعها أو بتحتفظ بها في المخزون.",
    "Accounts and Transaction Details": "الحسابات وتفاصيل الحركات",
    "Africa/Cairo": "أفريقيا/القاهرة",
    "An order you place with a supplier.": "أمر بتعمله مع مورد.",
    "Appraisal Overview": "نظرة عامة على التقييم",
    "Appraisals (This Year)": "التقييمات (هذا العام)",
    "Asset": "أصل",
    "Attendance": "الحضور",
    "Background Job Activity": "نشاط المهام في الخلفية",
    "Benefit Claims": "مطالبات المزايا",
    "Benefit Claims (This Month)": "مطالبات المزايا (هذا الشهر)",
    "Claims by Type": "المطالبات حسب النوع",
    "Completed Projects": "مشاريع مكتملة",
    "Department Wise Employee Count": "عدد الموظفين حسب الإدارة",
    "Department wise Expense Claims": "مطالبات المصروفات حسب الإدارة",
    "Document Naming": "تسمية المستندات",
    "EasyOrders Product Taager Code": "كود التاجر للمنتج في إيزي أوردرز",
    "EasyOrders SKU": "كود SKU في إيزي أوردرز",
    "EasyOrders Status": "حالة إيزي أوردرز",
    "EasyOrders Variant Taager Code": "كود التاجر للمتغير في إيزي أوردرز",
    "Email Activity": "نشاط البريد",
    "Employees by Age": "الموظفون حسب السن",
    "Employment": "العمل والوظيفة",
    "Expense Claims": "مطالبات المصروفات",
    "Goals In Progress": "أهداف قيد التنفيذ",
    "Guest": "زائر",
    "Hiring vs Attrition Count": "التعيينات مقابل الاستقالات",
    "How far along your open projects are.": "مشاريعك المفتوحة وصلت لفين.",
    "How many inspections you run each month.": "كام فحص بتعمله كل شهر.",
    "Human Resource": "الموارد البشرية",
    "Issues Opened": "المشاكل المفتوحة",
    "Leave Applications by Type": "طلبات الإجازة حسب النوع",
    "Login": "تسجيل الدخول",
    "Login Activity": "نشاط الدخول",
    "Max Bulk Print Documents": "أقصى عدد مستندات للطباعة المجمّعة",
    "Max Concurrent Bulk Exports Per User": "أقصى عدد تصدير مجمّع متزامن للمستخدم",
    "Maximum number of documents that can be combined into a single bulk PDF export.": "أقصى عدد مستندات ممكن تتجمع في ملف PDF واحد.",
    "Money you received or paid, matched against invoices.": "فلوس استلمتها أو دفعتها ومربوطة بالفواتير.",
    "Moves, receives, issues or manufactures stock.": "حركة أو استلام أو صرف أو تصنيع للمخزون.",
    "New leads coming in each week.": "عملاء محتملون جدد كل أسبوع.",
    "No": "لا",
    "No data yet": "مفيش بيانات لسه",
    "Notifications By Type": "الإشعارات حسب النوع",
    "Ongoing Appraisal Cycles": "دورات تقييم جارية",
    "Open Non Conformances": "حالات عدم مطابقة مفتوحة",
    "Open Quality Actions": "إجراءات جودة مفتوحة",
    "Open Quality Reviews": "مراجعات جودة مفتوحة",
    "Print the PDF": "اطبع الـPDF",
    "Profit and Loss": "الأرباح والخسائر",
    "Project": "مشروع",
    "Quality Inspections": "فحوصات الجودة",
    "Resolved Issues": "مشاكل تم حلها",
    "Sales orders still waiting to be delivered or billed.": "أوامر بيع مستنية التسليم أو الفوترة.",
    "Shift and Attendance": "الورديات والحضور",
    "Show Organizational Chart to All Employees": "إظهار الهيكل التنظيمي لكل الموظفين",
    "Stock Value by Item Group": "قيمة المخزون حسب مجموعة الأصناف",
    "Subcontracting Order": "أمر تصنيع لدى الغير",
    "System User": "مستخدم نظام",
    "Tax Exemption Proofs (This Year)": "إثباتات الإعفاء الضريبي (هذا العام)",
    "Timesheet Activity Breakup": "تفصيل نشاط الجدول الزمني",
    "Total Employees": "إجمالي الموظفين",
    "Update Rate and Availability": "تحديث السعر والتوافر",
    "Webpage Views": "مشاهدات الصفحات",
    "Website User": "مستخدم موقع",
    "What your assets are worth, year by year.": "قيمة أصولك سنة بسنة.",
    "When unchecked, only users who can read all employees, such as HR, see the chart": "لو مش مفعّل، بس اللي يقدر يقرأ كل الموظفين (زي HR) بيشوف المخطط",
    "Where your purchase orders stand: to receive, to bill, or done.": "أوامر الشراء وصلت لفين: للاستلام، للفوترة، أو خلصت.",
    "Your work orders by status, from planned to completed.": "أوامر العمل حسب الحالة من التخطيط للإنهاء.",
    "and 1 more": "وواحد كمان",
    "wkhtmltopdf is deprecated and will be removed in version 17.": "wkhtmltopdf قديم وهيتشال في الإصدار 17.",
    "AI Agents": "وكلاء الذكاء الاصطناعي",
    "Payments": "المدفوعات",
    "Payroll": "الرواتب",
    "Recruitment": "التوظيف",
    "Selling": "المبيعات",
    "Stock": "المخزون",
    "Buying": "المشتريات",
    "Manufacturing": "التصنيع",
    "HR Setup": "الموارد البشرية",
    "Quality": "الجودة",
    "Projects": "المشاريع",
    "Assets": "الأصول",
    "Accounting": "المحاسبة",
    "Tools": "أدوات",
    "System": "إعدادات النظام",
    "Shift & Attendance": "الورديات والحضور",
    "Expenses": "المصروفات",
    "Leaves": "الإجازات",
    "Performance": "الأداء",
    "Tax & Benefits": "الضرائب والمزايا",
    "Support": "الدعم",
    "Users": "المستخدمون",
    "Website": "الموقع الإلكتروني",
    "Integrations": "التكاملات",
    "Financial Reports": "التقارير المالية",
    "Invoicing": "الفوترة",
    "CRM": "إدارة العملاء",
    "Sales Invoiced": "فواتير المبيعات",
    "Payments Received": "الدفعات المستلمة",
    "Purchases Billed": "المشتريات المفوترة",
    "Payments Made": "الدفعات المصروفة",
    "Orders to Deliver": "أوامر بانتظار التسليم",
    "Orders to Bill": "أوامر بانتظار الفوترة",
    "Purchases to Receive": "مشتريات بانتظار الاستلام",
    "Purchases to Bill": "مشتريات بانتظار الفوترة",
    "Overdue Sales Invoices": "فواتير مبيعات متأخرة",
    "Open ToDos": "مهام مفتوحة",
    "Failed Scheduled Jobs": "وظائف مجدولة فاشلة",
    "Total Outstanding Amount": "إجمالي المبلغ المستحق",
    "Total Stock Value": "إجمالي قيمة المخزون",
    "Customers": "العملاء",
    "Suppliers": "الموردون",
    "Active Customers": "عملاء نشطون",
    "Active Suppliers": "موردون نشطون",
    "Total Active Items": "إجمالي الأصناف النشطة",
    "Your income and expenses over the year, and what's left as profit.": "إيراداتك ومصروفاتك على مدار السنة، والمتبقي كربح.",
    "New Payment Entry": "قيد دفع جديد",
    "New Journal Entry": "قيد يومية جديد",
    "New Customer": "عميل جديد",
    "New Item": "صنف جديد",
    "View List": "عرض القائمة",
    "Load more": "المزيد",
    "Annual Sales": "المبيعات السنوية",
    "Annual Purchase": "المشتريات السنوية",
    "Total Sales Amount": "إجمالي المبيعات",
    "Total Purchase Amount": "إجمالي المشتريات",
    "Total Incoming Bills": "إجمالي فواتير الشراء",
    "Total Outgoing Bills": "إجمالي فواتير البيع",
    "Total Incoming Payment": "إجمالي الدفعات الواردة",
    "Total Outgoing Payment": "إجمالي الدفعات الصادرة",
    "Total Warehouses": "عدد المخازن",
    "Total Assets": "إجمالي الأصول",
    "Asset Value": "قيمة الأصول",
    "New Assets (This Year)": "أصول جديدة (هذا العام)",
    "Total System Users": "إجمالي مستخدمي النظام",
    "Total Website Users": "إجمالي مستخدمي الموقع",
    "Website Themes": "قوالب الموقع",
    "Published Web Pages": "صفحات منشورة",
    "Published Web Forms": "نماذج منشورة",
    "Error Logs": "سجلات الأخطاء",
    "Scheduled Jobs": "الوظائف المجدولة",
    "Active RQ Worker": "عامل RQ نشط",
    "Purchase Orders Count": "عدد أوامر الشراء",
    "Sales Orders Count": "عدد أوامر البيع",
    "Purchase Orders to Bill": "أوامر شراء بانتظار الفوترة",
    "Purchase Orders to Receive": "أوامر شراء بانتظار الاستلام",
    "Sales Orders to Bill": "أوامر بيع بانتظار الفوترة",
    "Sales Orders to Deliver": "أوامر بيع بانتظار التسليم",
    "Open Work Orders": "أوامر عمل مفتوحة",
    "Open Projects": "مشاريع مفتوحة",
    "Open Issues": "مشاكل مفتوحة",
    "Overdue Issues": "مشاكل متأخرة",
    "Non Completed Tasks": "مهام غير مكتملة",
    "Active Employees": "موظفون نشطون",
    "Employees Joining (This Quarter)": "موظفون يلتحقون (هذا الربع)",
    "Employees Relieving (This Quarter)": "موظفون يتركون العمل (هذا الربع)",
    "New Hires (This Year)": "تعيينات جديدة (هذا العام)",
    "Job Openings": "وظائف شاغرة",
    "Total Applicants (This Month)": "إجمالي المتقدمين (هذا الشهر)",
    "Timesheet Working Hours": "ساعات العمل المسجلة",
    "Holidays in this month": "أجازات هذا الشهر",
    "Number of Employees on Leave (Today)": "الموظفون في أجازة (النهاردة)",
    "Number of Employees on Leave (This Month)": "الموظفون في أجازة (هذا الشهر)",
    "Total Present (This Month)": "الحضور (هذا الشهر)",
    "Total Absent (This Month)": "الغياب (هذا الشهر)",
    "Monthly Completed Work Orders": "أوامر عمل مكتملة (شهريًا)",
    "Monthly Total Work Orders": "إجمالي أوامر العمل (شهريًا)",
    "Manufactured Items Value": "قيمة الأصناف المصنّعة",
}



def fix_dashboard_filters():
    """شارت «الرصيد المصرفي» فيه تعبير فلتر غلط على account بيرمي رسالة حمرا في
    الرئيسية: Invalid expression set in filter account. بنشيل أي تعبير فيه locals[
    لأنه بيتقيّم من غير مستند، وده مصدر الخطأ في ERPNext نفسه."""
    fixed = {}
    try:
        for name in frappe.get_all("Dashboard Chart", pluck="name"):
            doc = frappe.get_doc("Dashboard Chart", name)
            raw = doc.get("dynamic_filters_json") or ""
            if "locals[" not in raw:
                continue
            try:
                dyn = json.loads(raw)
            except Exception:
                continue
            keep = {k: v for k, v in dyn.items() if "locals[" not in str(v)}
            if keep != dyn:
                doc.dynamic_filters_json = json.dumps(keep)
                doc.save(ignore_permissions=True)
                fixed[name] = keep
        frappe.db.commit()
        frappe.clear_cache()
    except Exception as e:
        return {"fixed": fixed, "error": str(e)}
    return {"fixed": fixed}

def ui_translations():
    """ترجمة نصوص الواجهة اللي v16 سايبها إنجليزي."""
    added = {}
    try:
        for src, ar in UI_STRINGS.items():
            nm = frappe.db.get_value("Translation", {"language": "ar", "source_text": src})
            if nm:
                if frappe.db.get_value("Translation", nm, "translated_text") != ar:
                    frappe.db.set_value("Translation", nm, "translated_text", ar, update_modified=False)
            else:
                frappe.get_doc({"doctype": "Translation", "language": "ar",
                                "source_text": src, "translated_text": ar}).insert(ignore_permissions=True)
            added[src] = ar
        frappe.clear_cache()
    except Exception as e:
        return {"count": len(added), "error": str(e)}
    return {"count": len(added)}


def run(repo_dir=None):
    repo = repo_dir or os.environ.get("CUSTOMIZATIONS_DIR")
    if not repo or not os.path.isdir(repo):
        raise Exception('pass --kwargs {"repo_dir": "/path/to/repo/customizations"}')
    guide = None
    backup_guide = None
    try:
        from plex_theme import guide as guide_mod
        guide = guide_mod.refresh(repo)
        try:
            backup_guide = guide_mod.refresh_backup(repo)
        except Exception as e:
            backup_guide = {"ok": False, "error": str(e)}
    except Exception as e:
        guide = {"ok": False, "error": str(e)}
    out = {"fields": fields(), "scripts": scripts(repo), "groups": groups(), "workspaces": apply_workspaces(), "languages": languages(), "guide": guide, "backup_guide": backup_guide, "translations": translations(repo), "desktop": desktop(), "ui_translations": ui_translations(), "chart_filters": fix_dashboard_filters()}
    frappe.db.commit(); frappe.clear_cache(); print(out)
    return out


DESKTOP_TILES = [
    ("Accounting", "\u0627\u0644\u0645\u062d\u0627\u0633\u0628\u0629", 1),
    ("Buying", "\u0627\u0644\u0645\u0634\u062a\u0631\u064a\u0627\u062a", 2),
    ("Selling", "\u0627\u0644\u0645\u0628\u064a\u0639\u0627\u062a", 3),
    ("Stock", "\u0627\u0644\u0645\u062e\u0632\u0648\u0646", 4),
    ("Shipping Custody", "\u0627\u0644\u0634\u062d\u0646 \u0648\u0627\u0644\u0639\u0647\u062f", 5),
    ("HR Setup", "\u0627\u0644\u0645\u0648\u0627\u0631\u062f \u0627\u0644\u0628\u0634\u0631\u064a\u0629", 6),
    ("Manufacturing", "\u0627\u0644\u062a\u0635\u0646\u064a\u0639", 7),
    ("Projects", "\u0627\u0644\u0645\u0634\u0627\u0631\u064a\u0639", 8),
    ("Assets", "\u0627\u0644\u0623\u0635\u0648\u0644", 9),
    ("Quality", "\u0627\u0644\u062c\u0648\u062f\u0629", 10),
    ("Tools", "\u0623\u062f\u0648\u0627\u062a", 11),
    ("System", "\u0625\u0639\u062f\u0627\u062f\u0627\u062a \u0627\u0644\u0646\u0638\u0627\u0645", 12),
    # كل Workspace ظاهر في القائمة الجانبية لازم يبقى مربع على سطح المكتب
    # (قاعدة سيف) — بنكمل بعد الـ12 بتوعه بنفس الترتيب.
    ("CRM", "\u0625\u062f\u0627\u0631\u0629 \u0627\u0644\u0639\u0645\u0644\u0627\u0621", 13),
    ("Invoicing", "\u0627\u0644\u0641\u0648\u062a\u0631\u0629", 14),
    ("Payments", "\u0627\u0644\u0645\u062f\u0641\u0648\u0639\u0627\u062a", 15),
    ("Financial Reports", "\u0627\u0644\u062a\u0642\u0627\u0631\u064a\u0631 \u0627\u0644\u0645\u0627\u0644\u064a\u0629", 16),
    ("Expenses", "\u0627\u0644\u0645\u0635\u0631\u0648\u0641\u0627\u062a", 17),
    ("Leaves", "\u0627\u0644\u0625\u062c\u0627\u0632\u0627\u062a", 18),
    ("Payroll", "\u0627\u0644\u0631\u0648\u0627\u062a\u0628", 19),
    ("Recruitment", "\u0627\u0644\u062a\u0648\u0638\u064a\u0641", 20),
    ("Shift & Attendance", "\u0627\u0644\u0648\u0631\u062f\u064a\u0627\u062a \u0648\u0627\u0644\u062d\u0636\u0648\u0631", 21),
    ("Performance", "\u0627\u0644\u0623\u062f\u0627\u0621", 22),
    ("Tenure", "\u0645\u062f\u0629 \u0627\u0644\u062e\u062f\u0645\u0629", 23),
    ("Tax & Benefits", "\u0627\u0644\u0636\u0631\u0627\u0626\u0628 \u0648\u0627\u0644\u0645\u0632\u0627\u064a\u0627", 24),
    ("Support", "\u0627\u0644\u062f\u0639\u0645", 25),
    ("Users", "\u0627\u0644\u0645\u0633\u062a\u062e\u062f\u0645\u0648\u0646", 26),
    ("Website", "\u0627\u0644\u0645\u0648\u0642\u0639 \u0627\u0644\u0625\u0644\u0643\u062a\u0631\u0648\u0646\u064a", 27),
    ("Integrations", "\u0627\u0644\u062a\u0643\u0627\u0645\u0644\u0627\u062a", 28),
    ("ERPNext Settings", "\u0625\u0639\u062f\u0627\u062f\u0627\u062a \u0627\u0644\u0646\u0638\u0627\u0645 \u0627\u0644\u0645\u062a\u0642\u062f\u0645\u0629", 29),
    ("Flow", "\u0627\u0644\u062a\u062f\u0641\u0642", 30),
    ("Build", "\u0627\u0644\u0628\u0646\u0627\u0621", 31),
]



def desktop():
    """Curated Desktop Icons grid: our tiles, our order, Arabic labels.

    Frappe v16 ships two desktop modes (Desktop Settings.desktop_page):
    "Apps" (app switcher) and "Desktop Icons" (the workspace grid). Fresh sites
    default to Apps, which is why a clean install showed only three app tiles.
    We switch to the grid and curate it with frappe.db.set_value so no document
    validation runs on the way in.
    """
    out = {}
    try:
        if not frappe.db.exists("Desktop Settings", "Desktop Settings"):
            frappe.get_doc({"doctype": "Desktop Settings"}).insert(ignore_permissions=True)
        frappe.db.set_value("Desktop Settings", "Desktop Settings", "desktop_page",
                            "Desktop Icons", update_modified=False)
        out["page"] = "Desktop Icons"
    except Exception as e:
        out["page_error"] = str(e)[:200]
    try:
        from frappe.desk.doctype.desktop_icon.desktop_icon import (
            create_desktop_icons,
            import_desktop_icon_fixtures,
        )
        create_desktop_icons()
        import_desktop_icon_fixtures()
        out["seeded"] = True
    except Exception as e:
        out["seed_error"] = str(e)[:200]
    keep_names = [t[0] for t in DESKTOP_TILES]
    kept = []
    for name, label, idx in DESKTOP_TILES:
        try:
            if not frappe.db.exists("Desktop Icon", name):
                kept.append(name + ":missing")
                continue
            frappe.db.set_value("Desktop Icon", name,
                                {"label": label, "idx": idx, "hidden": 0},
                                update_modified=False)
            kept.append(name)
        except Exception as e:
            kept.append(name + ":err " + str(e)[:80])
    out["kept"] = kept
    # A tile is dropped from the boot payload when its parent_icon points at an icon
    # that no longer exists (get_desktop_icons keeps only children of permitted
    # parents), so a dangling parent silently removes the tile from the grid.
    try:
        fixed = []
        for name in keep_names:
            if not frappe.db.exists("Desktop Icon", name):
                continue
            parent = frappe.db.get_value("Desktop Icon", name, "parent_icon")
            if parent and not frappe.db.exists("Desktop Icon", parent):
                frappe.db.set_value("Desktop Icon", name, "parent_icon", None,
                                    update_modified=False)
                fixed.append(name)
        out["parent_fixed"] = fixed
    except Exception as e:
        out["parent_error"] = str(e)[:200]
    try:
        others = [n for n in frappe.get_all("Desktop Icon", pluck="name") if n not in keep_names]
        for n in others:
            frappe.db.set_value("Desktop Icon", n, "hidden", 1, update_modified=False)
        out["hidden"] = len(others)
    except Exception as e:
        out["hide_error"] = str(e)[:200]
    try:
        frappe.db.commit()
        frappe.clear_cache()
        frappe.cache.delete_key("desktop_icons")
    except Exception:
        pass
    return out
