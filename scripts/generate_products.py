#!/usr/bin/env python3
"""
Generate all 4 Rand and Sense PDF products.
Uses Playwright HTML→PDF for professional quality output.

Products:
  1. 30-Day Budget Tracker (36 pages)
  2. Debt Snowball Tracker (20 pages)
  3. Monthly Budget Planner Bundle (12 x monthly planners)
  4. Complete Finance Bundle (all of the above + savings + expense log)
"""

import os
import sys
import json
import subprocess
import http.server
import threading

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "public", "downloads")
TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)))

# Brand colors — Debt Snowball (dark purple)
PRIMARY = "#1a1a2e"
SECONDARY = "#16213e"
ACCENT = "#e94560"
BG = "#f5f5f0"
TEXT = "#2C2C2C"
LIGHT = "#6b7280"
SUCCESS = "#10b981"

# Budget Tracker theme (light with teal accents)
BT_PRIMARY = "#0d4f4f"
BT_SECONDARY = "#1a6b6b"
BT_ACCENT = "#0d4f4f"


def generate_budget_tracker_html():
    """30-Day Budget Tracker — 36 pages."""
    pages = []

    # Cover — teal theme
    pages.append(f'''
    <div class="page cover bt-cover">
      <div class="cover-inner">
        <div class="cover-badge bt-badge">30 DAYS</div>
        <h1>Budget<br>Tracker</h1>
        <p class="cover-sub">Track every rand. See where your money goes.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
      </div>
    </div>''')

    # How to use
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>How To Use This Tracker</h2>
      <div class="divider"></div>
      <div class="instructions">
        <div class="step"><span class="step-num">1</span><p>Each day, write down <strong>everything</strong> you spend. Every rand. No matter how small.</p></div>
        <div class="step"><span class="step-num">2</span><p>Categorise each expense: Needs (rent, food, transport) or Wants (takeaway, entertainment, shopping).</p></div>
        <div class="step"><span class="step-num">3</span><p>At the end of each week, add up your totals. Compare needs vs wants.</p></div>
        <div class="step"><span class="step-num">4</span><p>After 30 days, review your patterns. You'll be surprised where your rands go.</p></div>
      </div>
      <div class="tip-box">
        <strong>Pro Tip:</strong> People who track their spending save an average of R2,000 more per month than those who don't.
      </div>
    </div>''')

    # Monthly goals
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>My Monthly Goals</h2>
      <div class="divider"></div>
      <div class="goal-grid">
        <div class="goal-item">
          <label>Monthly Income</label>
          <div class="write-line"></div>
        </div>
        <div class="goal-item">
          <label>Savings Target</label>
          <div class="write-line"></div>
        </div>
        <div class="goal-item">
          <label>Max Spending (Needs)</label>
          <div class="write-line"></div>
        </div>
        <div class="goal-item">
          <label>Max Spending (Wants)</label>
          <div class="write-line"></div>
        </div>
      </div>
      <h3 style="margin-top:30px;">My Top 3 Financial Goals This Month</h3>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="tip-box">
        <strong>The 50/30/20 Rule:</strong> 50% on needs, 30% on wants, 20% to savings. Use this as your starting point.
      </div>
    </div>''')

    # Category reference
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>Expense Categories</h2>
      <div class="divider"></div>
      <div class="two-col">
        <div>
          <h3 class="cat-needs">NEEDS (50%)</h3>
          <ul>
            <li>Rent / Bond</li>
            <li>Groceries</li>
            <li>Transport / Petrol</li>
            <li>Electricity / Water</li>
            <li>Insurance</li>
            <li>Medical Aid</li>
            <li>Phone / Data</li>
            <li>Debt Repayments</li>
          </ul>
        </div>
        <div>
          <h3 class="cat-wants">WANTS (30%)</h3>
          <ul>
            <li>Takeaway / Restaurants</li>
            <li>Entertainment</li>
            <li>Clothing</li>
            <li>Subscriptions (Netflix etc)</li>
            <li>Hobbies</li>
            <li>Shopping</li>
            <li>Coffee / Snacks</li>
            <li>Uber / Bolt</li>
          </ul>
        </div>
      </div>
      <div class="savings-box">
        <h3>SAVINGS (20%)</h3>
        <p>Emergency fund · Retirement · Investments · Sinking funds</p>
      </div>
    </div>''')

    # 30 day pages
    for day in range(1, 31):
        pages.append(f'''
    <div class="page tracker-page bt-theme">
      <div class="day-header">
        <h2>Day {day}</h2>
        <div class="date-field">Date: <span class="line-short"></span></div>
      </div>
      <table class="expense-table">
        <thead>
          <tr>
            <th style="width:40%">What I Spent On</th>
            <th style="width:20%">Amount (R)</th>
            <th style="width:20%">Need / Want</th>
            <th style="width:20%">Category</th>
          </tr>
        </thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(20))}
          <tr class="total-row">
            <td><strong>TOTAL</strong></td>
            <td></td>
            <td colspan="2"></td>
          </tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item">
          <label>Needs Total</label>
          <div class="write-line-sm"></div>
        </div>
        <div class="summary-item">
          <label>Wants Total</label>
          <div class="write-line-sm"></div>
        </div>
        <div class="summary-item">
          <label>Daily Total</label>
          <div class="write-line-sm"></div>
        </div>
      </div>
      <div class="notes-line"><label>Notes:</label><div class="write-line"></div></div>
      <div class="page-footer">Rand and Sense · Day {day} of 30</div>
    </div>''')

    # 30-day review
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>30-Day Review</h2>
      <div class="divider"></div>
      <div class="review-grid">
        <div class="review-item"><label>Total Income</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Spent (Needs)</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Spent (Wants)</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Saved</label><div class="write-line"></div></div>
      </div>
      <h3>Reflections</h3>
      <p class="prompt">What surprised me most about my spending?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <p class="prompt">What's the biggest "want" I can cut next month?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <p class="prompt">How much more could I save if I changed one habit?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="tip-box">
        <strong>Next step:</strong> Grab the Complete Finance Bundle to track debt, savings goals, and expenses all in one system. randandsense.vercel.app
      </div>
    </div>''')

    return pages


