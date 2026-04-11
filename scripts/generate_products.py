#!/usr/bin/env python3
"""
Generate all 8 Rands and Cents PDF products.
Uses Playwright HTML->PDF for professional quality output.

Products:
  1. 30-Day Budget Tracker
  2. Debt Snowball Tracker
  3. Savings Goal Tracker
  4. Monthly Expense Log
  5. 50/30/20 Budget Planner
  6. 30-Day No-Spend Challenge
  7. Couples Budget Planner
  8. Student Budget Tracker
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

# ── Brand constants ──
BRAND = "Rands and Cents"
BRAND_SLUG = "randandcents"
BRAND_URL = "randandcents.co.za"

# ── Colour system ──
NEEDS_CLR = "#0d9488"      # teal green — needs / positive
WANTS_CLR = "#ea580c"      # warm orange — wants / negative
SAVINGS_CLR = "#0d4f4f"    # dark teal — savings / progress

# Legacy base palette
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

# ── Theme colors for products ──
SG_PRIMARY = "#1a5276"
SG_ACCENT = "#2ecc71"
EL_PRIMARY = "#7d3c98"
EL_ACCENT = "#f39c12"
FT_PRIMARY = "#117a65"
FT_ACCENT = "#e74c3c"
NS_PRIMARY = "#c0392b"
NS_ACCENT = "#27ae60"
CP_PRIMARY = "#8e44ad"
CP_ACCENT = "#e84393"
ST_PRIMARY = "#2980b9"
ST_ACCENT = "#f1c40f"


# ═══════════════════════════════════════════════════════════════
#  HELPER: reusable page fragments
# ═══════════════════════════════════════════════════════════════

def _dashboard_page(color, title, targets_html, thermometer_label, streak_count, streak_label, why_line=True):
    """Generic dashboard / progress page inserted after goals."""
    streak_boxes = "".join(
        f'<div class="streak-box">{i}</div>' for i in range(1, streak_count + 1)
    )
    why_section = '''
      <h3 style="margin-top:18px;">Why I'm Doing This</h3>
      <div class="write-line-tall"></div>
    ''' if why_line else ''
    return f'''
    <div class="page text-page">
      <h2 style="color:{color};">Dashboard</h2>
      <div class="divider" style="background:{color};"></div>
      <div class="dashboard-box" style="border-color:{color};">
        <h3 style="color:{color};margin-bottom:12px;">My Targets</h3>
        {targets_html}
      </div>
      <div class="dashboard-box" style="border-color:{color};margin-top:16px;">
        <h3 style="color:{color};margin-bottom:8px;">{thermometer_label}</h3>
        <div class="thermometer"><div class="thermometer-fill" style="width:0%;background:{color};"></div></div>
        <p style="font-size:11px;color:{LIGHT};margin-top:4px;">Shade in your progress as you go.</p>
      </div>
      <div class="dashboard-box" style="border-color:{color};margin-top:16px;">
        <h3 style="color:{color};margin-bottom:8px;">{streak_label}</h3>
        <div class="streak-row">{streak_boxes}</div>
      </div>
      {why_section}
    </div>'''


def _weekly_summary_page(week_num, end_day, color, product_label):
    """Weekly summary page for daily trackers (budget, no-spend)."""
    return f'''
    <div class="page text-page">
      <h2 style="color:{color};">Week {week_num} Summary</h2>
      <div class="divider" style="background:{color};"></div>
      <table class="expense-table">
        <thead><tr style="background:{color};color:white;">
          <th>Metric</th><th>Budget / Target</th><th>Actual</th><th>Difference</th>
        </tr></thead>
        <tbody>
          <tr><td>Needs Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Wants Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Total Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{color};"><td><strong>Running Total (Day 1-{end_day})</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <p class="prompt" style="color:{color};">Am I on track? What do I need to adjust next week?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; {product_label} &middot; Week {week_num}</div>
    </div>'''


def _quarterly_summary_page(quarter, months_list, color, product_label):
    """Quarterly summary for monthly trackers."""
    month_rows = "".join(f'<tr><td>{m}</td><td></td><td></td><td></td></tr>' for m in months_list)
    return f'''
    <div class="page text-page">
      <h2 style="color:{color};">Q{quarter} Summary</h2>
      <div class="divider" style="background:{color};"></div>
      <table class="expense-table">
        <thead><tr style="background:{color};color:white;">
          <th>Month</th><th>Budget / Target</th><th>Actual</th><th>Difference</th>
        </tr></thead>
        <tbody>
          {month_rows}
          <tr class="total-row" style="border-top-color:{color};"><td><strong>Quarter Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <p class="prompt" style="color:{color};">Progress vs targets — am I on track?</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{color};">What will I do differently next quarter?</p>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; {product_label} &middot; Q{quarter}</div>
    </div>'''


def _improved_final_review(color, accent, title, summary_rows_html, product_label):
    """Structured final review / action page."""
    return f'''
    <div class="page text-page">
      <h2 style="color:{color};">{title}</h2>
      <div class="divider" style="background:{accent};"></div>
      <table class="expense-table">
        <thead><tr style="background:{color};color:white;">
          <th>Category</th><th>Budget / Target</th><th>Actual / Achieved</th><th>Difference</th>
        </tr></thead>
        <tbody>
          {summary_rows_html}
        </tbody>
      </table>

      <h3 style="color:{color};margin-top:16px;">Top 3 Spending Categories</h3>
      <div class="write-line"></div>
      <div class="write-line"></div>
      <div class="write-line"></div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">Action Commitments</p>
        <p style="font-size:13px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Next month I will: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How in-control do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>

      <div class="page-footer">{BRAND} &middot; {product_label} &middot; {BRAND_URL}</div>
    </div>'''


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 1: 30-Day Budget Tracker
# ═══════════════════════════════════════════════════════════════

def generate_budget_tracker_html():
    """30-Day Budget Tracker."""
    pages = []

    # Cover
    pages.append(f'''
    <div class="page cover bt-cover">
      <div class="cover-inner">
        <div class="cover-badge bt-badge">30 DAYS</div>
        <h1>Budget<br>Tracker</h1>
        <p class="cover-sub">Track every rand. See where your money goes.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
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
          <label>Savings Target (20%)</label>
          <div class="write-line"></div>
        </div>
        <div class="goal-item">
          <label>Max Spending — Needs (50%)</label>
          <div class="write-line"></div>
        </div>
        <div class="goal-item">
          <label>Max Spending — Wants (30%)</label>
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

    # Dashboard page
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label>50% Needs Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>30% Wants Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>20% Savings Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Daily Spend Limit (R)</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(BT_PRIMARY, "Dashboard", targets_html, "Savings Progress", 30, "30-Day Streak — tick each day you track"))

    # Category reference
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>Expense Categories</h2>
      <div class="divider"></div>
      <div class="two-col">
        <div>
          <h3 class="needs-header" style="padding:6px 10px;border-radius:4px;font-size:14px;margin-bottom:8px;">NEEDS (50%)</h3>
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
          <h3 class="wants-header" style="padding:6px 10px;border-radius:4px;font-size:14px;margin-bottom:8px;">WANTS (30%)</h3>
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
      <div class="savings-box" style="background:{SAVINGS_CLR};color:white;">
        <h3 style="color:white;">SAVINGS (20%)</h3>
        <p style="color:rgba(255,255,255,0.85);">Emergency fund &middot; Retirement &middot; Investments &middot; Sinking funds</p>
      </div>
    </div>''')

    # 30 day pages with weekly summaries after Day 7, 14, 21, 28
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
            <th class="needs-header" style="width:45%">What I Spent On</th>
            <th style="width:18%">Amount (R)</th>
            <th style="width:17%">Need / Want</th>
            <th style="width:20%">Category</th>
          </tr>
        </thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(12))}
          <tr class="total-row">
            <td><strong>TOTAL</strong></td>
            <td></td>
            <td colspan="2"></td>
          </tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item">
          <label style="color:{NEEDS_CLR};">Needs Total</label>
          <div class="write-line-sm"></div>
        </div>
        <div class="summary-item">
          <label style="color:{WANTS_CLR};">Wants Total</label>
          <div class="write-line-sm"></div>
        </div>
        <div class="summary-item">
          <label>Daily Total</label>
          <div class="write-line-sm"></div>
        </div>
        <div class="summary-item">
          <label style="color:{SAVINGS_CLR};">Running Total</label>
          <div class="write-line-sm"></div>
        </div>
      </div>
      <div class="notes-line"><label>Notes:</label><div class="write-line"></div></div>
      <div class="page-footer">{BRAND} &middot; Day {day} of 30</div>
    </div>''')

        # Weekly summary after Day 7, 14, 21, 28
        if day in (7, 14, 21, 28):
            week_num = day // 7
            pages.append(_weekly_summary_page(week_num, day, BT_PRIMARY, "Budget Tracker"))

    # Improved 30-day review
    summary_rows = '''
          <tr><td>Needs Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Wants Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Total</strong></td><td></td><td></td><td></td></tr>'''
    pages.append(_improved_final_review(BT_PRIMARY, NEEDS_CLR, "30-Day Review", summary_rows, "Budget Tracker"))

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 2: Debt Snowball Tracker
# ═══════════════════════════════════════════════════════════════

def generate_debt_tracker_html():
    """Debt Snowball Tracker."""
    pages = []

    # Cover
    pages.append(f'''
    <div class="page cover debt-cover">
      <div class="cover-inner">
        <div class="cover-badge">DEBT FREE</div>
        <h1>Debt<br>Snowball<br>Tracker</h1>
        <p class="cover-sub">Pay off your debts one by one. Watch them disappear.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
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

    # Dashboard
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label>Total Starting Debt (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Target Debt-Free Date</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Monthly Payment Budget (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Number of Debts</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(PRIMARY, "Dashboard", targets_html, "Debt Payoff Progress", 12, "12-Month Streak — tick each month you pay extra"))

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

    # 12 monthly tracking pages with quarterly check-ins
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, month in enumerate(months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header">
        <h2>{month}</h2>
      </div>
      <table class="expense-table">
        <thead>
          <tr>
            <th style="width:25%">Debt</th>
            <th style="width:18%">Starting Balance</th>
            <th style="width:18%">Paid This Month</th>
            <th style="width:18%">Ending Balance</th>
            <th class="needs-header" style="width:21%">Status</th>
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
        <div class="summary-item"><label style="color:{NEEDS_CLR};">Debts Paid Off</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Debt Reduced By</label><div class="write-line-sm"></div></div>
      </div>
      <div class="notes-line"><label>Wins this month:</label><div class="write-line"></div></div>
      <div class="page-footer">{BRAND} &middot; Debt Snowball &middot; {month}</div>
    </div>''')

        # Quarterly check-in after month 3, 6, 9, 12
        if (i + 1) % 3 == 0:
            q = (i + 1) // 3
            q_months = months[i - 2:i + 1]
            pages.append(_quarterly_summary_page(q, q_months, PRIMARY, "Debt Snowball"))

    # Improved celebration page
    pages.append(f'''
    <div class="page text-page celebration">
      <h2 style="color:{NEEDS_CLR};">DEBT FREE!</h2>
      <div class="divider accent" style="background:{NEEDS_CLR};"></div>
      <p class="big-text">You did it. Every rand of debt — gone.</p>
      <div class="goal-grid">
        <div class="goal-item"><label>Date I Became Debt Free</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Total Debt I Paid Off</label><div class="write-line"></div></div>
        <div class="goal-item"><label>How Long It Took</label><div class="write-line"></div></div>
        <div class="goal-item"><label>How I Feel</label><div class="write-line"></div></div>
      </div>
      <p class="prompt" style="margin-top:20px;">What will I do with the money I was putting toward debt?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">My Debt-Free Commitments</p>
        <p style="font-size:13px;">I will save R<span class="line-short"></span> per month (my old debt payments).</p>
        <p style="font-size:13px;margin-top:8px;">My next financial goal: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">I will NEVER go back into debt for: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How proud do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>

      <div class="tip-box" style="border-left-color:{SUCCESS};margin-top:16px;">
        <strong>Next step:</strong> Keep this momentum going. Track again next month. <strong>{BRAND_URL}</strong>
      </div>
      <div class="page-footer">{BRAND} &middot; Congratulations</div>
    </div>''')

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 3: Savings Goal Tracker
# ═══════════════════════════════════════════════════════════════

def generate_savings_goal_html():
    """Savings Goal Tracker."""
    pages = []
    C1, C2 = SG_PRIMARY, SG_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#1a3c5e 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">SAVE</div>
        <h1>Savings<br>Goal<br>Tracker</h1>
        <p class="cover-sub">Set a target. Track your progress. Watch it grow.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">How To Use This Tracker</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C2};">1</span><p>Set your savings goal — emergency fund, holiday, car deposit, anything.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">2</span><p>Break it into monthly and weekly targets.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">3</span><p>Each week, record what you saved. Fill in the progress bar.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">4</span><p>Watch your balance grow. Celebrate milestones along the way.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Pro Tip:</strong> Pay yourself first. Transfer your savings amount on payday, not at the end of the month.
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">My Savings Goals</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="goal-grid">
        <div class="goal-item"><label>Goal Name</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target Amount (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target Date</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Monthly Savings Needed</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Weekly Savings Needed</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Starting Balance</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{C1};">Why This Goal Matters To Me</h3>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
    </div>''')

    # Dashboard
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label>Target Amount (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Monthly Savings Needed (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Target Date</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Starting Balance (R)</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(C1, "Dashboard", targets_html, "Savings Thermometer", 12, "12-Month Savings Streak — tick each month you save"))

    # 12 monthly tracking pages with quarterly summaries
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, month in enumerate(months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Week</th><th>Amount Saved</th><th>Running Total</th><th>% of Goal</th><th>Notes</th>
        </tr></thead>
        <tbody>
          <tr><td>Week 1</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Week 2</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Week 3</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Week 4</td><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>TOTAL</strong></td><td></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label style="color:{NEEDS_CLR};">Month Total Saved</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label style="color:{SAVINGS_CLR};">Total Balance</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Remaining to Goal</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">{BRAND} &middot; Savings Goal &middot; {month}</div>
    </div>''')

        # Quarterly summary
        if (i + 1) % 3 == 0:
            q = (i + 1) // 3
            q_months = months[i - 2:i + 1]
            pages.append(_quarterly_summary_page(q, q_months, C1, "Savings Goal"))

    # Improved goal-reached page
    pages.append(f'''
    <div class="page text-page celebration">
      <h2 style="color:{C2};">GOAL REACHED!</h2>
      <div class="divider accent" style="background:{C2};"></div>
      <p class="big-text" style="color:{C1};">You did it. Every rand saved. Goal achieved.</p>
      <div class="goal-grid">
        <div class="goal-item"><label>Date I Reached My Goal</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Total Amount Saved</label><div class="write-line"></div></div>
        <div class="goal-item"><label>How Long It Took</label><div class="write-line"></div></div>
        <div class="goal-item"><label>What I'm Saving For Next</label><div class="write-line"></div></div>
      </div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">My Savings Commitments</p>
        <p style="font-size:13px;">My saving habit is now R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Next savings goal: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">If I keep this up for a year, I'll have R<span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How proud do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>

      <div class="tip-box" style="border-left-color:{C2};margin-top:16px;">
        <strong>Keep going!</strong> Set your next savings goal. The habit is built — now keep it. <strong>{BRAND_URL}</strong>
      </div>
    </div>''')

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 4: Monthly Expense Log
# ═══════════════════════════════════════════════════════════════

def generate_expense_log_html():
    """Monthly Expense Log."""
    pages = []
    C1, C2 = EL_PRIMARY, EL_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#5b2c6f 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">MONTHLY</div>
        <h1>Expense<br>Log</h1>
        <p class="cover-sub">Write it down. See the totals. Take control.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">How To Use This Log</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">1</span><p>Each day, write down every expense — no matter how small.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">2</span><p>Categorise it: Needs, Wants, or Savings.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">3</span><p>At month end, add up each category.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">4</span><p>Compare to your budget. Adjust next month.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Reality check:</strong> Most people underestimate their spending by 30-40%. Writing it down fixes that.
      </div>
    </div>''')

    # Needs vs Wants reference
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Needs vs Wants</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="two-col">
        <div>
          <h3 class="needs-header" style="padding:6px 10px;border-radius:4px;font-size:14px;margin-bottom:8px;">NEEDS</h3>
          <ul><li>Rent / Bond</li><li>Groceries</li><li>Transport</li><li>Electricity / Water</li><li>Insurance</li><li>Medical Aid</li><li>Phone / Data</li><li>Debt Repayments</li></ul>
        </div>
        <div>
          <h3 class="wants-header" style="padding:6px 10px;border-radius:4px;font-size:14px;margin-bottom:8px;">WANTS</h3>
          <ul><li>Takeaway / Restaurants</li><li>Entertainment</li><li>Clothing</li><li>Subscriptions</li><li>Hobbies</li><li>Shopping</li><li>Coffee / Snacks</li><li>Uber / Bolt</li></ul>
        </div>
      </div>
    </div>''')

    # Dashboard
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label style="color:{NEEDS_CLR};">Monthly Needs Budget (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{WANTS_CLR};">Monthly Wants Budget (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{SAVINGS_CLR};">Monthly Savings Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Total Monthly Income (R)</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(C1, "Dashboard", targets_html, "Annual Spending Progress", 12, "12-Month Tracking Streak — tick each month you log"))

    # 12 monthly expense pages with quarterly summaries
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, month in enumerate(months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month} Expenses</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:12%">Date</th><th style="width:40%">Description</th><th style="width:20%">Category</th><th style="width:15%">Amount (R)</th><th style="width:13%">Running Total</th>
        </tr></thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td><td></td></tr>' for _ in range(12))}
          <tr class="total-row" style="border-top-color:{C1};"><td colspan="3"><strong>TOTAL</strong></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label style="color:{NEEDS_CLR};">Needs Total</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label style="color:{WANTS_CLR};">Wants Total</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label style="color:{SAVINGS_CLR};">Savings Total</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">{BRAND} &middot; Expense Log &middot; {month}</div>
    </div>''')

        # Quarterly summary
        if (i + 1) % 3 == 0:
            q = (i + 1) // 3
            q_months = months[i - 2:i + 1]
            pages.append(_quarterly_summary_page(q, q_months, C1, "Expense Log"))

    # Monthly summary table
    pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">Annual Summary</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Month</th><th>Needs (R)</th><th>Wants (R)</th><th>Savings (R)</th><th>Total (R)</th>
        </tr></thead>
        <tbody>
          {"".join(f'<tr><td>{m}</td><td></td><td></td><td></td><td></td></tr>' for m in months)}
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>YEAR TOTAL</strong></td><td></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
    </div>''')

    # Improved year review
    summary_rows = '''
          <tr><td>Total Needs</td><td></td><td></td><td></td></tr>
          <tr><td>Total Wants</td><td></td><td></td><td></td></tr>
          <tr><td>Total Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Year Total</strong></td><td></td><td></td><td></td></tr>'''
    pages.append(_improved_final_review(C1, C2, "Year in Review", summary_rows, "Expense Log"))

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 5: 50/30/20 Budget Planner
# ═══════════════════════════════════════════════════════════════

def generate_fifty_thirty_twenty_html():
    """50/30/20 Budget Planner — Full Year."""
    pages = []
    C1, C2 = FT_PRIMARY, FT_ACCENT

    # ── COVER ──
    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#0e6655 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">50/30/20</div>
        <h1>Budget<br>Planner</h1>
        <p class="cover-sub">Full Year Planner &middot; Needs. Wants. Savings. Sorted.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
      </div>
    </div>''')

    # ── THE RULE (with flexibility message) ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">The 50/30/20 Rule</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">50%</span><p><strong>Needs</strong> — Rent, groceries, transport, electricity, insurance, medical aid, minimum debt payments.</p></div>
        <div class="step"><span class="step-num" style="background:{WANTS_CLR};">30%</span><p><strong>Wants</strong> — Takeaway, entertainment, clothing, subscriptions, hobbies, anything you could live without.</p></div>
        <div class="step"><span class="step-num" style="background:{SAVINGS_CLR};">20%</span><p><strong>Savings</strong> — Emergency fund, retirement, investments, extra debt payments, sinking funds.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C1};">
        <strong>Important:</strong> If 50/30/20 doesn't fit your life yet, that's okay. Start with 70/20/10 or whatever works. The goal is awareness, not perfection. Adjust each quarter until you get closer.
      </div>
    </div>''')

    # ── BEFORE YOU SPLIT: Find Your Real Income ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Before You Split: Find Your Real Number</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Your 50/30/20 split must be based on after-tax income, not gross salary.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:60%">Income / Deduction</th><th style="width:20%">Example</th><th style="width:20%">Yours (R)</th>
        </tr></thead>
        <tbody>
          <tr><td>Gross Salary</td><td style="color:{LIGHT};">R25,000</td><td></td></tr>
          <tr><td>Less: PAYE Tax</td><td style="color:{WANTS_CLR};">-R3,200</td><td></td></tr>
          <tr><td>Less: UIF</td><td style="color:{WANTS_CLR};">-R178</td><td></td></tr>
          <tr><td>Less: Medical Aid</td><td style="color:{WANTS_CLR};">-R1,800</td><td></td></tr>
          <tr><td>Less: Pension / Provident Fund</td><td style="color:{WANTS_CLR};">-R1,875</td><td></td></tr>
          <tr><td>Other Deductions</td><td style="color:{WANTS_CLR};">-R0</td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Your 50/30/20 Income</strong></td><td style="color:{NEEDS_CLR};font-weight:700;">R17,947</td><td></td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};">
        <strong>Variable income?</strong> Use the average of your last 3 months. Update this page each month if your income changes.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Zinhle's Budget ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Example: Zinhle's R22,000 Budget</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Here's how Zinhle from Joburg splits her R22,000 take-home pay:</p>
      <table class="expense-table">
        <thead><tr style="background:{NEEDS_CLR};color:white;">
          <th colspan="2">NEEDS — 50% = R11,000</th>
        </tr></thead>
        <tbody>
          <tr><td>Rent</td><td>R5,500</td></tr>
          <tr><td>Groceries</td><td>R2,500</td></tr>
          <tr><td>Transport (petrol)</td><td>R1,200</td></tr>
          <tr><td>Electricity &amp; water</td><td>R800</td></tr>
          <tr><td>Phone &amp; data</td><td>R500</td></tr>
          <tr><td>Minimum debt payment</td><td>R500</td></tr>
        </tbody>
      </table>
      <table class="expense-table" style="margin-top:8px;">
        <thead><tr style="background:{WANTS_CLR};color:white;">
          <th colspan="2">WANTS — 30% = R6,600</th>
        </tr></thead>
        <tbody>
          <tr><td>Takeaway &amp; eating out</td><td>R2,000</td></tr>
          <tr><td>Netflix, Showmax, Spotify</td><td>R400</td></tr>
          <tr><td>Clothing</td><td>R1,000</td></tr>
          <tr><td>Entertainment &amp; socials</td><td>R1,500</td></tr>
          <tr><td>Uber / Bolt (non-work)</td><td>R700</td></tr>
          <tr><td>Coffee &amp; snacks</td><td>R1,000</td></tr>
        </tbody>
      </table>
      <table class="expense-table" style="margin-top:8px;">
        <thead><tr style="background:{SAVINGS_CLR};color:white;">
          <th colspan="2">SAVINGS — 20% = R4,400</th>
        </tr></thead>
        <tbody>
          <tr><td>Emergency fund</td><td>R2,000</td></tr>
          <tr><td>Tax-free savings (TFSA)</td><td>R1,500</td></tr>
          <tr><td>Extra debt payment</td><td>R900</td></tr>
        </tbody>
      </table>
    </div>''')

    # ── GREY AREA GUIDE: Need or Want? ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Need or Want? The Grey Area Guide</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">The rule: If you can live without it for 30 days, it's a Want.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:40%">Expense</th><th style="width:20%">Verdict</th><th style="width:40%">Why</th>
        </tr></thead>
        <tbody>
          <tr><td>Rent / Bond</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Shelter</td></tr>
          <tr><td>Basic groceries</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Food to survive</td></tr>
          <tr><td>Woolies sushi</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Premium choice, not survival</td></tr>
          <tr><td>Petrol to work</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Required for income</td></tr>
          <tr><td>Petrol for weekend trips</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Leisure, not essential</td></tr>
          <tr><td>10GB data bundle</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Work &amp; communication</td></tr>
          <tr><td>Unlimited fibre + Netflix</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Premium entertainment</td></tr>
          <tr><td>Medical aid</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Health protection</td></tr>
          <tr><td>Gap cover</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Extra, not essential</td></tr>
          <tr><td>Gym membership</td><td style="color:{WANTS_CLR};font-weight:600;">Want*</td><td>*Need if doctor-prescribed</td></tr>
          <tr><td>Uber to work (no other option)</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Transport to earn income</td></tr>
          <tr><td>Uber for Friday night out</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Leisure transport</td></tr>
          <tr><td>School fees</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Children's education</td></tr>
          <tr><td>Bank fees</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Can't avoid (but shop around)</td></tr>
          <tr><td>Load-shedding generator petrol</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>SA reality</td></tr>
        </tbody>
      </table>
    </div>''')

    # ── MY 50/30/20 SPLIT ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">My 50/30/20 Split</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="goal-grid">
        <div class="goal-item"><label>Monthly Income (After Tax)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>My Target Split</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{NEEDS_CLR};">50% Needs Budget (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{WANTS_CLR};">30% Wants Budget (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{SAVINGS_CLR};">20% Savings Budget (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Daily Needs Budget (÷30)</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{NEEDS_CLR};margin-top:16px;">My Needs (with amounts)</h3>
      <div class="write-line"></div><div class="write-line"></div><div class="write-line"></div><div class="write-line"></div><div class="write-line"></div>
      <h3 style="color:{WANTS_CLR};margin-top:16px;">My Wants (be honest)</h3>
      <div class="write-line"></div><div class="write-line"></div><div class="write-line"></div><div class="write-line"></div>
    </div>''')

    # ── SAVINGS WATERFALL ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Where Does The 20% Go? Savings Waterfall</h2>
      <div class="divider" style="background:{SAVINGS_CLR};"></div>
      <p class="subtitle">Follow this order. Don't skip steps.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{SAVINGS_CLR};">1</span><p><strong>R1,000 mini emergency fund</strong> — Before anything else. Covers a flat tyre or broken phone.</p></div>
        <div class="step"><span class="step-num" style="background:{SAVINGS_CLR};">2</span><p><strong>Kill high-interest debt (&gt;15%)</strong> — Credit cards, store cards, personal loans. These eat your money.</p></div>
        <div class="step"><span class="step-num" style="background:{SAVINGS_CLR};">3</span><p><strong>1 month expenses emergency fund</strong> — Your safety net. Covers job loss, medical emergency.</p></div>
        <div class="step"><span class="step-num" style="background:{SAVINGS_CLR};">4</span><p><strong>Tax-free savings account (TFSA)</strong> — Up to R36,000/year. Tax-free growth. Use EasyEquities, Satrix, or your bank.</p></div>
        <div class="step"><span class="step-num" style="background:{SAVINGS_CLR};">5</span><p><strong>Retirement annuity / extra pension</strong> — Future you will thank present you.</p></div>
      </div>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>My 20% amount (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Currently on step #</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # ── SINKING FUNDS TABLE ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Sinking Funds — Needs That Aren't Monthly</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Some Needs only come once a year. Divide by 12 and save monthly so they don't surprise you.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:35%">Expense</th><th style="width:20%">Annual Cost</th><th style="width:20%">÷12 Monthly</th><th style="width:25%">Where I Save It</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{LIGHT};">Car service &amp; tyres</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{LIGHT};">Insurance excess</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{LIGHT};">School fees / uniforms</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{LIGHT};">Holiday / travel</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{LIGHT};">Gifts (birthdays, Dec)</td><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>TOTAL</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{SAVINGS_CLR};">
        <strong>Tip:</strong> Add your total monthly sinking fund amount to your Needs budget. These are predictable costs, not surprises.
      </div>
    </div>''')

    # ── DASHBOARD ──
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label>Monthly Income (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>My Split (e.g. 50/30/20 or 60/25/15)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{NEEDS_CLR};">Needs Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{WANTS_CLR};">Wants Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{SAVINGS_CLR};">Savings Target (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>This Month Status: On Track / Over / Under</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(C1, "Dashboard", targets_html, "Savings Progress (shade in monthly)", 12, "12-Month Streak — tick each month you stay on target"))

    # ── 12 MONTHLY PAGES ──
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, month in enumerate(months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <div class="goal-grid" style="margin-bottom:8px;">
        <div class="goal-item"><label>Income This Month (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Needs: R<span class="line-short" style="width:60px;"></span> &middot; Wants: R<span class="line-short" style="width:60px;"></span> &middot; Savings: R<span class="line-short" style="width:60px;"></span></label></div>
      </div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:35%">Category</th><th style="width:18%">Budget (R)</th><th style="width:18%">Actual (R)</th><th style="width:14%">Diff</th><th style="width:15%">Notes</th>
        </tr></thead>
        <tbody>
          <tr><td colspan="5" class="needs-header" style="font-weight:700;text-align:center;">NEEDS (50%)</td></tr>
          <tr><td>Rent / Bond</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Groceries</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Transport / Petrol</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Electricity / Water</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Insurance</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Phone / Data</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Debt Payments (min)</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Sinking Funds</td><td></td><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{NEEDS_CLR};"><td><strong>Needs Total</strong></td><td></td><td></td><td></td><td></td></tr>
          <tr><td colspan="5" class="wants-header" style="font-weight:700;text-align:center;">WANTS (30%)</td></tr>
          <tr><td>Takeaway / Eating Out</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Entertainment / Socials</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Subscriptions</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Clothing / Shopping</td><td></td><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{WANTS_CLR};"><td><strong>Wants Total</strong></td><td></td><td></td><td></td><td></td></tr>
          <tr><td colspan="5" class="savings-header" style="font-weight:700;text-align:center;">SAVINGS (20%)</td></tr>
          <tr><td>Emergency Fund</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>TFSA / Investments</td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Extra Debt Payment</td><td></td><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{SAVINGS_CLR};"><td><strong>Savings Total</strong></td><td></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="page-footer">{BRAND} &middot; 50/30/20 &middot; {month}</div>
    </div>''')

        # ── QUARTERLY REVIEW (every 3 months) ──
        if (i + 1) % 3 == 0:
            q = (i + 1) // 3
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Q{q} Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Bucket</th><th>Target %</th><th>Actual %</th><th>Avg Monthly (R)</th><th>Status</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Needs</td><td>50%</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{WANTS_CLR};font-weight:600;">Wants</td><td>30%</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{SAVINGS_CLR};font-weight:600;">Savings</td><td>20%</td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="review-grid" style="margin-top:12px;">
        <div class="review-item"><label>Total Saved This Quarter</label><div class="write-line"></div></div>
        <div class="review-item"><label>Biggest Overspend Category</label><div class="write-line"></div></div>
      </div>
      <div class="action-box">
        <p style="font-weight:600;margin-bottom:6px;">Forced Decisions</p>
        <p style="font-size:13px;">1 category I will cut: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:6px;">Reduce it by: R<span class="line-short" style="width:80px;"></span> per month</p>
        <p style="font-size:13px;margin-top:6px;">New monthly saving from this: R<span class="line-short" style="width:80px;"></span></p>
        <p style="font-size:13px;margin-top:6px;">Next quarter target split: <span class="line-short"></span> / <span class="line-short" style="width:40px;"></span> / <span class="line-short" style="width:40px;"></span></p>
      </div>
      <p class="prompt" style="color:{C1};">What surprised me about my spending this quarter?</p>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; 50/30/20 &middot; Q{q}</div>
    </div>''')

    # ── ANNUAL REVIEW ──
    summary_rows = f'''
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Total Needs</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{WANTS_CLR};font-weight:600;">Total Wants</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{SAVINGS_CLR};font-weight:600;">Total Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Year Total</strong></td><td></td><td></td><td></td></tr>'''
    pages.append(_improved_final_review(C1, C2, "Annual 50/30/20 Review", summary_rows, "50/30/20 Planner"))

    # ── BONUS: "What If" page ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">What If 50/30/20 Doesn't Fit?</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Life isn't one-size-fits-all. Here are alternative splits:</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Situation</th><th>Suggested Split</th><th>Why</th>
        </tr></thead>
        <tbody>
          <tr><td>High debt</td><td style="font-weight:600;">50 / 20 / 30</td><td>30% to debt + savings until debt-free</td></tr>
          <tr><td>Low income</td><td style="font-weight:600;">70 / 20 / 10</td><td>Needs take more — save what you can</td></tr>
          <tr><td>Aggressive saver</td><td style="font-weight:600;">50 / 20 / 30</td><td>Cut wants, accelerate wealth</td></tr>
          <tr><td>Single parent</td><td style="font-weight:600;">60 / 25 / 15</td><td>Kids cost more — be realistic</td></tr>
          <tr><td>New to budgeting</td><td style="font-weight:600;">60 / 30 / 10</td><td>Start easy, tighten over time</td></tr>
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>My realistic split right now</label><div class="write-line"></div></div>
        <div class="goal-item"><label>My goal split by December</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box" style="border-left-color:{C1};">
        <strong>The real rule:</strong> Awareness beats any ratio. If you know where every rand goes, you're already winning.
      </div>
      <div class="page-footer">{BRAND} &middot; {BRAND_URL}</div>
    </div>''')

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 6: 30-Day No-Spend Challenge
# ═══════════════════════════════════════════════════════════════

def generate_no_spend_html():
    """30-Day No-Spend Challenge."""
    pages = []
    C1, C2 = NS_PRIMARY, NS_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#922b21 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">30 DAYS</div>
        <h1>No-Spend<br>Challenge</h1>
        <p class="cover-sub">Zero non-essential spending. Maximum savings.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">The Rules</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">1</span><p><strong>Essentials only</strong> — rent, groceries, transport, bills. Nothing else.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">2</span><p><strong>No takeaway</strong> — cook everything. Meal prep on Sunday.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">3</span><p><strong>No online shopping</strong> — delete Takealot from your home screen.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">4</span><p><strong>Free entertainment</strong> — walks, library, YouTube, braai at home.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">5</span><p><strong>Track every urge</strong> — write down what you wanted to buy and how much it cost.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Average savings:</strong> R3,000-R8,000 in 30 days. Some people save even more.
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">My Starting Point</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="goal-grid">
        <div class="goal-item"><label>Challenge Start Date</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Challenge End Date</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Current Bank Balance</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Savings Goal</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{C1};">What I'll do with the money I save:</h3>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
    </div>''')

    # Dashboard
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label style="color:{C2};">Savings Goal (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Starting Bank Balance (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{C1};">Max Daily Essential Spend (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Reward When Done</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(C2, "Dashboard", targets_html, "Savings Thermometer", 30, "30-Day No-Spend Streak — tick each no-spend day"))

    # 30 daily check-in pages with weekly summaries
    for day in range(1, 31):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header">
        <h2 style="color:{C1};">Day {day}</h2>
        <div class="date-field">Date: <span class="line-short"></span></div>
      </div>
      <div class="goal-grid">
        <div class="goal-item"><label>Did I spend on non-essentials?</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{C2};">Money saved today (R)</label><div class="write-line"></div></div>
      </div>
      <p class="prompt" style="color:{C1};">Urges I resisted today:</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:50%">What I Wanted</th><th style="width:25%">Cost (R)</th><th style="width:25%">Did I Buy It?</th>
        </tr></thead>
        <tbody>
          <tr><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label style="color:{C2};">Running Total Saved</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Days Completed</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label style="color:{C1};">Essential Spend Today</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">{BRAND} &middot; No-Spend Challenge &middot; Day {day}</div>
    </div>''')

        # Weekly summary after Day 7, 14, 21, 28
        if day in (7, 14, 21, 28):
            week_num = day // 7
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C2};">Week {week_num} Summary</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C2};color:white;">
          <th>Metric</th><th>Target</th><th>Actual</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{C2};font-weight:600;">Days Without Non-Essential Spend</td><td>7</td><td></td></tr>
          <tr><td style="color:{C2};font-weight:600;">Total Saved This Week (R)</td><td></td><td></td></tr>
          <tr><td>Essential Spending Total (R)</td><td></td><td></td></tr>
          <tr><td>Urges Resisted</td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C2};"><td><strong>Running Total Saved (Day 1-{day})</strong></td><td></td><td></td></tr>
        </tbody>
      </table>
      <p class="prompt" style="color:{C1};">Hardest moment this week — and how I handled it:</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; No-Spend Challenge &middot; Week {week_num}</div>
    </div>''')

    # Improved results page
    pages.append(f'''
    <div class="page text-page celebration">
      <h2 style="color:{C2};">CHALLENGE COMPLETE!</h2>
      <div class="divider accent" style="background:{C2};"></div>
      <p class="big-text" style="color:{C1};">30 days. You proved you don't need to spend to be happy.</p>
      <div class="goal-grid">
        <div class="goal-item"><label style="color:{C2};">Total Money Saved</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Days Without Spending</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Hardest Day</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Biggest Lesson</label><div class="write-line"></div></div>
      </div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">Post-Challenge Commitments</p>
        <p style="font-size:13px;">Spending habit I'm keeping: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Next month I will: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How in-control do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>

      <div class="tip-box" style="border-left-color:{C2};margin-top:16px;">
        <strong>Keep the momentum!</strong> Get the Budget Tracker to stay on top of your spending. <strong>{BRAND_URL}</strong>
      </div>
      <div class="page-footer">{BRAND} &middot; No-Spend Challenge &middot; Results</div>
    </div>''')

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 7: Couples Budget Planner
# ═══════════════════════════════════════════════════════════════

def generate_couples_html():
    """Couples Budget Planner."""
    pages = []
    C1, C2 = CP_PRIMARY, CP_ACCENT

    SHARED_CLR = NEEDS_CLR    # shared expenses = teal
    INDIV_CLR = WANTS_CLR     # individual = orange

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#6c3483 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">TOGETHER</div>
        <h1>Couples<br>Budget<br>Planner</h1>
        <p class="cover-sub">Budget together. Less arguments. More savings.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">How to Budget as a Couple</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">1</span><p>Schedule a <strong>monthly money date</strong> — set aside 30 minutes together.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">2</span><p>List all income, shared expenses, and individual spending.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">3</span><p>Set <strong>shared goals</strong> — holiday fund, house deposit, emergency fund.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">4</span><p>Each person gets <strong>personal spending money</strong> — no questions asked.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Rule:</strong> No judgement. This is about teamwork, not blame.
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Our Financial Snapshot</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="two-col">
        <div>
          <h3 style="color:{C1};">Partner 1</h3>
          <div class="goal-item"><label>Name</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Monthly Income</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Personal Debts</label><div class="write-line"></div></div>
        </div>
        <div>
          <h3 style="color:{C2};">Partner 2</h3>
          <div class="goal-item"><label>Name</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Monthly Income</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Personal Debts</label><div class="write-line"></div></div>
        </div>
      </div>
      <div class="goal-grid" style="margin-top:20px;">
        <div class="goal-item"><label>Combined Income</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Shared Savings Goal</label><div class="write-line"></div></div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Our Shared Goals</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="goal-grid">
        <div class="goal-item"><label>Goal 1</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target Amount</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Goal 2</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target Amount</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Goal 3</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target Amount</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{C1};">Personal Spending Allowances</h3>
      <div class="goal-grid">
        <div class="goal-item"><label>Partner 1 Monthly Allowance</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Partner 2 Monthly Allowance</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # Dashboard
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label>Combined Monthly Income (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{SHARED_CLR};">Shared Expenses Budget (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{INDIV_CLR};">Total Personal Allowances (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{SAVINGS_CLR};">Joint Savings Target (R)</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(C1, "Dashboard", targets_html, "Joint Savings Progress", 12, "12-Month Budget Streak — tick each month you budget together"))

    # 12 monthly tracking + bi-monthly money date check-ins (enhanced)
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, month in enumerate(months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:30%">Expense</th><th style="width:23%;background:{SHARED_CLR};">Shared (R)</th><th style="width:23%">Partner 1 (R)</th><th style="width:24%">Partner 2 (R)</th>
        </tr></thead>
        <tbody>
          <tr><td>Rent / Bond</td><td></td><td></td><td></td></tr>
          <tr><td>Groceries</td><td></td><td></td><td></td></tr>
          <tr><td>Transport</td><td></td><td></td><td></td></tr>
          <tr><td>Utilities</td><td></td><td></td><td></td></tr>
          <tr><td>Insurance</td><td></td><td></td><td></td></tr>
          <tr><td>Entertainment</td><td></td><td></td><td></td></tr>
          <tr><td>Subscriptions</td><td></td><td></td><td></td></tr>
          <tr><td>Other</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>TOTAL</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label>Total Spent</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label style="color:{SAVINGS_CLR};">Saved Together</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>On Track?</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">{BRAND} &middot; Couples Budget &middot; {month}</div>
    </div>''')

        # Enhanced money date every other month
        if (i + 1) % 2 == 0:
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C2};">Money Date — {month}</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C2};color:white;">
          <th>Check-In</th><th>Partner 1</th><th>Partner 2</th>
        </tr></thead>
        <tbody>
          <tr><td>Felt on track this month?</td><td></td><td></td></tr>
          <tr><td>Biggest expense surprise?</td><td></td><td></td></tr>
          <tr><td>Something I want to save for?</td><td></td><td></td></tr>
        </tbody>
      </table>
      <p class="prompt">What went well this month?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">What do we need to adjust?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">Are we on track with our shared goals?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">One thing we're proud of as a team:</p>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; Money Date &middot; {month}</div>
    </div>''')

    # Improved annual review
    summary_rows = f'''
          <tr><td style="color:{SHARED_CLR};font-weight:600;">Shared Expenses</td><td></td><td></td><td></td></tr>
          <tr><td>Partner 1 Personal</td><td></td><td></td><td></td></tr>
          <tr><td>Partner 2 Personal</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{SAVINGS_CLR};font-weight:600;">Joint Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Year Total</strong></td><td></td><td></td><td></td></tr>'''
    pages.append(_improved_final_review(C1, C2, "Annual Financial Review", summary_rows, "Couples Budget"))

    return pages


# ═══════════════════════════════════════════════════════════════
#  PRODUCT 8: Student Budget Tracker
# ═══════════════════════════════════════════════════════════════

def generate_student_html():
    """Student Budget Tracker."""
    pages = []
    C1, C2 = ST_PRIMARY, ST_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#1f618d 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};color:#1a1a2e;">STUDENT</div>
        <h1>Student<br>Budget<br>Tracker</h1>
        <p class="cover-sub">Make your money last the whole month.</p>
        <div class="cover-brand">{BRAND_URL}</div>
        <div class="cover-compat">GoodNotes &middot; OneNote &middot; Notability &middot; Print</div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">How To Use This Tracker</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">1</span><p>Write down your monthly income — NSFAS, bursary, allowance, part-time job.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">2</span><p>Split it into categories: Rent, Food, Transport, Data, Entertainment.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">3</span><p>Track daily spending — especially meals, transport, and data.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">4</span><p>Check weekly — are you on track or running out?</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Student hack:</strong> Split your monthly money into 4 weekly envelopes. When the week's money is gone, it's gone.
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">My Monthly Allowance</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="goal-grid">
        <div class="goal-item"><label>NSFAS / Bursary</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Allowance from Parents</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Part-Time Job</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Other Income</label><div class="write-line"></div></div>
        <div class="goal-item"><label>TOTAL INCOME</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Weekly Budget</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{C1};">My Budget Split</h3>
      <div class="goal-grid">
        <div class="goal-item"><label style="color:{NEEDS_CLR};">Rent / Res</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{NEEDS_CLR};">Food / Meals</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{NEEDS_CLR};">Transport</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{NEEDS_CLR};">Data / Airtime</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{WANTS_CLR};">Printing / Stationery</label><div class="write-line"></div></div>
        <div class="goal-item"><label style="color:{WANTS_CLR};">Entertainment</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # Dashboard
    targets_html = f'''
        <div class="goal-grid">
          <div class="goal-item"><label>Total Monthly Income (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label>Weekly Budget (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{NEEDS_CLR};">Essentials Budget (R)</label><div class="write-line"></div></div>
          <div class="goal-item"><label style="color:{WANTS_CLR};">Spending Money (R)</label><div class="write-line"></div></div>
        </div>'''
    pages.append(_dashboard_page(C1, "Dashboard", targets_html, "Monthly Budget Progress", 10, "10-Month Academic Streak — tick each month you track"))

    # 10 monthly pages (Feb-Nov academic year) with term-end summaries
    academic_months = ["February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November"]
    term_ends = {4: 1, 7: 2}  # index -> term number (May = end of Term 1, Aug = end of Term 2)

    for i, month in enumerate(academic_months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:28%">Category</th><th style="width:14%">Week 1</th><th style="width:14%">Week 2</th><th style="width:14%">Week 3</th><th style="width:14%">Week 4</th><th style="width:16%">Total</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Food / Meals</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Transport</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Data / Airtime</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Printing</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td style="color:{WANTS_CLR};font-weight:600;">Entertainment</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td style="color:{WANTS_CLR};font-weight:600;">Clothing</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Other</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>TOTAL</strong></td><td></td><td></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label>Budget</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Spent</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Left Over</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">{BRAND} &middot; Student Budget &middot; {month}</div>
    </div>''')

        # Term-end summaries
        if i in term_ends:
            term = term_ends[i]
            term_months = academic_months[max(0, i - 4):i + 1] if term == 1 else academic_months[3:i + 1]
            term_rows = "".join(f'<tr><td>{m}</td><td></td><td></td><td></td></tr>' for m in term_months)
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Term {term} Summary</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Month</th><th>Budget (R)</th><th>Spent (R)</th><th>Left Over (R)</th>
        </tr></thead>
        <tbody>
          {term_rows}
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Term Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <p class="prompt" style="color:{C1};">Did my money last each month this term?</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">Biggest expense category this term:</p>
      <div class="write-line-tall"></div>

      <div class="action-box">
        <p style="font-size:13px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Next term I will: <span class="line-short"></span></p>
      </div>
      <div class="page-footer">{BRAND} &middot; Student Budget &middot; Term {term}</div>
    </div>''')

    # Improved end-of-year review
    summary_rows = f'''
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Food / Meals</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Transport</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Data / Airtime</td><td></td><td></td><td></td></tr>
          <tr><td style="color:{WANTS_CLR};font-weight:600;">Entertainment</td><td></td><td></td><td></td></tr>
          <tr><td>Other</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Year Total</strong></td><td></td><td></td><td></td></tr>'''
    pages.append(_improved_final_review(C1, C2, "End-of-Year Review", summary_rows, "Student Budget"))

    return pages


# ═══════════════════════════════════════════════════════════════
#  HTML WRAPPER + CSS
# ═══════════════════════════════════════════════════════════════

def wrap_html(pages, title):
    """Wrap pages in full HTML document with CSS."""
    all_pages = "\n".join(pages)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title} — {BRAND}</title>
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

/* ── Colour-coded category headers ── */
.needs-header {{ background: {NEEDS_CLR}; color: white; }}
.wants-header {{ background: {WANTS_CLR}; color: white; }}
.savings-header {{ background: {SAVINGS_CLR}; color: white; }}

/* ── Dashboard elements ── */
.dashboard-box {{ border: 2px solid; border-radius: 12px; padding: 16px; }}
.thermometer {{ height: 20px; background: #e5e7eb; border-radius: 10px; overflow: hidden; }}
.thermometer-fill {{ height: 100%; border-radius: 10px; }}
.streak-row {{ display: flex; gap: 6px; flex-wrap: wrap; }}
.streak-box {{
  width: 28px; height: 28px; border: 2px solid; border-radius: 6px;
  display: flex; align-items: center; justify-content: center; font-size: 10px;
}}

/* ── Action box ── */
.action-box {{
  background: #f0fdf4; border: 1px solid #86efac; border-radius: 8px;
  padding: 16px; margin-top: 16px;
}}
</style>
</head>
<body>
{all_pages}
</body>
</html>'''


# ═══════════════════════════════════════════════════════════════
#  PDF RENDERER + MAIN
# ═══════════════════════════════════════════════════════════════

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
    print(f"  {BRAND.upper()} — PRODUCT GENERATOR")
    print("=" * 50)

    products = [
        ("30-day-budget-tracker", "30-Day Budget Tracker", generate_budget_tracker_html),
        ("debt-snowball-tracker", "Debt Snowball Tracker", generate_debt_tracker_html),
        ("savings-goal-tracker", "Savings Goal Tracker", generate_savings_goal_html),
        ("expense-log", "Monthly Expense Log", generate_expense_log_html),
        ("50-30-20-planner", "50/30/20 Budget Planner", generate_fifty_thirty_twenty_html),
        ("no-spend-challenge", "30-Day No-Spend Challenge", generate_no_spend_html),
        ("couples-budget-planner", "Couples Budget Planner", generate_couples_html),
        ("student-budget-tracker", "Student Budget Tracker", generate_student_html),
    ]

    generated = []
    for pid, title, gen in products:
        path = generate_product(pid, title, gen)
        if path:
            generated.append(path)

    # Monthly bundle = 12 copies of budget tracker with month names
    print(f"\n  Generating: Monthly Budget Planner Bundle")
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
