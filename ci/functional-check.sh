#!/usr/bin/env bash
# CI: clean install (the real installer), then functional checks on the fresh site.
# Every area prints exactly one line: "AREA <name>: PASS|FAIL <reason>".
set -x
cd "$GITHUB_WORKSPACE" || exit 1
INSTALL_HR="${INSTALL_HR:-1}" bash install-bench-ubuntu.sh 2>&1 | tail -40
B="$HOME/frappe/frappe-bench"
SITE=site1.local
cd "$B" || exit 1
. "$HOME/erpnext-passwords.txt" 2>/dev/null || true

# bench execute imports <app>.<module>; a file on PYTHONPATH is not enough in v16.
FC_FILE="apps/frappe/frappe/_fc.py"
cat > "$FC_FILE" <<'PY'
import frappe, traceback

def area(name, fn):
    try:
        msg = fn()
        print("AREA %s: PASS %s" % (name, msg or ""))
    except Exception as e:
        print("AREA %s: FAIL %s" % (name, str(e)[:400]))
        traceback.print_exc()

state = {}

def _ensure(name, doctype):
    if frappe.db.exists(doctype, name):
        return name
    frappe.get_doc({"doctype": doctype, "name": name}).insert(ignore_permissions=True)
    frappe.db.commit()
    return name


def _ensure_leaf(doctype, label):
    """Create a real (non-group) node under the doctype's root group."""
    if frappe.db.exists(doctype, label):
        return label
    fields = {
        "Customer Group": ("customer_group_name", "parent_customer_group", "All Customer Groups"),
        "Supplier Group": ("supplier_group_name", "parent_supplier_group", "All Supplier Groups"),
        "Territory": ("territory_name", "parent_territory", "All Territories"),
        "Item Group": ("item_group_name", "parent_item_group", "All Item Groups"),
    }[doctype]
    doc = {"doctype": doctype, fields[0]: label, "is_group": 0}
    if frappe.db.exists(doctype, fields[2]):
        doc[fields[1]] = fields[2]
    frappe.get_doc(doc).insert(ignore_permissions=True)
    frappe.db.commit()
    return label


def _leaf(doctype):
    rows = frappe.get_all(doctype, filters={"is_group": 0}, pluck="name", limit=1)
    return rows[0] if rows else None


def setup():
    # a clean v16 site has no Warehouse Type rows until a company is created through
    # the wizard; creating the company headlessly needs "Transit" to exist first.
    _ensure("Transit", "Warehouse Type")
    if not frappe.get_all("Fiscal Year", limit=1):
        from frappe.utils import nowdate, getdate
        y = getdate(nowdate()).year
        frappe.get_doc({"doctype": "Fiscal Year", "year": "FY %s" % y,
                        "year_start_date": "%s-01-01" % y,
                        "year_end_date": "%s-12-31" % y}).insert(ignore_permissions=True)
        frappe.db.commit()
    comp = frappe.get_all("Company", pluck="name", limit=1)
    if not comp:
        d = frappe.get_doc({"doctype": "Company", "company_name": "CI Test Co",
                            "abbr": "CITC", "country": "Egypt", "default_currency": "EGP",
                            "chart_of_accounts": "Standard"})
        d.insert(ignore_permissions=True)
        frappe.db.commit()
        comp = [d.name]
    c = comp[0]
    state["company"] = c
    frappe.defaults.set_global_default("company", c)
    frappe.db.commit()
    wh = frappe.get_all("Warehouse", filters={"company": c, "is_group": 0}, pluck="name", limit=1)
    if not wh:
        raise Exception("no warehouse for company %s" % c)
    state["warehouse"] = wh[0]
    cg = _leaf("Customer Group") or _ensure_leaf("Customer Group", "CI Individual")
    sg = _leaf("Supplier Group") or _ensure_leaf("Supplier Group", "CI Local")
    ig = _leaf("Item Group") or _ensure_leaf("Item Group", "CI Products")
    tg = _leaf("Territory") or _ensure_leaf("Territory", "CI Egypt")
    state["territory"] = tg
    state["item_group"] = ig
    state["customer_group"] = cg
    state["supplier_group"] = sg
    if not frappe.db.exists("Item", "CI-ITEM-1"):
        frappe.get_doc({"doctype": "Item", "item_code": "CI-ITEM-1", "item_name": "CI Item",
                        "item_group": ig, "stock_uom": "Nos",
                        "is_stock_item": 1, "custom_eo_sku": "CI-SKU-1"}).insert(ignore_permissions=True)
    frappe.db.commit()
    state["item"] = "CI-ITEM-1"
    # seed stock so the sales invoice (update_stock=1) has something to move
    have = frappe.db.sql("select coalesce(sum(actual_qty),0) from `tabBin` where item_code=%s and warehouse=%s",
                         ("CI-ITEM-1", wh[0]))[0][0] or 0
    if have < 5:
        se = frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Receipt",
                             "company": c,
                             "items": [{"item_code": "CI-ITEM-1", "qty": 10, "basic_rate": 80,
                                        "t_warehouse": wh[0]}]})
        se.insert(ignore_permissions=True)
        se.submit()
        frappe.db.commit()
        state["seed_stock"] = se.name
    return "company=%s warehouse=%s customer_group=%s supplier_group=%s item_group=%s territory=%s" % (c, wh[0], cg, sg, ig, tg)


