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

    # ── BEFORE YOU START ──
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>Before You Start</h2>
      <div class="divider"></div>
      <p class="subtitle">Most people underestimate their spending by 30-40%. This tracker fixes that.</p>
      <p style="font-size:14px;line-height:1.6;margin-bottom:16px;">The goal is simple: write down <strong>every single rand</strong> you spend for 30 days. Not to judge yourself — just to see the truth. You can't fix what you can't see.</p>
      <h3 style="margin-top:16px;">What Counts as an Expense?</h3>
      <p style="font-size:13px;color:{LIGHT};margin-bottom:12px;">If money left your account or your wallet, it's an expense. That includes:</p>
      <div class="two-col">
        <div>
          <h3 style="font-size:13px;color:{NEEDS_CLR};margin-bottom:6px;">Obvious ones</h3>
          <ul>
            <li>Rent / bond payment</li>
            <li>Groceries at Checkers or PnP</li>
            <li>Petrol / taxi / Uber</li>
            <li>Electricity prepaid</li>
            <li>Medical aid debit order</li>
          </ul>
        </div>
        <div>
          <h3 style="font-size:13px;color:{WANTS_CLR};margin-bottom:6px;">Easy to forget</h3>
          <ul>
            <li>Garage pie and Coke</li>
            <li>Airtime top-up (R10 counts)</li>
            <li>Uber to a friend's place</li>
            <li>Woolies rotisserie chicken</li>
            <li>Parking meter / car guard tip</li>
          </ul>
        </div>
      </div>
      <div class="tip-box">
        <strong>Rule of thumb:</strong> If you spent it, write it down. Even 5 rand. Especially 5 rand — those add up to thousands.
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
        <strong>Pro Tip:</strong> People who track their spending save an average of 2,000 rand more per month than those who don't.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Sipho's Day 3 ──
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>Example: Sipho's Day 3</h2>
      <div class="divider"></div>
      <p class="subtitle">Here's what a filled-in daily page looks like. Sipho earns 18,000 rand per month.</p>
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
          <tr><td style="color:{LIGHT};">Petrol — drive to work</td><td style="color:{LIGHT};">R250</td><td style="color:{NEEDS_CLR};">Need</td><td style="color:{LIGHT};">Transport</td></tr>
          <tr><td style="color:{LIGHT};">Checkers groceries</td><td style="color:{LIGHT};">R380</td><td style="color:{NEEDS_CLR};">Need</td><td style="color:{LIGHT};">Groceries</td></tr>
          <tr><td style="color:{LIGHT};">Garage pie &amp; Coke</td><td style="color:{LIGHT};">R55</td><td style="color:{WANTS_CLR};">Want</td><td style="color:{LIGHT};">Food</td></tr>
          <tr><td style="color:{LIGHT};">Airtime top-up</td><td style="color:{LIGHT};">R30</td><td style="color:{NEEDS_CLR};">Need</td><td style="color:{LIGHT};">Phone</td></tr>
          <tr><td style="color:{LIGHT};">Uber Eats dinner</td><td style="color:{LIGHT};">R145</td><td style="color:{WANTS_CLR};">Want</td><td style="color:{LIGHT};">Takeaway</td></tr>
          <tr><td style="color:{LIGHT};">Netflix subscription</td><td style="color:{LIGHT};">R159</td><td style="color:{WANTS_CLR};">Want</td><td style="color:{LIGHT};">Subscriptions</td></tr>
          <tr class="total-row">
            <td><strong>TOTAL</strong></td>
            <td style="color:{LIGHT};"><strong>R1,019</strong></td>
            <td colspan="2"></td>
          </tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label style="color:{NEEDS_CLR};">Needs Total</label><p style="font-size:13px;color:{LIGHT};">R660</p></div>
        <div class="summary-item"><label style="color:{WANTS_CLR};">Wants Total</label><p style="font-size:13px;color:{LIGHT};">R359</p></div>
        <div class="summary-item"><label>Daily Total</label><p style="font-size:13px;color:{LIGHT};">R1,019</p></div>
        <div class="summary-item"><label style="color:{SAVINGS_CLR};">Running Total</label><p style="font-size:13px;color:{LIGHT};">R2,847</p></div>
      </div>
      <div class="tip-box">
        <strong>Notice:</strong> Sipho spent 359 rand on wants in one day. That's 10,770 rand in a month if it continues. Writing it down makes it real.
      </div>
    </div>''')

    # ── NEED VS WANT QUICK REFERENCE ──
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>Need vs Want — Quick Reference</h2>
      <div class="divider"></div>
      <p class="subtitle">Still not sure? Use this table. If you can survive without it for 30 days, it's a Want.</p>
      <table class="expense-table">
        <thead><tr>
          <th style="width:40%">Expense</th><th style="width:20%">Need or Want?</th><th style="width:40%">Why</th>
        </tr></thead>
        <tbody>
          <tr><td>PnP groceries (basics)</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Food to survive the week</td></tr>
          <tr><td>Woolies ready meals</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Premium choice — PnP basics work</td></tr>
          <tr><td>Taxi to work</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Required to earn income</td></tr>
          <tr><td>Uber to a braai</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Social, not essential</td></tr>
          <tr><td>Electricity prepaid</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Lights, fridge, cooking</td></tr>
          <tr><td>DStv Premium</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Entertainment, not survival</td></tr>
          <tr><td>10GB data bundle</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Work and communication</td></tr>
          <tr><td>Takealot order</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Online shopping = almost always a want</td></tr>
          <tr><td>School fees</td><td style="color:{NEEDS_CLR};font-weight:600;">Need</td><td>Children's education</td></tr>
          <tr><td>Friday night out</td><td style="color:{WANTS_CLR};font-weight:600;">Want</td><td>Fun, but not required</td></tr>
        </tbody>
      </table>
      <div class="tip-box">
        <strong>The honest test:</strong> Ask yourself — "Would I die, lose my job, or get evicted without this?" If no, it's a Want.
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

        # Weekly summary after Day 7, 14, 21, 28 — enhanced with forced decision box
        if day in (7, 14, 21, 28):
            week_num = day // 7
            pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>Week {week_num} Summary</h2>
      <div class="divider"></div>
      <table class="expense-table">
        <thead><tr style="background:{BT_PRIMARY};color:white;">
          <th>Metric</th><th>Budget / Target</th><th>Actual</th><th>Difference</th>
        </tr></thead>
        <tbody>
          <tr><td>Needs Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Wants Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Total Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{BT_PRIMARY};"><td><strong>Running Total (Day 1-{day})</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="action-box">
        <p style="font-weight:600;margin-bottom:6px;">Forced Decision</p>
        <p style="font-size:13px;">One Want I will cut next week: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:6px;">That saves me: R<span class="line-short" style="width:80px;"></span></p>
        <p style="font-size:13px;margin-top:6px;">Am I on track? (circle one): YES / NO / CLOSE</p>
      </div>
      <p class="prompt" style="color:{BT_PRIMARY};">What surprised me about my spending this week?</p>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; Budget Tracker &middot; Week {week_num}</div>
    </div>''')

    # Improved 30-day review with action box
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>30-Day Review</h2>
      <div class="divider"></div>
      <table class="expense-table">
        <thead><tr style="background:{BT_PRIMARY};color:white;">
          <th>Category</th><th>Budget / Target</th><th>Actual / Achieved</th><th>Difference</th>
        </tr></thead>
        <tbody>
          <tr><td>Needs Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Wants Spending</td><td></td><td></td><td></td></tr>
          <tr><td>Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>

      <h3 style="color:{BT_PRIMARY};margin-top:16px;">Top 3 Spending Categories</h3>
      <div class="write-line"></div>
      <div class="write-line"></div>
      <div class="write-line"></div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">Action Commitments</p>
        <p style="font-size:13px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Total monthly saving from these 3 cuts: R<span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">That's R<span class="line-short" style="width:80px;"></span> per year.</p>
        <p style="font-size:13px;margin-top:8px;">How in-control do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>
      <div class="page-footer">{BRAND} &middot; Budget Tracker &middot; {BRAND_URL}</div>
    </div>''')

    # ── WHAT NOW? ──
    pages.append(f'''
    <div class="page text-page bt-theme">
      <h2>What Now? Your Next Steps</h2>
      <div class="divider"></div>
      <p class="subtitle">You tracked for 30 days. That alone puts you ahead of most people. Here's what to do next.</p>
      <div class="instructions">
        <div class="step"><span class="step-num">1</span><p><strong>Look at your top 3 Want categories.</strong> Can you cut just one by 50%? That's real money back in your pocket.</p></div>
        <div class="step"><span class="step-num">2</span><p><strong>Set a savings target.</strong> Even 500 rand per month is 6,000 rand per year. Start somewhere.</p></div>
        <div class="step"><span class="step-num">3</span><p><strong>Track again next month.</strong> Awareness fades fast. The second month is easier because you already know your patterns.</p></div>
        <div class="step"><span class="step-num">4</span><p><strong>Automate what you can.</strong> Set up a debit order to move savings on payday — before you can spend it.</p></div>
        <div class="step"><span class="step-num">5</span><p><strong>Tell someone.</strong> Accountability makes it stick. Share your goals with a friend or partner.</p></div>
      </div>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>My monthly savings target going forward</label><div class="write-line"></div></div>
        <div class="goal-item"><label>The one habit I'm keeping from this challenge</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box">
        <strong>Remember:</strong> You don't need to be perfect. You just need to know where your rands go. That's the whole game.
      </div>
      <div class="page-footer">{BRAND} &middot; {BRAND_URL}</div>
    </div>''')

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

    # ── BEFORE YOU START: Know Your Debts ──
    pages.append(f'''
    <div class="page text-page">
      <h2>Before You Start: Know Your Debts</h2>
      <div class="divider"></div>
      <p class="subtitle">You can't fight what you can't see. First step: find every single debt you owe.</p>
      <p style="font-size:14px;line-height:1.6;margin-bottom:16px;">Most people have more debts than they think. Check all of these:</p>
      <div class="two-col">
        <div>
          <h3 style="font-size:13px;color:{WANTS_CLR};margin-bottom:6px;">Common Debts</h3>
          <ul>
            <li>Credit cards (Nedbank, FNB, etc.)</li>
            <li>Store cards (Edgars, Mr Price, Woolies)</li>
            <li>Personal loans (bank or micro-lender)</li>
            <li>Car finance / vehicle loan</li>
            <li>Home loan / bond</li>
          </ul>
        </div>
        <div>
          <h3 style="font-size:13px;color:{WANTS_CLR};margin-bottom:6px;">Easy to Forget</h3>
          <ul>
            <li>Buy Now Pay Later (Payflex, Float)</li>
            <li>Phone contract (outstanding device cost)</li>
            <li>Money owed to family / friends</li>
            <li>Gym contract you can't cancel</li>
            <li>Layby balances</li>
          </ul>
        </div>
      </div>
      <div class="tip-box">
        <strong>How to find them all:</strong> Pull your credit report for free at <strong>mycreditcheck.co.za</strong>. It shows every account open in your name. Do it today.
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

    # ── WHICH DEBTS TO ATTACK FIRST ──
    pages.append(f'''
    <div class="page text-page">
      <h2>Which Debts to Attack First</h2>
      <div class="divider"></div>
      <p class="subtitle">Two methods. Both work. Pick the one that fits you.</p>
      <table class="expense-table">
        <thead><tr>
          <th style="width:25%">Method</th><th style="width:35%">How It Works</th><th style="width:40%">Best For</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;color:{NEEDS_CLR};">Snowball</td><td>Smallest balance first, regardless of interest rate</td><td>People who need quick wins and motivation. Most people.</td></tr>
          <tr><td style="font-weight:600;color:{WANTS_CLR};">Avalanche</td><td>Highest interest rate first, regardless of balance</td><td>People who are disciplined and want to save the most on interest.</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="margin-top:16px;">
        <strong>Our recommendation:</strong> Use the Snowball. Mathematically the Avalanche saves a bit more, but the Snowball keeps you going. The best plan is the one you stick to.
      </div>
      <h3 style="margin-top:16px;">My Method (circle one): SNOWBALL / AVALANCHE</h3>
      <p class="prompt">Why I chose this method:</p>
      <div class="write-line-tall"></div>
    </div>''')

    # ── SA DEBT REALITY CHECK ──
    pages.append(f'''
    <div class="page text-page">
      <h2>SA Debt Reality Check</h2>
      <div class="divider"></div>
      <p class="subtitle">You're not alone. Here's where South Africa stands.</p>
      <table class="expense-table">
        <thead><tr>
          <th style="width:60%">Stat</th><th style="width:40%">Reality</th>
        </tr></thead>
        <tbody>
          <tr><td>Average SA household debt-to-income ratio</td><td style="font-weight:600;color:{WANTS_CLR};">63%</td></tr>
          <tr><td>South Africans with impaired credit records</td><td style="font-weight:600;color:{WANTS_CLR};">Over 40%</td></tr>
          <tr><td>Average store card interest rate</td><td style="font-weight:600;color:{WANTS_CLR};">21-24% per year</td></tr>
          <tr><td>Average credit card interest rate</td><td style="font-weight:600;color:{WANTS_CLR};">18-22% per year</td></tr>
          <tr><td>If you pay only the minimum on a 10,000 rand credit card at 21%</td><td style="font-weight:600;color:{WANTS_CLR};">Takes 7+ years to pay off</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};">
        <strong>The store card trap:</strong> They offer 10% off your first purchase — then charge 21% interest on everything after. That "discount" costs you thousands. Cut the card up when your balance hits zero.
      </div>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};margin-top:12px;">
        <strong>The minimum payment trap:</strong> Paying only the minimum on a credit card means 80-90% of your payment goes to interest. You barely touch the actual debt. Always pay more than the minimum.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Naledi's Debt Snowball ──
    pages.append(f'''
    <div class="page text-page">
      <h2>Example: Naledi's Debt Snowball</h2>
      <div class="divider"></div>
      <p class="subtitle">Naledi earns 20,000 rand per month. She has 4 debts totalling 67,000 rand. Here's her order:</p>
      <table class="expense-table">
        <thead><tr>
          <th>Order</th><th>Debt</th><th>Balance</th><th>Min Payment</th><th>Interest</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{NEEDS_CLR};font-weight:700;">1st</td><td style="color:{LIGHT};">Mr Price store card</td><td style="color:{LIGHT};">R2,000</td><td style="color:{LIGHT};">R150</td><td style="color:{LIGHT};">22%</td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:700;">2nd</td><td style="color:{LIGHT};">Vodacom phone contract</td><td style="color:{LIGHT};">R5,000</td><td style="color:{LIGHT};">R350</td><td style="color:{LIGHT};">0%</td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:700;">3rd</td><td style="color:{LIGHT};">FNB credit card</td><td style="color:{LIGHT};">R15,000</td><td style="color:{LIGHT};">R600</td><td style="color:{LIGHT};">20%</td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:700;">4th</td><td style="color:{LIGHT};">Personal loan</td><td style="color:{LIGHT};">R45,000</td><td style="color:{LIGHT};">R1,200</td><td style="color:{LIGHT};">16%</td></tr>
          <tr class="total-row"><td></td><td><strong>Total</strong></td><td><strong>R67,000</strong></td><td><strong>R2,300</strong></td><td></td></tr>
        </tbody>
      </table>
      <p style="font-size:13px;line-height:1.6;margin-top:12px;color:{LIGHT};">Naledi puts 3,000 rand per month toward debt. She pays minimums on debts 2-4 (1,550 rand) and throws the remaining 1,450 rand at the Mr Price card. It's gone in 2 months. Then she attacks the phone contract with 1,600 rand per month. Gone in 3 months. The snowball gets bigger each time.</p>
      <div class="tip-box">
        <strong>Key insight:</strong> Naledi's total payment stays at 3,000 rand per month. But as each debt dies, the amount hitting the next debt grows. By debt #4, she's paying 3,000 rand per month on it — not just 1,200 rand.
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
            pages.append(f'''
    <div class="page text-page">
      <h2>Q{q} Review</h2>
      <div class="divider"></div>
      <table class="expense-table">
        <thead><tr>
          <th>Month</th><th>Budget / Target</th><th>Actual</th><th>Difference</th>
        </tr></thead>
        <tbody>
          {"".join(f'<tr><td>{m}</td><td></td><td></td><td></td></tr>' for m in q_months)}
          <tr class="total-row"><td><strong>Quarter Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="action-box">
        <p style="font-weight:600;margin-bottom:6px;">Debts killed this quarter: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:6px;">Total debt remaining: R<span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:6px;">Months until debt-free (estimate): <span class="line-short" style="width:60px;"></span></p>
      </div>
      <p class="prompt">What will I do differently next quarter?</p>
      <div class="write-line-tall"></div>
      <div class="page-footer">{BRAND} &middot; Debt Snowball &middot; Q{q}</div>
    </div>''')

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

      <h3 style="margin-top:16px;">What I'll Do With My Old Debt Payments</h3>
      <p class="subtitle">You were already paying this money each month. Now it's yours. Don't waste it.</p>
      <div class="goal-grid">
        <div class="goal-item"><label>My old monthly debt payments total</label><div class="write-line"></div></div>
        <div class="goal-item"><label>I'll now put this toward</label><div class="write-line"></div></div>
      </div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">My Debt-Free Commitments</p>
        <p style="font-size:13px;">I will save R<span class="line-short"></span> per month (my old debt payments).</p>
        <p style="font-size:13px;margin-top:8px;">My next financial goal: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">I will NEVER go back into debt for: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How proud do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>
      <div class="page-footer">{BRAND} &middot; Congratulations &middot; {BRAND_URL}</div>
    </div>''')

    # ── LIFE AFTER DEBT ──
    pages.append(f'''
    <div class="page text-page">
      <h2>Life After Debt</h2>
      <div class="divider"></div>
      <p class="subtitle">You're free. Now stay free. Here's what to do next.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">1</span><p><strong>Build an emergency fund.</strong> Save 3-6 months of expenses. This stops you from ever needing debt again. Start with 1 month.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">2</span><p><strong>Start investing.</strong> Open a Tax-Free Savings Account (TFSA) — up to 36,000 rand per year, tax-free growth. Use EasyEquities, Satrix, or your bank.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">3</span><p><strong>Cut up the store cards.</strong> Close the accounts. You don't need them. They're designed to pull you back in.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">4</span><p><strong>Keep the habit.</strong> You learned to put money toward debt each month. Now put the same amount toward your future.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">5</span><p><strong>Don't reward yourself with new debt.</strong> "I deserve a new car" after paying off a car loan is the #1 way people end up right back here.</p></div>
      </div>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>My emergency fund target</label><div class="write-line"></div></div>
        <div class="goal-item"><label>My investing start date</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Store cards I will close</label><div class="write-line"></div></div>
        <div class="goal-item"><label>My 1-year financial goal</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box" style="border-left-color:{NEEDS_CLR};">
        <strong>The golden rule:</strong> If you can't pay cash for it, you can't afford it. The only exception: a home loan.
      </div>
      <div class="page-footer">{BRAND} &middot; {BRAND_URL}</div>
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

    # ── BEFORE YOU START: Pick Your Goal ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Before You Start: Pick Your Goal</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">What are you saving for? Your goal determines your timeline and strategy.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:25%">Goal Type</th><th style="width:25%">Typical Amount</th><th style="width:25%">Timeline</th><th style="width:25%">Priority</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;">Emergency fund</td><td>3-6 months expenses</td><td>6-18 months</td><td style="color:{WANTS_CLR};font-weight:600;">Do this first</td></tr>
          <tr><td style="font-weight:600;">Holiday</td><td>R5,000-R30,000</td><td>3-12 months</td><td>After emergency fund</td></tr>
          <tr><td style="font-weight:600;">Car deposit</td><td>R30,000-R80,000</td><td>12-24 months</td><td>After emergency fund</td></tr>
          <tr><td style="font-weight:600;">House deposit</td><td>R50,000-R200,000</td><td>2-5 years</td><td>Long-term goal</td></tr>
          <tr><td style="font-weight:600;">Wedding</td><td>R50,000-R150,000</td><td>12-24 months</td><td>Plan well ahead</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};">
        <strong>Rule #1:</strong> Always build an emergency fund first. Even 5,000 rand stops you from going into debt when life surprises you. Everything else comes second.
      </div>
    </div>''')

    # How to use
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
        <strong>Pro Tip:</strong> Pay yourself first. Transfer your savings amount on payday, not at the end of the month. If you wait until month-end, there's never anything left.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Thabo's Car Deposit ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Example: Thabo Saves 50,000 Rand for a Car Deposit</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Thabo earns 22,000 rand per month. He wants a car deposit in 18 months.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:50%">The Maths</th><th style="width:50%">Thabo's Numbers</th>
        </tr></thead>
        <tbody>
          <tr><td>Goal amount</td><td style="color:{LIGHT};">R50,000</td></tr>
          <tr><td>Timeline</td><td style="color:{LIGHT};">18 months</td></tr>
          <tr><td>Monthly savings needed (50,000 / 18)</td><td style="color:{LIGHT};font-weight:600;">R2,778 per month</td></tr>
          <tr><td>Weekly savings needed (2,778 / 4)</td><td style="color:{LIGHT};font-weight:600;">R695 per week</td></tr>
          <tr><td>That's % of his income</td><td style="color:{LIGHT};">12.6%</td></tr>
        </tbody>
      </table>
      <p style="font-size:13px;line-height:1.6;margin-top:12px;color:{LIGHT};">Thabo sets up an automatic transfer of 2,778 rand on the 1st of every month — the day after payday. He put it in a TymeBank GoalSave account earning 9% interest. After 18 months he has more than 50,000 rand because of the interest earned.</p>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>The secret:</strong> Thabo doesn't wait until month-end to save "what's left." He transfers on payday and lives on what remains. Pay yourself first — always.
      </div>
    </div>''')

    # ── THE PAY YOURSELF FIRST RULE ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">The Pay Yourself First Rule</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">This one rule will change your finances more than any budget spreadsheet.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C2};">1</span><p><strong>Know your payday.</strong> That's the most important date of the month.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">2</span><p><strong>Set up an automatic transfer</strong> for the day after payday. Move your savings amount to a separate account before you touch anything.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">3</span><p><strong>Live on what's left.</strong> Not the other way around. If you save last, you'll save nothing.</p></div>
      </div>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>My payday</label><div class="write-line"></div></div>
        <div class="goal-item"><label>My auto-transfer date</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Amount I transfer (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Transfer to (account)</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box" style="border-left-color:{SAVINGS_CLR};">
        <strong>If you earn variable income:</strong> Transfer a fixed minimum on payday. In good months, transfer extra manually. The fixed minimum builds the habit.
      </div>
    </div>''')

    # ── WHERE TO KEEP YOUR SAVINGS ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Where To Keep Your Savings</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Don't leave your savings in your main account. You'll spend it. Here are SA-specific options:</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:28%">Option</th><th style="width:18%">Interest</th><th style="width:28%">Best For</th><th style="width:26%">Access</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;">TymeBank GoalSave</td><td style="color:{NEEDS_CLR};">~9%</td><td>Short-term goals</td><td>Instant, but separate</td></tr>
          <tr><td style="font-weight:600;">Capitec Savings</td><td style="color:{NEEDS_CLR};">~7%</td><td>Emergency fund</td><td>Instant</td></tr>
          <tr><td style="font-weight:600;">Money Market Fund</td><td style="color:{NEEDS_CLR};">~8-9%</td><td>3-12 month goals</td><td>1-3 business days</td></tr>
          <tr><td style="font-weight:600;">Tax-Free Savings (TFSA)</td><td style="color:{NEEDS_CLR};">~10-12%</td><td>Long-term (5+ years)</td><td>Can withdraw, but wastes your annual limit</td></tr>
          <tr><td style="font-weight:600;">Notice deposit (32 day)</td><td style="color:{NEEDS_CLR};">~8%</td><td>Known future expense</td><td>32 days notice</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Key rule:</strong> The harder it is to access, the less likely you are to spend it. For goals over 6 months away, make it slightly inconvenient to withdraw.
      </div>
    </div>''')

    # My Savings Goals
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
        <div class="goal-item"><label>Where I'm Saving It</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Auto-Transfer Date</label><div class="write-line"></div></div>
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

        # Quarterly summary with "Am I on track?" forced answer
        if (i + 1) % 3 == 0:
            q = (i + 1) // 3
            q_months = months[i - 2:i + 1]
            pct = q * 25
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Q{q} Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Month</th><th>Target (R)</th><th>Actual (R)</th><th>Difference</th>
        </tr></thead>
        <tbody>
          {"".join(f'<tr><td>{m}</td><td></td><td></td><td></td></tr>' for m in q_months)}
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Quarter Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:12px;">
        <div class="goal-item"><label>Total saved so far (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>% of goal reached</label><div class="write-line"></div></div>
      </div>
      <div class="action-box">
        <p style="font-weight:600;margin-bottom:6px;">Am I on track? (circle one): YES / NO / CLOSE</p>
        <p style="font-size:13px;margin-top:6px;">If behind, I need to save an extra R<span class="line-short" style="width:80px;"></span> per month to catch up.</p>
        <p style="font-size:13px;margin-top:6px;">One thing I can cut to find that money: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:6px;">By Q{q} I should be at roughly {pct}% — am I close?</p>
      </div>
      <div class="page-footer">{BRAND} &middot; Savings Goal &middot; Q{q}</div>
    </div>''')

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
        <div class="goal-item"><label>Interest Earned Along the Way</label><div class="write-line"></div></div>
      </div>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">My Savings Commitments</p>
        <p style="font-size:13px;">My saving habit is now R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">If I keep this up for a year, I'll have R<span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How proud do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>
      <div class="page-footer">{BRAND} &middot; Congratulations &middot; {BRAND_URL}</div>
    </div>''')

    # ── WHAT'S NEXT? ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">What's Next? Set Your Next Goal</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">You proved you can save. The habit is built. Now aim higher.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C2};">1</span><p><strong>Don't stop saving.</strong> Your auto-transfer is already set up. Keep it running and redirect to a new goal.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">2</span><p><strong>Increase by 10%.</strong> If you saved 2,000 rand per month, try 2,200 rand. Small increases compound massively.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">3</span><p><strong>Consider investing.</strong> If your next goal is 3+ years away, a TFSA with an index fund will grow faster than a savings account.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">4</span><p><strong>Write it down now.</strong> Goals you write down are 42% more likely to happen than goals you keep in your head.</p></div>
      </div>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>My next goal</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target amount (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Target date</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Monthly savings needed (R)</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Remember:</strong> You already did the hardest part — starting. Everything from here is momentum.
      </div>
      <div class="page-footer">{BRAND} &middot; {BRAND_URL}</div>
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

    # ── BEFORE YOU START ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Before You Start</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">An expense log is different from a budget tracker. Here's how:</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:30%"></th><th style="width:35%">Budget Tracker</th><th style="width:35%">Expense Log</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;">Purpose</td><td>Daily tracking for 30 days</td><td>Monthly totals for the whole year</td></tr>
          <tr><td style="font-weight:600;">Detail level</td><td>Every single transaction</td><td>Summarised by category per month</td></tr>
          <tr><td style="font-weight:600;">Best for</td><td>Building awareness</td><td>Spotting patterns over 12 months</td></tr>
          <tr><td style="font-weight:600;">Time needed</td><td>5 minutes per day</td><td>30 minutes per month</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Use this log if:</strong> You want a bird's eye view of your year. You'll see seasonal patterns, creeping expenses, and where your money actually goes across 12 months.
      </div>
    </div>''')

    # How to use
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

    # ── WORKED EXAMPLE: Zandi's March Expenses ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Example: Zandi's March Expenses</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Zandi earns 28,000 rand per month. Here's her March expense log:</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:12%">Date</th><th style="width:40%">Description</th><th style="width:20%">Category</th><th style="width:15%">Amount (R)</th><th style="width:13%">Running Total</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{LIGHT};">1 Mar</td><td style="color:{LIGHT};">Rent</td><td style="color:{NEEDS_CLR};">Needs</td><td style="color:{LIGHT};">R8,500</td><td style="color:{LIGHT};">R8,500</td></tr>
          <tr><td style="color:{LIGHT};">1 Mar</td><td style="color:{LIGHT};">Car insurance debit order</td><td style="color:{NEEDS_CLR};">Needs</td><td style="color:{LIGHT};">R850</td><td style="color:{LIGHT};">R9,350</td></tr>
          <tr><td style="color:{LIGHT};">3 Mar</td><td style="color:{LIGHT};">Checkers groceries</td><td style="color:{NEEDS_CLR};">Needs</td><td style="color:{LIGHT};">R1,800</td><td style="color:{LIGHT};">R11,150</td></tr>
          <tr><td style="color:{LIGHT};">5 Mar</td><td style="color:{LIGHT};">Uber Eats x2</td><td style="color:{WANTS_CLR};">Wants</td><td style="color:{LIGHT};">R290</td><td style="color:{LIGHT};">R11,440</td></tr>
          <tr><td style="color:{LIGHT};">8 Mar</td><td style="color:{LIGHT};">Petrol</td><td style="color:{NEEDS_CLR};">Needs</td><td style="color:{LIGHT};">R650</td><td style="color:{LIGHT};">R12,090</td></tr>
          <tr><td style="color:{LIGHT};">12 Mar</td><td style="color:{LIGHT};">Netflix + Spotify</td><td style="color:{WANTS_CLR};">Wants</td><td style="color:{LIGHT};">R309</td><td style="color:{LIGHT};">R12,399</td></tr>
          <tr><td style="color:{LIGHT};">15 Mar</td><td style="color:{LIGHT};">Birthday gift</td><td style="color:{WANTS_CLR};">Wants</td><td style="color:{LIGHT};">R500</td><td style="color:{LIGHT};">R12,899</td></tr>
          <tr><td style="color:{LIGHT};">...</td><td style="color:{LIGHT};">... (continues for the month)</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td colspan="3"><strong>MARCH TOTAL</strong></td><td style="color:{LIGHT};"><strong>R24,200</strong></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label style="color:{NEEDS_CLR};">Needs Total</label><p style="font-size:12px;color:{LIGHT};">R16,800</p></div>
        <div class="summary-item"><label style="color:{WANTS_CLR};">Wants Total</label><p style="font-size:12px;color:{LIGHT};">R4,900</p></div>
        <div class="summary-item"><label style="color:{SAVINGS_CLR};">Savings Total</label><p style="font-size:12px;color:{LIGHT};">R2,500</p></div>
      </div>
    </div>''')

    # ── SA HIDDEN EXPENSES GUIDE ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">SA Hidden Expenses — Don't Forget These</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">These expenses are easy to forget because they don't happen every month. But they add up fast.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:35%">Hidden Expense</th><th style="width:25%">Typical Cost</th><th style="width:40%">When It Hits</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;">Bank fees</td><td>R100-R300/month</td><td>Every month — check your statement</td></tr>
          <tr><td style="font-weight:600;">Insurance excess</td><td>R1,000-R5,000</td><td>When you claim — always unexpected</td></tr>
          <tr><td style="font-weight:600;">Annual subscriptions</td><td>R500-R2,000</td><td>Once a year — easy to forget</td></tr>
          <tr><td style="font-weight:600;">School fees &amp; extras</td><td>R500-R5,000</td><td>Term start, plus random extras</td></tr>
          <tr><td style="font-weight:600;">Car service &amp; tyres</td><td>R3,000-R8,000</td><td>Every 6-12 months</td></tr>
          <tr><td style="font-weight:600;">Medical co-payments</td><td>R200-R2,000</td><td>Any doctor/dentist visit</td></tr>
          <tr><td style="font-weight:600;">Licence renewals</td><td>R250-R500</td><td>Annual — car and driver's</td></tr>
          <tr><td style="font-weight:600;">December spending spike</td><td>R3,000-R15,000</td><td>Gifts, travel, socialising</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};">
        <strong>Pro tip:</strong> Add up all your annual hidden costs, divide by 12, and save that amount monthly. No more surprises.
      </div>
    </div>''')

    # ── CATEGORY CHEAT SHEET ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Category Cheat Sheet</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Not sure where to log something? Use this reference.</p>
      <div class="two-col">
        <div>
          <h3 class="needs-header" style="padding:6px 10px;border-radius:4px;font-size:14px;margin-bottom:8px;">NEEDS</h3>
          <ul><li>Rent / Bond</li><li>Groceries (PnP, Checkers basics)</li><li>Transport (petrol, taxi, Uber to work)</li><li>Electricity / Water / Rates</li><li>Insurance (car, home, life)</li><li>Medical Aid</li><li>Phone / Data (basic plan)</li><li>Debt Repayments (min)</li><li>School Fees</li><li>Bank Fees</li></ul>
        </div>
        <div>
          <h3 class="wants-header" style="padding:6px 10px;border-radius:4px;font-size:14px;margin-bottom:8px;">WANTS</h3>
          <ul><li>Takeaway (Uber Eats, Nando's)</li><li>Entertainment (movies, events)</li><li>Clothing &amp; Shopping</li><li>Subscriptions (Netflix, Showmax)</li><li>Woolies premium groceries</li><li>Coffee &amp; Snacks</li><li>Uber / Bolt (social trips)</li><li>Gifts &amp; Donations</li><li>Hobbies &amp; Sport</li><li>Alcohol &amp; Going Out</li></ul>
        </div>
      </div>
      <div class="savings-box" style="background:{SAVINGS_CLR};color:white;">
        <h3 style="color:white;">SAVINGS</h3>
        <p style="color:rgba(255,255,255,0.85);">Emergency fund &middot; TFSA &middot; Investments &middot; Extra debt payments &middot; Sinking funds</p>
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

    # Improved year review with Top 5 ranking
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Year in Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Category</th><th>Budget / Target</th><th>Actual / Achieved</th><th>Difference</th>
        </tr></thead>
        <tbody>
          <tr><td>Total Needs</td><td></td><td></td><td></td></tr>
          <tr><td>Total Wants</td><td></td><td></td><td></td></tr>
          <tr><td>Total Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row"><td><strong>Year Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>

      <h3 style="color:{C1};margin-top:16px;">Top 5 Spending Categories — Ranked</h3>
      <p class="subtitle">Look at your 12 months of data. What did you spend the most on?</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:10%">#</th><th style="width:45%">Category</th><th style="width:25%">Annual Total (R)</th><th style="width:20%">% of Total</th>
        </tr></thead>
        <tbody>
          <tr><td>1</td><td></td><td></td><td></td></tr>
          <tr><td>2</td><td></td><td></td><td></td></tr>
          <tr><td>3</td><td></td><td></td><td></td></tr>
          <tr><td>4</td><td></td><td></td><td></td></tr>
          <tr><td>5</td><td></td><td></td><td></td></tr>
        </tbody>
      </table>

      <div class="action-box">
        <p style="font-weight:600;margin-bottom:8px;">Action Commitments</p>
        <p style="font-size:13px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Next month I will: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">How in-control do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>
      <div class="page-footer">{BRAND} &middot; Expense Log &middot; {BRAND_URL}</div>
    </div>''')

    # ── PATTERNS I FOUND ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Patterns I Found</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">After 12 months of data, you can see what your bank statement never told you. Answer honestly.</p>
      <p class="prompt" style="color:{C1};">My most expensive month was <span class="line-short"></span>. Why?</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">My cheapest month was <span class="line-short"></span>. What was different?</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">My biggest recurring Want expense is <span class="line-short"></span> at R<span class="line-short" style="width:80px;"></span> per month.</p>
      <p class="prompt" style="color:{C1};">Expenses that crept up over the year:</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">Expenses I didn't expect at the start of the year:</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">One pattern I want to break next year:</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">One pattern I want to keep:</p>
      <div class="write-line-tall"></div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>The goal of logging:</strong> You don't need a perfect budget. You need to see the truth. Patterns are more powerful than plans.
      </div>
      <div class="page-footer">{BRAND} &middot; {BRAND_URL}</div>
    </div>''')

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

    # ── THE RULES — enhanced with "what counts as essential?" ──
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
      <h3 style="color:{C1};margin-top:16px;">What Counts as Essential?</h3>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:40%">Essential (OK to spend)</th><th style="width:40%">NOT Essential (don't spend)</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{NEEDS_CLR};">Rent / bond / utilities</td><td style="color:{WANTS_CLR};">Takeaway / Uber Eats</td></tr>
          <tr><td style="color:{NEEDS_CLR};">Basic groceries</td><td style="color:{WANTS_CLR};">Woolies sushi</td></tr>
          <tr><td style="color:{NEEDS_CLR};">Transport to work</td><td style="color:{WANTS_CLR};">Uber to a friend's place</td></tr>
          <tr><td style="color:{NEEDS_CLR};">Medicine / doctor</td><td style="color:{WANTS_CLR};">Coffee from a cafe</td></tr>
          <tr><td style="color:{NEEDS_CLR};">Debt minimum payments</td><td style="color:{WANTS_CLR};">Clothing / shoes</td></tr>
          <tr><td style="color:{NEEDS_CLR};">Pet food</td><td style="color:{WANTS_CLR};">Alcohol / going out</td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Average savings:</strong> 3,000 to 8,000 rand in 30 days. Some people save even more.
      </div>
    </div>''')

    # ── SURVIVAL KIT ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Survival Kit — Free Alternatives</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">You don't need to spend money to enjoy life. Here's your no-spend survival guide.</p>
      <div class="two-col">
        <div>
          <h3 style="font-size:13px;color:{C2};margin-bottom:6px;">Free Entertainment</h3>
          <ul>
            <li>Braai at home with friends (BYOB)</li>
            <li>Hiking — SA has world-class trails</li>
            <li>Public library — free books, WiFi</li>
            <li>YouTube / free streaming</li>
            <li>Board games / card games</li>
            <li>Exercise — run, walk, home workout</li>
            <li>Visit free museums (first Sat = free)</li>
          </ul>
        </div>
        <div>
          <h3 style="font-size:13px;color:{C2};margin-bottom:6px;">Cheap Meal Ideas</h3>
          <ul>
            <li>Batch cook rice + chicken + veg</li>
            <li>Beans, lentils, eggs (protein cheap)</li>
            <li>Sunday meal prep (5 lunches)</li>
            <li>Frozen veg instead of fresh (cheaper)</li>
            <li>Oats for breakfast (under 3 rand)</li>
            <li>Flask coffee instead of cafe</li>
            <li>Pack lunch every single day</li>
          </ul>
        </div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Mindset shift:</strong> This challenge isn't about suffering. It's about discovering that you already have enough. Most spending is habit, not need.
      </div>
    </div>''')

    # ── THE URGE LOG EXPLAINED ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">The Urge Log — Why It Matters</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Every day you'll write down what you wanted to buy but didn't. This is the most powerful part of the challenge.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">1</span><p><strong>Write it down immediately.</strong> The moment you feel the urge to buy something, log it. What was it? How much?</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">2</span><p><strong>Wait 24 hours.</strong> Most urges disappear within a day. That's proof it wasn't a need.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">3</span><p><strong>Add up the total.</strong> At the end of 30 days, your urge log total = the money you would have wasted. That number will shock you.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C1};">
        <strong>The psychology:</strong> Spending triggers a dopamine hit — same as social media. When you resist the urge, the craving passes in 10-15 minutes. Each time you resist, the next time gets easier. You're literally rewiring your brain.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Lerato's No-Spend Month ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Example: Lerato's No-Spend Month</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Lerato earns 16,000 rand per month. Here's what happened when she stopped spending on wants.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:50%">What She Resisted</th><th style="width:25%">Cost (R)</th><th style="width:25%">How Often</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{LIGHT};">Uber Eats orders</td><td style="color:{LIGHT};">R1,200</td><td style="color:{LIGHT};">~8 times</td></tr>
          <tr><td style="color:{LIGHT};">Coffee from Seattle</td><td style="color:{LIGHT};">R600</td><td style="color:{LIGHT};">~15 times</td></tr>
          <tr><td style="color:{LIGHT};">Takealot impulse buys</td><td style="color:{LIGHT};">R850</td><td style="color:{LIGHT};">3 times</td></tr>
          <tr><td style="color:{LIGHT};">Friday night out</td><td style="color:{LIGHT};">R1,500</td><td style="color:{LIGHT};">3 Fridays</td></tr>
          <tr><td style="color:{LIGHT};">Clothing (Mr Price sale)</td><td style="color:{LIGHT};">R700</td><td style="color:{LIGHT};">1 time</td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Total Saved</strong></td><td><strong>R4,850</strong></td><td></td></tr>
        </tbody>
      </table>
      <p style="font-size:13px;line-height:1.6;margin-top:12px;color:{LIGHT};">Lerato's hardest day was Day 11 — a friend's birthday dinner she had to skip. But she called her friend instead and explained the challenge. Her friend was so impressed she started one too. By Day 30, Lerato had 4,850 rand she didn't know she had.</p>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Lerato's biggest lesson:</strong> "I didn't miss anything I didn't buy. Not one thing. That's the part that shocked me."
      </div>
    </div>''')

    # Starting Point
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

        # Weekly summary after Day 7, 14, 21, 28 — enhanced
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
      <div class="action-box">
        <p style="font-weight:600;margin-bottom:6px;">Week {week_num} Reflection</p>
        <p style="font-size:13px;">Hardest urge this week: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:6px;">Money saved vs my target: R<span class="line-short" style="width:80px;"></span> vs R<span class="line-short" style="width:80px;"></span></p>
        <p style="font-size:13px;margin-top:6px;">Am I on track? (circle one): YES / NO / CLOSE</p>
      </div>
      <p class="prompt" style="color:{C1};">Hardest moment this week — and how I handled it:</p>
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
        <div class="goal-item"><label>Total Urges Resisted</label><div class="write-line"></div></div>
      </div>

      <h3 style="color:{C1};margin-top:16px;">Habits I'm Keeping Permanently</h3>
      <p class="subtitle">These are the changes that stick. Circle or write the ones you'll continue.</p>
      <div class="action-box">
        <p style="font-size:13px;">Meal prepping on Sundays: YES / NO</p>
        <p style="font-size:13px;margin-top:6px;">Making coffee at home: YES / NO</p>
        <p style="font-size:13px;margin-top:6px;">No more impulse Takealot orders: YES / NO</p>
        <p style="font-size:13px;margin-top:6px;">24-hour rule before buying anything over 200 rand: YES / NO</p>
        <p style="font-size:13px;margin-top:6px;">Packing lunch for work: YES / NO</p>
        <p style="font-size:13px;margin-top:6px;">Other habit I'm keeping: <span class="line-short"></span></p>
      </div>

      <div class="action-box" style="margin-top:12px;">
        <p style="font-weight:600;margin-bottom:8px;">Post-Challenge Commitments</p>
        <p style="font-size:13px;">If I keep these habits, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">That's R<span class="line-short" style="width:80px;"></span> per year.</p>
        <p style="font-size:13px;margin-top:8px;">How in-control do I feel? 1-10: <span class="line-short" style="width:40px;"></span></p>
      </div>
      <div class="page-footer">{BRAND} &middot; No-Spend Challenge &middot; {BRAND_URL}</div>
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

    # ── BEFORE YOU START: The Money Talk ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Before You Start: The Money Talk</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Money is the #1 thing couples fight about. This planner removes the fighting by creating a system you both agree on.</p>
      <p style="font-size:14px;line-height:1.6;margin-bottom:16px;">Before you fill in a single page, sit down together and agree on these ground rules:</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">1</span><p><strong>No blame.</strong> What happened before today doesn't matter. You're starting fresh together.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">2</span><p><strong>Full honesty.</strong> Both partners put all income and all debt on the table. No hidden accounts, no secret credit cards.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">3</span><p><strong>Personal money is not negotiable.</strong> Both people get personal spending money — no questions, no judgement.</p></div>
        <div class="step"><span class="step-num" style="background:{C1};">4</span><p><strong>Monthly money dates.</strong> 30 minutes, once a month. Not during a fight. Schedule it like a dinner date.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Conversation starter:</strong> "I want us to be a team with money. This planner is the tool. Can we fill it in together this weekend?"
      </div>
    </div>''')

    # ── JOINT VS SEPARATE GUIDE ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Joint vs Separate: Pick Your Model</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">There's no right answer. Pick the one that fits your relationship.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:20%">Model</th><th style="width:35%">How It Works</th><th style="width:22%">Pros</th><th style="width:23%">Cons</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;color:{SHARED_CLR};">All Joint</td><td>All income into one account. All expenses paid from there.</td><td>Simple. Full transparency.</td><td>No financial independence.</td></tr>
          <tr><td style="font-weight:600;color:{INDIV_CLR};">All Separate</td><td>Each person pays their share. Personal accounts only.</td><td>Full independence.</td><td>Hard to track. Can feel like flatmates.</td></tr>
          <tr><td style="font-weight:600;color:{C1};">Hybrid (Best)</td><td>Joint account for shared expenses + savings. Personal accounts for fun money.</td><td>Teamwork + freedom. Best of both.</td><td>Needs a monthly conversation.</td></tr>
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>Our chosen model</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Why we chose this</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Our recommendation:</strong> The Hybrid model works for most SA couples. Joint account for rent, groceries, bills, and savings. Personal accounts for everything else.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Thandi & James ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Example: Thandi &amp; James — 45,000 Rand Combined</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Thandi earns 28,000 rand and James earns 17,000 rand. They use the Hybrid model.</p>
      <table class="expense-table">
        <thead><tr style="background:{SHARED_CLR};color:white;">
          <th colspan="2">Joint Account — Shared Expenses</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{LIGHT};">Rent</td><td style="color:{LIGHT};">R10,000</td></tr>
          <tr><td style="color:{LIGHT};">Groceries</td><td style="color:{LIGHT};">R4,500</td></tr>
          <tr><td style="color:{LIGHT};">Electricity &amp; water</td><td style="color:{LIGHT};">R1,500</td></tr>
          <tr><td style="color:{LIGHT};">Car insurance (1 car)</td><td style="color:{LIGHT};">R900</td></tr>
          <tr><td style="color:{LIGHT};">Petrol</td><td style="color:{LIGHT};">R2,000</td></tr>
          <tr><td style="color:{LIGHT};">Netflix + WiFi</td><td style="color:{LIGHT};">R800</td></tr>
          <tr><td style="color:{LIGHT};">Joint savings</td><td style="color:{LIGHT};">R5,000</td></tr>
          <tr class="total-row"><td><strong>Total Shared</strong></td><td><strong>R24,700</strong></td></tr>
        </tbody>
      </table>
      <p style="font-size:13px;margin-top:10px;color:{LIGHT};">Thandi contributes 62% (15,314 rand) and James contributes 38% (9,386 rand) — proportional to their income. Remaining money is personal: Thandi has 12,686 rand and James has 7,614 rand for personal expenses.</p>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>The proportional split:</strong> If one partner earns more, a 50/50 split isn't fair. Split shared expenses proportionally — each person contributes the same % of their income.
      </div>
    </div>''')

    # ── FAIR SPLIT CALCULATOR ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Fair Split Calculator</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">If your incomes are different, use proportional contribution. Here's how to calculate it.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:50%">Step</th><th style="width:25%">Partner 1</th><th style="width:25%">Partner 2</th>
        </tr></thead>
        <tbody>
          <tr><td>Monthly income (after tax)</td><td></td><td></td></tr>
          <tr><td>Combined income (add both)</td><td colspan="2" style="text-align:center;"></td></tr>
          <tr><td>Your % of combined (income / combined x 100)</td><td></td><td></td></tr>
          <tr><td>Total shared expenses</td><td colspan="2" style="text-align:center;"></td></tr>
          <tr class="total-row"><td><strong>Your share (% x total shared)</strong></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:16px;">
        <div class="goal-item"><label>Partner 1 contributes (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Partner 2 contributes (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Partner 1 personal money (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Partner 2 personal money (R)</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # ── MONEY DATE AGENDA ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Money Date Agenda — 5 Questions</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Use these 5 questions every money date. Takes 30 minutes. Prevents 30 fights.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C2};">1</span><p><strong>"How are we doing vs budget?"</strong> Look at last month's numbers together. No blame, just facts.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">2</span><p><strong>"Any big expenses coming up?"</strong> Car service, birthday, school fees, holiday. Plan now, not later.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">3</span><p><strong>"How's our savings goal?"</strong> Check the thermometer. Celebrate if you're on track. Adjust if you're not.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">4</span><p><strong>"Is there anything about money that's stressing you?"</strong> This is the most important question. Give space to answer honestly.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">5</span><p><strong>"What's one thing we can do better next month?"</strong> Just one. Small improvements compound.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Timing matters:</strong> Don't do the money date during a fight. Don't do it late at night. Weekend morning with coffee = best time.
      </div>
    </div>''')

    # How to Budget as a Couple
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

    # Financial Snapshot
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

    # Shared Goals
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

    # ── OUR FINANCIAL VISION ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Our Financial Vision</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Where do we want to be? Write this together. Come back and read it when things get hard.</p>
      <h3 style="color:{C1};">1-Year Goals (by next year)</h3>
      <div class="goal-grid">
        <div class="goal-item"><label>Emergency fund target</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Debt we want gone</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Something we want to save for</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Monthly savings habit (R)</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{C1};">5-Year Goals</h3>
      <div class="goal-grid">
        <div class="goal-item"><label>Where we want to live</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Net worth target</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Big purchase or life goal</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Debt status (zero / almost / working on it)</label><div class="write-line"></div></div>
      </div>
      <p class="prompt" style="color:{C1};">What does financial freedom look like for us as a couple?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>The power of shared vision:</strong> Couples who have written financial goals together are 3x more likely to achieve them. This page is your compass.
      </div>
      <div class="page-footer">{BRAND} &middot; {BRAND_URL}</div>
    </div>''')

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

    # ── BEFORE YOU START: Know Your Money ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Before You Start: Know Your Money</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Before you can budget, you need to know exactly how much comes in and when.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:35%">Income Source</th><th style="width:25%">When It Hits</th><th style="width:20%">Amount</th><th style="width:20%">Frequency</th>
        </tr></thead>
        <tbody>
          <tr><td style="font-weight:600;">NSFAS Living Allowance</td><td style="color:{LIGHT};">Usually 1st-7th</td><td style="color:{LIGHT};">~R4,500/month</td><td style="color:{LIGHT};">Monthly (10 months)</td></tr>
          <tr><td style="font-weight:600;">NSFAS Book Allowance</td><td style="color:{LIGHT};">Start of semester</td><td style="color:{LIGHT};">~R5,200/year</td><td style="color:{LIGHT};">Once per semester</td></tr>
          <tr><td style="font-weight:600;">Bursary</td><td style="color:{LIGHT};">Varies</td><td style="color:{LIGHT};">Varies</td><td style="color:{LIGHT};">Monthly or per semester</td></tr>
          <tr><td style="font-weight:600;">Parents / Family</td><td style="color:{LIGHT};">Varies</td><td></td><td></td></tr>
          <tr><td style="font-weight:600;">Part-time job</td><td style="color:{LIGHT};">End of month</td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};">
        <strong>NSFAS warning:</strong> Your allowance may arrive late — sometimes 2nd or 3rd week. Never budget assuming it will land on the 1st. Always have a 1-week buffer.
      </div>
    </div>''')

    # ── WORKED EXAMPLE: Ayanda's NSFAS Budget ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Example: Ayanda's 4,500 Rand NSFAS Budget</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">Ayanda is a 2nd-year student at UJ. She lives off-campus. Here's how she makes 4,500 rand last the whole month.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:40%">Category</th><th style="width:20%">Monthly (R)</th><th style="width:20%">Weekly (R)</th><th style="width:20%">% of Total</th>
        </tr></thead>
        <tbody>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Rent (shared flat)</td><td style="color:{LIGHT};">R1,800</td><td style="color:{LIGHT};">—</td><td style="color:{LIGHT};">40%</td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Food / Meals</td><td style="color:{LIGHT};">R1,200</td><td style="color:{LIGHT};">R300</td><td style="color:{LIGHT};">27%</td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Transport (taxi)</td><td style="color:{LIGHT};">R500</td><td style="color:{LIGHT};">R125</td><td style="color:{LIGHT};">11%</td></tr>
          <tr><td style="color:{NEEDS_CLR};font-weight:600;">Data bundle</td><td style="color:{LIGHT};">R200</td><td style="color:{LIGHT};">—</td><td style="color:{LIGHT};">4%</td></tr>
          <tr><td style="color:{WANTS_CLR};font-weight:600;">Entertainment</td><td style="color:{LIGHT};">R300</td><td style="color:{LIGHT};">R75</td><td style="color:{LIGHT};">7%</td></tr>
          <tr><td style="color:{SAVINGS_CLR};font-weight:600;">Emergency buffer</td><td style="color:{LIGHT};">R500</td><td style="color:{LIGHT};">—</td><td style="color:{LIGHT};">11%</td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Total</strong></td><td><strong>R4,500</strong></td><td></td><td><strong>100%</strong></td></tr>
        </tbody>
      </table>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Ayanda's secret:</strong> She meal preps every Sunday. 5 lunches for under 200 rand. She eats at the dining hall when it's included in her res fees. She never buys food on campus unless it's an emergency.
      </div>
    </div>''')

    # ── STUDENT SURVIVAL GUIDE ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Student Survival Guide</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">How to stretch every rand when you're a student in SA.</p>
      <div class="two-col">
        <div>
          <h3 style="font-size:13px;color:{NEEDS_CLR};margin-bottom:6px;">Cheapest Data Bundles</h3>
          <ul>
            <li>Use campus WiFi whenever possible</li>
            <li>Telkom 20GB for ~R149 (best value)</li>
            <li>WhatsApp bundles for day-to-day</li>
            <li>Download lectures on WiFi, watch offline</li>
            <li>Turn off auto-play on YouTube/TikTok</li>
          </ul>
        </div>
        <div>
          <h3 style="font-size:13px;color:{NEEDS_CLR};margin-bottom:6px;">Meal Prep on 500 Rand/Week</h3>
          <ul>
            <li>Rice + chicken + frozen veg (bulk buy)</li>
            <li>Eggs — cheapest protein (under 3 rand each)</li>
            <li>Oats for breakfast (under 2 rand/serving)</li>
            <li>Beans and lentils (tinned = fast)</li>
            <li>Peanut butter sandwiches (emergency meals)</li>
          </ul>
        </div>
      </div>
      <h3 style="font-size:13px;color:{C1};margin-top:12px;">Free Entertainment</h3>
      <p style="font-size:13px;color:{LIGHT};line-height:1.6;">Campus events (free). Library (free WiFi + quiet space). Hiking. Home workouts (YouTube). Board games. Study groups at someone's flat. Movie nights with friends (one person's Netflix, everyone chips in for popcorn).</p>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Money rule:</strong> If you can't afford it twice, you can't afford it once. That 200 rand night out? Only go if you'd be fine losing 400 rand.
      </div>
    </div>''')

    # ── THE WEEK 3 TRAP ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">The Week 3 Trap</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">If you always run out of money by the 3rd week, you're not alone. Here's why it happens and how to fix it.</p>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{WANTS_CLR};">Why</span><p><strong>Week 1: Money lands, you feel rich.</strong> You eat out, buy data, go to socials. You spend 40% of your budget in 7 days.</p></div>
        <div class="step"><span class="step-num" style="background:{WANTS_CLR};">Why</span><p><strong>Week 2: Still okay.</strong> You slow down a bit but still overspend by 10-15%.</p></div>
        <div class="step"><span class="step-num" style="background:{WANTS_CLR};">Why</span><p><strong>Week 3: The crash.</strong> You've spent 70-75% of your budget. You start borrowing, skipping meals, or eating only bread.</p></div>
      </div>
      <h3 style="color:{NEEDS_CLR};margin-top:16px;">The Fix: The 4-Envelope System</h3>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">1</span><p><strong>Pay rent and fixed costs immediately</strong> when money lands. Remove them from your budget.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">2</span><p><strong>Divide what's left by 4.</strong> That's your weekly budget. No exceptions.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">3</span><p><strong>Transfer each week's money separately</strong> or use a pocket/wallet system. When it's gone, it's gone.</p></div>
        <div class="step"><span class="step-num" style="background:{NEEDS_CLR};">4</span><p><strong>If you overspend in Week 1,</strong> you eat simpler in Week 2. The budget doesn't grow.</p></div>
      </div>
      <div class="goal-grid" style="margin-top:12px;">
        <div class="goal-item"><label>My monthly money after rent (R)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Divided by 4 = weekly budget (R)</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # How to use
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

    # My Monthly Allowance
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

    # 10 monthly pages (Feb-Nov academic year) with semester-end summaries
    academic_months = ["February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November"]
    semester_ends = {4: 1, 9: 2}  # index -> semester number (June = end of Sem 1, November = end of Sem 2)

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

        # Semester-end summaries
        if i in semester_ends:
            sem = semester_ends[i]
            sem_months = academic_months[:i + 1] if sem == 1 else academic_months[5:i + 1]
            sem_rows = "".join(f'<tr><td>{m}</td><td></td><td></td><td></td></tr>' for m in sem_months)
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Semester {sem} Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Month</th><th>Budget (R)</th><th>Spent (R)</th><th>Left Over (R)</th>
        </tr></thead>
        <tbody>
          {sem_rows}
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Semester Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <p class="prompt" style="color:{C1};">Did my money last each month this semester?</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">Which week did I usually run low?</p>
      <div class="write-line-tall"></div>
      <p class="prompt" style="color:{C1};">Biggest expense category this semester:</p>
      <div class="write-line-tall"></div>

      <div class="action-box">
        <p style="font-size:13px;">If I cut <span class="line-short"></span>, I save R<span class="line-short"></span> per month.</p>
        <p style="font-size:13px;margin-top:8px;">Next semester I will: <span class="line-short"></span></p>
        <p style="font-size:13px;margin-top:8px;">Did I avoid the Week 3 Trap? YES / NO / SOMETIMES</p>
      </div>
      <div class="page-footer">{BRAND} &middot; Student Budget &middot; Semester {sem}</div>
    </div>''')

    # ── VACATION BUDGET ──
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Vacation Budget — When Income Stops</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="subtitle">NSFAS and bursaries don't pay during holidays. If you don't plan for this, you'll start next semester in debt.</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th style="width:50%">Vacation Expense</th><th style="width:25%">Estimated Cost (R)</th><th style="width:25%">Where the Money Comes From</th>
        </tr></thead>
        <tbody>
          <tr><td>Rent (if you keep your place)</td><td></td><td></td></tr>
          <tr><td>Transport home</td><td></td><td></td></tr>
          <tr><td>Food / meals</td><td></td><td></td></tr>
          <tr><td>Data / airtime</td><td></td><td></td></tr>
          <tr><td>Going out / entertainment</td><td></td><td></td></tr>
          <tr><td>Gifts (if December)</td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Total Vacation Budget</strong></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="goal-grid" style="margin-top:12px;">
        <div class="goal-item"><label>Vacation length (weeks)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Weekly vacation budget (R)</label><div class="write-line"></div></div>
      </div>
      <div class="tip-box" style="border-left-color:{WANTS_CLR};">
        <strong>Plan ahead:</strong> Save 200-500 rand per month during the semester for vacation. That's 1,000-2,500 rand to carry you through the break. Without this, you start next semester already behind.
      </div>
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
