"""Site bootstrap: everything a brand-new site needs so the first Sales Invoice or
Purchase Order saves with no manual setup. Idempotent: safe to run on every install."""
import frappe
from frappe.utils import nowdate, getdate

LEAVES = [
    # doctype, name field, parent field, root, leaf
    ("Customer Group", "customer_group_name", "parent_customer_group", "All Customer Groups", "Individual"),
    ("Supplier Group", "supplier_group_name", "parent_supplier_group", "All Supplier Groups", "Local"),
    ("Territory", "territory_name", "parent_territory", "All Territories", "Egypt"),
    ("Item Group", "item_group_name", "parent_item_group", "All Item Groups", "Products"),
]


def _root_leaf(doctype, name_field, parent_field, root, leaf, out):
    try:
        if not frappe.db.exists(doctype, root):
            frappe.get_doc({"doctype": doctype, name_field: root, "is_group": 1}).insert(ignore_permissions=True)
        if not frappe.db.exists(doctype, leaf):
            frappe.get_doc({"doctype": doctype, name_field: leaf, parent_field: root,
                            "is_group": 0}).insert(ignore_permissions=True)
        out.setdefault("groups", []).append("%s/%s" % (doctype, leaf))
    except Exception as e:
        out.setdefault("group_errors", []).append("%s: %s" % (doctype, str(e)[:160]))


def run(pw=None):
    out = {}
    if not frappe.db.exists("Warehouse Type", "Transit"):
        try:
            frappe.get_doc({"doctype": "Warehouse Type", "name": "Transit"}).insert(ignore_permissions=True)
        except Exception as e:
            out["warehouse_type_error"] = str(e)[:160]

    for row in LEAVES:
        _root_leaf(*row, out)

    # a fresh site has no Stock Entry Type rows at all (the setup wizard makes them),
    # so "Material Issue" and friends are unavailable until they exist.
    for stt in ["Material Issue", "Material Receipt", "Material Transfer",
                "Material Transfer for Manufacture", "Manufacture", "Repack",
                "Send to Subcontractor", "Disassemble"]:
        if not frappe.db.exists("Stock Entry Type", stt):
            try:
                d = frappe.new_doc("Stock Entry Type")
                d.purpose = stt
                d.is_standard = 1
                d.insert(ignore_permissions=True, set_name=stt)
                out.setdefault("stock_entry_types", []).append(stt)
            except Exception as e:
                out.setdefault("stock_entry_type_errors", []).append("%s: %s" % (stt, str(e)[:120]))

    if not frappe.db.exists("UOM", "Nos"):
        try:
            frappe.get_doc({"doctype": "UOM", "uom_name": "Nos", "enabled": 1}).insert(ignore_permissions=True)
        except Exception as e:
            out["uom_error"] = str(e)[:160]

    # company + fiscal year (a fresh site has neither, so nothing can be invoiced)
    company = None
    try:
        rows = frappe.get_all("Company", pluck="name", limit=1)
        if not rows:
            d = frappe.get_doc({"doctype": "Company", "company_name": "شركة سيف للتجارة",
                                "abbr": "SAIF", "country": "Egypt",
                                "default_currency": "EGP", "chart_of_accounts": "Standard"})
            d.insert(ignore_permissions=True)
            company = d.name
        else:
            company = rows[0]
        out["company"] = company
    except Exception as e:
        out["company_error"] = str(e)[:300]
    frappe.db.commit()

    # the setup wizard seeds Party Types, Stock Entry Types, UOMs, groups, price lists
    # and modes of payment; without that call a headless site cannot post a GL entry.
    try:
        from erpnext.setup.setup_wizard.operations.install_fixtures import install as _install_fixtures
        _install_fixtures(country="Egypt")
        frappe.db.commit()
        out["fixtures"] = "ok"
    except Exception as e:
        out["fixtures_error"] = str(e)[:300]

    try:
        if not frappe.get_all("Fiscal Year", limit=1):
            y = getdate(nowdate()).year
            frappe.get_doc({"doctype": "Fiscal Year", "year": "FY %s" % y,
                            "year_start_date": "%s-01-01" % y,
                            "year_end_date": "%s-12-31" % y}).insert(ignore_permissions=True)
            out["fiscal_year"] = "FY %s" % y
    except Exception as e:
        out["fy_error"] = str(e)[:200]

    # currency / time zone: a fresh site keeps Frappe's INR default and an empty time zone
    try:
        cur = "EGP"
        if company:
            cur = frappe.db.get_value("Company", company, "default_currency") or "EGP"
        frappe.db.set_single_value("System Settings", "currency", cur)
        frappe.db.set_single_value("System Settings", "country", "Egypt")
        frappe.db.set_single_value("System Settings", "time_zone", "Africa/Cairo")
        frappe.db.set_single_value("Global Defaults", "default_currency", cur)
        try:
            frappe.db.set_default("currency", cur)
            frappe.defaults.set_user_default("currency", cur)
            frappe.defaults.set_user_default("company", company) if company else None
        except Exception as e:
            out["user_default_error"] = str(e)[:160]
        if company:
            frappe.db.set_single_value("Global Defaults", "default_company", company)
        frappe.db.commit()
        out["currency"] = cur
        out["time_zone"] = "Africa/Cairo"
    except Exception as e:
        out["currency_error"] = str(e)[:200]

    # price lists + the settings that point at them
    try:
        cur = out.get("currency") or "EGP"
        made = []
        for name, selling, buying in [("Standard Selling", 1, 0), ("Standard Buying", 0, 1), ("Standard", 1, 1)]:
            if not frappe.db.exists("Price List", name):
                frappe.get_doc({"doctype": "Price List", "price_list_name": name, "currency": cur,
                                "selling": selling, "buying": buying}).insert(ignore_permissions=True)
                made.append(name)
        frappe.db.set_single_value("Selling Settings", "selling_price_list", "Standard Selling")
        frappe.db.set_single_value("Buying Settings", "buying_price_list", "Standard Buying")
        frappe.db.commit()
        out["price_lists"] = made
    except Exception as e:
        out["price_list_error"] = str(e)[:200]

    try:
        frappe.db.set_single_value("System Settings", "setup_complete", 1)
        frappe.db.set_single_value("System Settings", "language", "ar")
        frappe.db.set_default("desktop:home_page", "workspace")
        for a in frappe.get_all("Installed Application", pluck="name"):
            frappe.db.set_value("Installed Application", a, "is_setup_complete", 1, update_modified=False)
        for u in frappe.get_all("User", filters={"enabled": 1}, pluck="name"):
            frappe.db.set_value("User", u, "language", "ar", update_modified=False)
        frappe.db.commit()
        out["setup"] = "ok"
    except Exception as e:
        out["setup_error"] = str(e)[:200]

    if pw:
        try:
            from frappe.utils.password import update_password
            update_password("Administrator", pw)
            frappe.db.commit()
            out["pw"] = pw
        except Exception as e:
            out["pw_error"] = str(e)[:200]

    try:
        out["setup_complete"] = frappe.db.get_single_value("System Settings", "setup_complete")
        out["currency_now"] = frappe.db.get_single_value("System Settings", "currency")
        out["time_zone_now"] = frappe.db.get_single_value("System Settings", "time_zone")
        out["price_lists_now"] = frappe.get_all("Price List", pluck="name", limit=5)
        out["warehouses"] = frappe.get_all("Warehouse", filters={"is_group": 0}, pluck="name", limit=6)
    except Exception as e:
        out["report_error"] = str(e)[:200]
    frappe.clear_cache()
    print(out)
    return out