def sale():
    if not frappe.db.exists("Customer", "CI Customer"):
        frappe.get_doc({"doctype": "Customer", "customer_name": "CI Customer",
                        "customer_type": "Individual", "customer_group": state["customer_group"],
                        "territory": state["territory"]}).insert(ignore_permissions=True)
    si = frappe.get_doc({"doctype": "Sales Invoice", "customer": "CI Customer",
                         "company": state["company"], "currency": frappe.db.get_value("Company", state["company"], "default_currency") or "EGP",
                         "update_stock": 1,
                         "items": [{"item_code": state["item"], "qty": 2, "rate": 100,
                                    "warehouse": state["warehouse"]}]})
    si.insert(ignore_permissions=True)
    si.submit()
    frappe.db.commit()
    gl = frappe.db.sql("select sum(debit), sum(credit) from `tabGL Entry` where voucher_type='Sales Invoice' and voucher_no=%s", si.name)
    if not gl or not gl[0][0]:
        raise Exception("no GL Entry for %s" % si.name)
    state["si"] = si.name
    return "%s docstatus=%s total=%s GL debit=%s credit=%s" % (si.name, si.docstatus, si.grand_total, gl[0][0], gl[0][1])

def purchase():
    if not frappe.db.exists("Supplier", "CI Supplier"):
        frappe.get_doc({"doctype": "Supplier", "supplier_name": "CI Supplier",
                        "supplier_group": state["supplier_group"]}).insert(ignore_permissions=True)
    pr = frappe.get_doc({"doctype": "Purchase Receipt", "supplier": "CI Supplier",
                         "company": state["company"], "currency": frappe.db.get_value("Company", state["company"], "default_currency") or "EGP",
                         "items": [{"item_code": state["item"], "qty": 5, "rate": 80,
                                    "warehouse": state["warehouse"]}]})
    pr.insert(ignore_permissions=True)
    pr.submit()
    frappe.db.commit()
    sle = frappe.db.sql("select sum(actual_qty) from `tabStock Ledger Entry` where voucher_type='Purchase Receipt' and voucher_no=%s and is_cancelled=0", pr.name)
    state["pr"] = pr.name
    return "%s docstatus=%s SLE qty=%s" % (pr.name, pr.docstatus, sle[0][0] if sle else None)

def stock():
    q0 = frappe.db.sql("select sum(actual_qty) from `tabBin` where item_code=%s and warehouse=%s", (state["item"], state["warehouse"]))[0][0] or 0
    se = frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Issue",
                         "company": state["company"],
                         "items": [{"item_code": state["item"], "qty": 1, "s_warehouse": state["warehouse"]}]})
    se.insert(ignore_permissions=True)
    se.submit()
    frappe.db.commit()
    q1 = frappe.db.sql("select sum(actual_qty) from `tabBin` where item_code=%s and warehouse=%s", (state["item"], state["warehouse"]))[0][0] or 0
    if abs((q0 - q1) - 1) > 0.001:
        raise Exception("stock did not move: before=%s after=%s" % (q0, q1))
    return "%s qty %s -> %s" % (se.name, q0, q1)

def accounting():
    rows = frappe.db.sql("select sum(debit), sum(credit) from `tabGL Entry` where is_cancelled=0")
    d, c = rows[0]
    if abs((d or 0) - (c or 0)) > 0.01:
        raise Exception("GL not balanced: debit=%s credit=%s" % (d, c))
    n = frappe.db.sql("select count(*) from `tabGL Entry` where is_cancelled=0")[0][0]
    if not n:
        raise Exception("no GL entries at all - accounting cannot be proven on an empty ledger")
    state["gl_rows"] = n
    return "debit=%s credit=%s gl_rows=%s" % (d, c, n)