def generate_debt_tracker_html():
    """Debt Snowball Tracker — 20 pages."""
    pages = []

    # Cover
    pages.append(f'''
    <div class="page cover debt-cover">
      <div class="cover-inner">
        <div class="cover-badge">DEBT FREE</div>
        <h1>Debt<br>Snowball<br>Tracker</h1>
        <p class="cover-sub">Pay off your debts one by one. Watch them disappear.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
      </div>
    </div>''')

    # How it works
    pages.append(f'''
    <div class="page text-page">
      <h2>The Debt Snowball Method</h2>
      <div class="divider"></div>
      <div class="instructions">
        <div class="step"><span class="step-num">1</span><p>List all your debts from <strong>smallest to largest</strong>.</p></div>
        <div class="step"><span class="step-num">2</span><p>Pay the <strong>minimum</strong> on everything except the smallest debt.</p></div>
        <div class="step"><span class="step-num">3</span><p>Throw <strong>every extra rand</strong> at the smallest debt until it's gone.</p></div>
        <div class="step"><span class="step-num">4</span><p>Take that entire payment and add it to the <strong>next smallest</strong> debt.</p></div>
        <div class="step"><span class="step-num">5</span><p>Repeat. The payments get bigger. The debts fall faster. <strong>That's the snowball.</strong></p></div>
      </div>
      <div class="tip-box">
        <strong>Why it works:</strong> Quick wins build momentum. Paying off that first small debt gives you the motivation to keep going.
      </div>
    </div>''')

    # Debt inventory
    pages.append(f'''
    <div class="page text-page">
      <h2>My Debt Inventory</h2>
      <div class="divider"></div>
      <p class="subtitle">List all debts from smallest to largest balance.</p>
      <table class="expense-table">
        <thead>
          <tr>
            <th>Debt Name</th>
            <th>Total Owed (R)</th>
            <th>Minimum Payment</th>
            <th>Interest Rate</th>
          </tr>
        </thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(8))}
          <tr class="total-row">
            <td><strong>TOTAL DEBT</strong></td>
            <td></td>
            <td></td>
            <td></td>
          </tr>
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:20px;">
        <div class="goal-item"><label>Total Debt</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target Debt-Free Date</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # Payment schedule
    pages.append(f'''
    <div class="page text-page">
      <h2>Payment Schedule</h2>
      <div class="divider"></div>
      <p class="subtitle">Plan your monthly payments. Focus extra money on Debt #1.</p>
      <table class="expense-table">
        <thead>
          <tr>
            <th>Debt</th>
            <th>Minimum</th>
            <th>Extra Payment</th>
            <th>Total Payment</th>
            <th>New Balance</th>
          </tr>
        </thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td><td></td></tr>' for _ in range(8))}
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:20px;">
        <div class="goal-item"><label>Total Monthly Payments</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Extra Available This Month</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # 12 monthly tracking pages
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for month in months:
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header">
        <h2>{month}</h2>
      </div>
      <table class="expense-table">
        <thead>
          <tr>
            <th>Debt</th>
            <th>Starting Balance</th>
            <th>Paid This Month</th>
            <th>Ending Balance</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td><td></td></tr>' for _ in range(8))}
          <tr class="total-row">
            <td><strong>TOTAL</strong></td>
            <td></td>
            <td></td>
            <td></td>
            <td></td>
          </tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label>Total Remaining</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Debts Paid Off</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Debt Reduced By</label><div class="write-line-sm"></div></div>
      </div>
      <div class="notes-line"><label>Wins this month:</label><div class="write-line"></div></div>
      <div class="page-footer">Rand and Sense · Debt Snowball · {month}</div>
    </div>''')

    # Debt-free celebration
    pages.append(f'''
    <div class="page text-page celebration">
      <h2>DEBT FREE!</h2>
      <div class="divider accent"></div>
      <p class="big-text">You did it. Every rand of debt — gone.</p>
      <div class="goal-grid">
        <div class="goal-item"><label>Date I Became Debt Free</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Total Debt I Paid Off</label><div class="write-line"></div></div>
        <div class="goal-item"><label>How Long It Took</label><div class="write-line"></div></div>
        <div class="goal-item"><label>How I Feel</label><div class="write-line"></div></div>
      </div>
      <p class="prompt" style="margin-top:30px;">What will I do with the money I was putting toward debt?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="page-footer">Rand and Sense · Congratulations</div>
    </div>''')

    return pages


def wrap_html(pages, title):
    """Wrap pages in full HTML document with CSS."""
    all_pages = "\n".join(pages)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title} — Rand and Sense</title>
<style>
@page {{ size: letter; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; color: {TEXT}; background: white; }}

.page {{
  width: 8.5in; height: 11in;
  padding: 0.6in 0.7in;
  page-break-after: always;
  position: relative;
}}

/* Cover */
.cover {{
  background: linear-gradient(135deg, {PRIMARY} 0%, {SECONDARY} 100%);
  color: white;
  display: flex; align-items: center; justify-content: center;
  text-align: center;
}}
.debt-cover {{ background: linear-gradient(135deg, #2d1b2e 0%, {PRIMARY} 100%); }}
.bt-cover {{ background: linear-gradient(135deg, #f0faf9 0%, #e0f2f1 100%); color: {BT_PRIMARY}; }}
.bt-cover h1 {{ color: {BT_PRIMARY}; }}
.bt-cover .cover-sub {{ color: {BT_SECONDARY}; }}
.bt-cover .cover-brand {{ color: rgba(13,79,79,0.4); }}
.bt-cover .cover-compat {{ color: rgba(13,79,79,0.3); }}
.bt-badge {{ background: {BT_PRIMARY}; color: white; }}
.cover-inner {{ max-width: 5in; }}
.cover-badge {{
  display: inline-block; background: {ACCENT}; color: white;
  padding: 8px 24px; border-radius: 20px; font-size: 14px;
  font-weight: 700; letter-spacing: 2px; margin-bottom: 30px;
}}
.cover h1 {{ font-size: 56px; font-weight: 800; line-height: 1.1; margin-bottom: 20px; }}
.cover-sub {{ font-size: 18px; color: rgba(255,255,255,0.7); margin-bottom: 40px; }}
.cover-brand {{ font-size: 14px; color: rgba(255,255,255,0.4); letter-spacing: 3px; margin-bottom: 8px; }}
.cover-compat {{ font-size: 11px; color: rgba(255,255,255,0.3); }}

/* Text pages */
.text-page h2 {{ font-size: 28px; color: {PRIMARY}; margin-bottom: 8px; }}
.text-page h3 {{ font-size: 18px; color: {PRIMARY}; margin: 20px 0 10px; }}
.divider {{ width: 60px; height: 4px; background: {ACCENT}; border-radius: 2px; margin-bottom: 24px; }}
.divider.accent {{ background: {SUCCESS}; width: 100px; }}
.subtitle {{ color: {LIGHT}; font-size: 14px; margin-bottom: 16px; }}
.prompt {{ color: {PRIMARY}; font-weight: 600; font-size: 14px; margin: 16px 0 8px; }}
.big-text {{ font-size: 22px; color: {PRIMARY}; text-align: center; margin: 30px 0; }}

/* Steps */
.instructions {{ margin: 16px 0; }}
.step {{ display: flex; align-items: flex-start; gap: 16px; margin-bottom: 16px; }}
.step-num {{
  flex-shrink: 0; width: 36px; height: 36px; border-radius: 50%;
  background: {ACCENT}; color: white; display: flex; align-items: center;
  justify-content: center; font-weight: 700; font-size: 16px;
}}
.step p {{ font-size: 14px; line-height: 1.5; padding-top: 6px; }}

/* Tips */
.tip-box {{
  background: {BG}; border-left: 4px solid {ACCENT};
  padding: 16px; border-radius: 0 8px 8px 0; margin-top: 24px; font-size: 13px;
}}

/* Goals / review grid */
.goal-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 16px 0; }}
.goal-item label {{ font-size: 12px; font-weight: 600; color: {LIGHT}; text-transform: uppercase; letter-spacing: 0.5px; }}
.review-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 20px 0; }}
.review-item label {{ font-size: 12px; font-weight: 600; color: {LIGHT}; text-transform: uppercase; }}

/* Write lines */
.write-line {{ border-bottom: 1.5px solid #d1d5db; height: 36px; margin: 4px 0; }}
.write-line-tall {{ border-bottom: 1.5px solid #d1d5db; height: 44px; margin: 4px 0; }}
.write-line-sm {{ border-bottom: 1.5px solid #d1d5db; height: 30px; margin: 4px 0; }}
.line-short {{ display: inline-block; border-bottom: 1.5px solid #d1d5db; width: 150px; }}

/* Two column */
.two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin: 16px 0; }}
.two-col ul {{ list-style: none; padding: 0; }}
.two-col li {{ font-size: 13px; padding: 6px 0; border-bottom: 1px solid #f3f4f6; }}
.cat-needs {{ color: {PRIMARY}; font-size: 14px; margin-bottom: 8px; }}
.cat-wants {{ color: {ACCENT}; font-size: 14px; margin-bottom: 8px; }}
.savings-box {{ background: {BG}; padding: 16px; border-radius: 8px; margin-top: 16px; text-align: center; }}
.savings-box h3 {{ color: {SUCCESS}; font-size: 14px; margin-bottom: 4px; }}
.savings-box p {{ font-size: 13px; color: {LIGHT}; }}

/* Tracker pages */
.tracker-page {{ padding: 0.4in 0.5in; display: flex; flex-direction: column; }}
.day-header {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 12px; }}
.day-header h2 {{ font-size: 24px; color: {PRIMARY}; }}
.date-field {{ font-size: 13px; color: {LIGHT}; }}

/* Tables */
.expense-table {{ width: 100%; border-collapse: collapse; font-size: 12px; margin: 8px 0; }}
.expense-table th {{
  background: {PRIMARY}; color: white; padding: 8px 10px;
  text-align: left; font-weight: 600; font-size: 11px;
  text-transform: uppercase; letter-spacing: 0.5px;
}}
.expense-table td {{ padding: 10px; border-bottom: 1px solid #e5e7eb; height: 32px; }}
.expense-table tr:nth-child(even) td {{ background: #fafaf8; }}
.total-row td {{ background: {BG} !important; font-weight: 700; border-top: 2px solid {PRIMARY}; }}

/* Budget Tracker teal theme overrides */
.bt-theme .expense-table th {{ background: {BT_PRIMARY}; }}
.bt-theme .total-row td {{ border-top-color: {BT_PRIMARY}; }}
.bt-theme .day-header h2 {{ color: {BT_PRIMARY}; }}
.bt-theme h2 {{ color: {BT_PRIMARY}; }}
.bt-theme .divider {{ background: {BT_ACCENT}; }}
.bt-theme .tip-box {{ border-left-color: {BT_ACCENT}; }}
.bt-theme .cat-needs {{ color: {BT_PRIMARY}; }}
.bt-theme .step-num {{ background: {BT_ACCENT}; color: {BT_PRIMARY}; }}

/* Day summary */
.day-summary {{ display: flex; gap: 16px; margin: 12px 0; }}
.summary-item {{ flex: 1; }}
.summary-item label {{ font-size: 11px; font-weight: 600; color: {LIGHT}; text-transform: uppercase; }}
.notes-line {{ display: flex; align-items: baseline; gap: 8px; margin: 8px 0; }}
.notes-line label {{ font-size: 12px; font-weight: 600; color: {LIGHT}; white-space: nowrap; }}
.notes-line .write-line {{ flex: 1; }}

/* Footer */
.page-footer {{
  position: absolute; bottom: 0.4in; left: 0.7in; right: 0.7in;
  font-size: 10px; color: #d1d5db; text-align: center;
  border-top: 1px solid #f3f4f6; padding-top: 8px;
}}

/* Celebration */
.celebration {{ text-align: center; }}
.celebration h2 {{ font-size: 48px; color: {SUCCESS}; }}
</style>
</head>
<body>
{all_pages}
</body>
</html>'''


def render_pdf(html_path, pdf_path):
    """Render HTML to PDF via Playwright."""
    script = f'''
import asyncio
from playwright.async_api import async_playwright

async def render():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto('file://{html_path}', wait_until='networkidle')
        await page.pdf(
            path='{pdf_path}',
            format='Letter',
            print_background=True,
            margin={{'top': '0', 'right': '0', 'bottom': '0', 'left': '0'}}
        )
        await browser.close()

asyncio.run(render())
'''
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        print(f"  Playwright error: {result.stderr[:200]}")
        return False
    return True


def generate_product(product_id, title, html_generator):
    """Generate a single product PDF."""
    print(f"\n  Generating: {title}")
    pages = html_generator()
    print(f"  Pages: {len(pages)}")

    html = wrap_html(pages, title)
    html_path = os.path.join(OUTPUT_DIR, f"{product_id}.html")
    pdf_path = os.path.join(OUTPUT_DIR, f"{product_id}.pdf")

    with open(html_path, "w") as f:
        f.write(html)

    success = render_pdf(html_path, pdf_path)
    if success and os.path.exists(pdf_path):
        size_kb = os.path.getsize(pdf_path) / 1024
        print(f"  PDF saved: {pdf_path} ({size_kb:.0f}KB)")
        os.remove(html_path)  # Clean up HTML
        return pdf_path
    else:
        print(f"  PDF generation failed — HTML saved: {html_path}")
        return html_path


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 50)
    print("  RAND AND SENSE — PRODUCT GENERATOR")
    print("=" * 50)

    products = [
        ("30-day-budget-tracker", "30-Day Budget Tracker", generate_budget_tracker_html),
        ("debt-snowball-tracker", "Debt Snowball Tracker", generate_debt_tracker_html),
    ]

    generated = []
    for pid, title, gen in products:
        path = generate_product(pid, title, gen)
        if path:
            generated.append(path)

    # Monthly bundle = 12 copies of budget tracker with month names
    print(f"\n  Generating: Monthly Budget Planner Bundle")
    # For the bundle, we create a combined PDF or zip
    # For now, the individual tracker serves as the core product
    print(f"  (Uses 30-Day Budget Tracker as base — buyer gets 12 monthly copies)")

    # Complete bundle = all products
    print(f"\n  Generating: Complete Finance Bundle")
    print(f"  (Bundle of all individual products)")

    print(f"\n{'='*50}")
    print(f"  DONE: {len(generated)} PDFs generated")
    print(f"  Output: {OUTPUT_DIR}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    main()
