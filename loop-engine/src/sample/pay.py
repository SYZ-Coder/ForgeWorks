"""Sample code with intentionally planted bugs for --no-dry-run validation.

This file exists so `python run.py src/sample/ --no-dry-run` has real code to
review and fix. The bugs below are the kind a 4-perspective reviewer should
catch (security / correctness). DO NOT FIX THEM HERE — they are the test target.

Expected findings (high-confidence):
  - src/sample/pay.py:12  Critical / security   SQL injection via string concat
  - src/sample/pay.py:24  Major   / correctness amount may be None -> NPE
  - src/sample/pay.py:30  Minor   / quality      broad except swallows errors
"""
import sqlite3


def get_payment_by_user(conn: sqlite3.Connection, user_id: str):
    """Return a user's payment row. BUG: SQL injection via string concatenation."""
    cur = conn.cursor()
    # SECURITY: concatenating user input into SQL — classic injection.
    cur.execute("SELECT id, amount, status FROM payments WHERE user_id = " + str(user_id))
    return cur.fetchone()


def charge(amount, currency="USD"):
    """Charge a payment. BUG: amount may be None -> TypeError on comparison."""
    # CORRECTNESS: no None/empty guard; None here throws on `amount > 0`.
    if amount > 0:
        return {"amount": amount, "currency": currency, "status": "paid"}
    return {"amount": amount, "currency": currency, "status": "rejected"}


def settle(payment):
    """Settle a payment, swallow all errors. BUG: broad except hides failures."""
    try:
        # ...settle logic...
        return True
    except Exception:
        # QUALITY: swallowing every exception silently — failures vanish.
        return False
