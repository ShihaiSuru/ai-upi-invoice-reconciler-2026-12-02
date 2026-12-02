#!/usr/bin/env python3
"""
AI UPI Invoice Reconciler – Starter for Indian MSMEs
Matches UPI transactions to invoices and estimates short-term cash flow.
No external libraries required.
"""

from datetime import datetime, timedelta
from collections import defaultdict

# ---------------------------------------------------------------------------
# Sample data (replace with real CSV / API feeds)
# ---------------------------------------------------------------------------

upi_transactions = [
    {"id": "UPI001", "date": "2026-12-01", "amount": 25000, "note": "Inv-1042", "type": "in"},
    {"id": "UPI002", "date": "2026-12-02", "amount": 18500, "note": "payment", "type": "in"},
    {"id": "UPI003", "date": "2026-12-02", "amount": 4200, "note": "vendor", "type": "out"},
    {"id": "UPI004", "date": "2026-11-28", "amount": 32000, "note": "Inv-1038", "type": "in"},
    {"id": "UPI005", "date": "2026-12-03", "amount": 9800, "note": "", "type": "in"},
]

invoices = [
    {"id": "Inv-1042", "date": "2026-11-30", "amount": 25000, "customer": "Sharma Traders", "status": "open"},
    {"id": "Inv-1045", "date": "2026-12-01", "amount": 18500, "customer": "Patel Stores", "status": "open"},
    {"id": "Inv-1038", "date": "2026-11-25", "amount": 32000, "customer": "Kumar Agencies", "status": "open"},
    {"id": "Inv-1048", "date": "2026-12-02", "amount": 15000, "customer": "Mehta & Co", "status": "open"},
]

# ---------------------------------------------------------------------------
# Matching logic
# ---------------------------------------------------------------------------

def parse_date(d):
    return datetime.strptime(d, "%Y-%m-%d")

def match_transactions(transactions, invoices, day_tolerance=3):
    matched = []
    unmatched_upi = []
    open_invoices = {inv["id"]: inv for inv in invoices if inv["status"] == "open"}

    for txn in transactions:
        if txn["type"] != "in":
            unmatched_upi.append(txn)
            continue

        best_match = None
        # Prefer exact note match
        if txn["note"] in open_invoices:
            inv = open_invoices[txn["note"]]
            if abs(inv["amount"] - txn["amount"]) < 1:
                best_match = inv
        # Fallback: amount + date proximity
        if not best_match:
            txn_date = parse_date(txn["date"])
            for inv_id, inv in list(open_invoices.items()):
                if abs(inv["amount"] - txn["amount"]) < 1:
                    inv_date = parse_date(inv["date"])
                    if abs((txn_date - inv_date).days) <= day_tolerance:
                        best_match = inv
                        break

        if best_match:
            matched.append({"upi": txn, "invoice": best_match})
            del open_invoices[best_match["id"]]
        else:
            unmatched_upi.append(txn)

    return matched, unmatched_upi, list(open_invoices.values())

# ---------------------------------------------------------------------------
# Simple cash-flow estimate
# ---------------------------------------------------------------------------

def estimate_cashflow(matched, unmatched_upi, open_invoices, horizon_days=14):
    today = datetime(2026, 12, 2)  # demo date
    end = today + timedelta(days=horizon_days)

    inflow = sum(m["upi"]["amount"] for m in matched)
    expected_in = sum(inv["amount"] for inv in open_invoices)
    outflow = sum(t["amount"] for t in unmatched_upi if t["type"] == "out")

    net = inflow + expected_in - outflow
    buffer_needed = max(0, -net + 50000)  # keep a small safety buffer

    return {
        "horizon_days": horizon_days,
        "confirmed_inflow": inflow,
        "expected_open_invoices": expected_in,
        "known_outflow": outflow,
        "net_position": net,
        "recommended_buffer": buffer_needed,
    }

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=== AI UPI Invoice Reconciler (MSME Demo) ===\n")

    matched, unmatched_upi, still_open = match_transactions(upi_transactions, invoices)

    print(f"Matched pairs: {len(matched)}")
    for m in matched:
        print(f"  {m['invoice']['id']} ↔ {m['upi']['id']}  ₹{m['upi']['amount']:,}")

    print(f"\nUnmatched UPI inflows: {len([t for t in unmatched_upi if t['type']=='in'])}")
    for t in unmatched_upi:
        if t["type"] == "in":
            print(f"  {t['id']}  ₹{t['amount']:,}  note='{t['note']}'")

    print(f"\nStill open invoices: {len(still_open)}")
    for inv in still_open:
        print(f"  {inv['id']}  {inv['customer']}  ₹{inv['amount']:,}")

    forecast = estimate_cashflow(matched, unmatched_upi, still_open)
    print("\n=== 14-Day Cash-Flow Estimate ===")
    print(f"Confirmed inflow:     ₹{forecast['confirmed_inflow']:,}")
    print(f"Expected from open:   ₹{forecast['expected_open_invoices']:,}")
    print(f"Known outflow:        ₹{forecast['known_outflow']:,}")
    print(f"Net position:         ₹{forecast['net_position']:,}")
    print(f"Recommended buffer:   ₹{forecast['recommended_buffer']:,}")

    print("\nTip: Replace the sample lists with real CSV data for production use.")

if __name__ == "__main__":
    main()