def eo_bridge():
    from eo_bridge.orders import handle_order_created
    missing = [x for x in ["EO Bridge Settings", "EO Order Link", "EO Webhook Event", "EO Payment Map"]
               if not frappe.db.exists("DocType", x)]
    if missing:
        raise Exception("missing doctypes: %s" % missing)
    ev = frappe.get_doc({"doctype": "EO Webhook Event", "event_type": "orders",
                         "event_key": "CI-EVENT-1", "payload": "{}"})
    ev.insert(ignore_permissions=True)
    frappe.db.commit()
    payload = {"id": "CI-EO-1", "phone": "01000000000", "full_name": "CI EO Customer",
               "status": "pending", "payment_method": "cod", "cost": 200, "shipping_cost": 0,
               "total_cost": 200,
               "cart_items": [{"quantity": 2, "price": 100, "product": {"sku": "CI-SKU-1"}}]}
    res = handle_order_created(ev.name, payload)
    frappe.db.commit()
    so = frappe.db.get_value("EO Order Link", {"eo_order_id": "CI-EO-1"}, "sales_order")
    if not so:
        raise Exception("no Sales Order linked: %s" % (res,))
    return "state=%s sales_order=%s" % (res.get("state") if isinstance(res, dict) else res, so)

def counts():
    inv = frappe.db.sql("select count(*) from `tabSales Invoice`")[0][0]
    rows = frappe.db.sql("select sum(debit), sum(credit) from `tabGL Entry` where is_cancelled=0")[0]
    print("COUNTS invoices=%s debit=%s credit=%s" % (inv, rows[0], rows[1]))
    return {"invoices": inv, "debit": rows[0], "credit": rows[1]}

def run():
    area("setup", setup)
    area("sale", sale)
    area("purchase", purchase)
    area("stock", stock)
    area("accounting", accounting)
    area("eo_bridge", eo_bridge)
    counts()
PY

bench --site "$SITE" execute frappe._fc.run 2>&1 | tee /tmp/fc.out
grep -E "^AREA |^COUNTS " /tmp/fc.out

echo "=== BACKUP + RESTORE ==="
bench --site "$SITE" backup --with-files > /tmp/bk.log 2>&1
echo "BACKUP_RC=$?"
BK=$(ls -t "$B"/sites/$SITE/private/backups/*-database.sql.gz 2>/dev/null | head -1)
echo "BACKUP_FILE=$BK"
SRC_COUNTS=$(grep -E "^COUNTS " /tmp/fc.out | tail -1)
echo "SOURCE_$SRC_COUNTS"
if [ -n "$BK" ]; then
  bench new-site restore.local --db-root-password "${DBPASS:-root}" --admin-password "${ADMINPASS:-admin}" --force > /tmp/ns.log 2>&1
  NS_RC=$?
  echo "NEWSITE_RC=$NS_RC"
  if [ "$NS_RC" != "0" ]; then
    echo "--- new-site failure ---"
    tail -15 /tmp/ns.log
  fi
  bench --site restore.local restore "$BK" --db-root-password "${DBPASS:-root}" > /tmp/rs.log 2>&1
  RS_RC=$?
  echo "RESTORE_RC=$RS_RC"
  if [ "$RS_RC" != "0" ]; then
    echo "--- restore failure ---"
    tail -15 /tmp/rs.log
  fi
  tail -5 /tmp/rs.log
  bench --site restore.local execute frappe._fc.counts 2>&1 | grep -E "^COUNTS " | sed 's/^COUNTS /RESTORED_COUNTS /'
  SRC_INV=$(printf '%s' "$SRC_COUNTS" | sed -n 's/.*invoices=\([0-9]*\).*/\1/p')
  RST_INV=$(bench --site restore.local execute frappe._fc.counts 2>/dev/null | sed -n 's/^COUNTS invoices=\([0-9]*\).*/\1/p' | tail -1)
  echo "AREA backup_restore: source_invoices=${SRC_INV:-?} restored_invoices=${RST_INV:-?}"
else
  echo "AREA backup_restore: FAIL no backup file produced"
fi
rm -f "$FC_FILE"
