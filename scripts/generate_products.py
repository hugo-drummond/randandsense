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


# ── Theme colors for new products ──
SG_PRIMARY = "#1a5276"   # Savings Goal — navy blue
SG_ACCENT = "#2ecc71"    # green growth
EL_PRIMARY = "#7d3c98"   # Expense Log — purple
EL_ACCENT = "#f39c12"    # amber
FT_PRIMARY = "#117a65"   # 50/30/20 — forest green
FT_ACCENT = "#e74c3c"    # red accent
NS_PRIMARY = "#c0392b"   # No-Spend — bold red
NS_ACCENT = "#27ae60"    # saving green
CP_PRIMARY = "#8e44ad"   # Couples — purple
CP_ACCENT = "#e84393"    # pink
ST_PRIMARY = "#2980b9"   # Student — sky blue
ST_ACCENT = "#f1c40f"    # yellow


def generate_savings_goal_html():
    """Savings Goal Tracker — 16 pages."""
    pages = []
    C1, C2 = SG_PRIMARY, SG_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#1a3c5e 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">SAVE</div>
        <h1>Savings<br>Goal<br>Tracker</h1>
        <p class="cover-sub">Set a target. Track your progress. Watch it grow.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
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

    # 12 monthly tracking pages
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for month in months:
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
        <div class="summary-item"><label>Month Total Saved</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Total Balance</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Remaining to Goal</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">Rand and Sense · Savings Goal · {month}</div>
    </div>''')

    # Goal achieved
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
    </div>''')

    return pages


def generate_expense_log_html():
    """Monthly Expense Log — 24 pages."""
    pages = []
    C1, C2 = EL_PRIMARY, EL_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#5b2c6f 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">MONTHLY</div>
        <h1>Expense<br>Log</h1>
        <p class="cover-sub">Write it down. See the totals. Take control.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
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
          <h3 style="color:{C1};">NEEDS</h3>
          <ul><li>Rent / Bond</li><li>Groceries</li><li>Transport</li><li>Electricity / Water</li><li>Insurance</li><li>Medical Aid</li><li>Phone / Data</li><li>Debt Repayments</li></ul>
        </div>
        <div>
          <h3 style="color:{C2};">WANTS</h3>
          <ul><li>Takeaway / Restaurants</li><li>Entertainment</li><li>Clothing</li><li>Subscriptions</li><li>Hobbies</li><li>Shopping</li><li>Coffee / Snacks</li><li>Uber / Bolt</li></ul>
        </div>
      </div>
    </div>''')

    # 12 monthly expense pages (2 pages per month — expenses + summary = 24 content pages + 3 intro = too many, let's do 1 per month)
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for month in months:
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month} Expenses</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Date</th><th>Description</th><th>Category</th><th>Amount (R)</th>
        </tr></thead>
        <tbody>
          {"".join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(15))}
          <tr class="total-row" style="border-top-color:{C1};"><td colspan="3"><strong>TOTAL</strong></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label>Needs Total</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Wants Total</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Savings Total</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">Rand and Sense · Expense Log · {month}</div>
    </div>''')

    # Monthly summary
    pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">Monthly Summary</h2></div>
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

    # Year review
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Year in Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="review-grid">
        <div class="review-item"><label>Total Income</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Expenses</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Saved</label><div class="write-line"></div></div>
        <div class="review-item"><label>Biggest Expense Category</label><div class="write-line"></div></div>
      </div>
      <p class="prompt">What surprised me about my spending this year?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
    </div>''')

    return pages


def generate_fifty_thirty_twenty_html():
    """50/30/20 Budget Planner — 28 pages."""
    pages = []
    C1, C2 = FT_PRIMARY, FT_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#0e6655 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">50/30/20</div>
        <h1>Budget<br>Planner</h1>
        <p class="cover-sub">Needs. Wants. Savings. Sorted.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">The 50/30/20 Rule</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="instructions">
        <div class="step"><span class="step-num" style="background:{C1};">50%</span><p><strong>Needs</strong> — Rent, groceries, transport, electricity, insurance, medical aid, minimum debt payments.</p></div>
        <div class="step"><span class="step-num" style="background:{C2};">30%</span><p><strong>Wants</strong> — Takeaway, entertainment, clothing, subscriptions, hobbies, anything you could live without.</p></div>
        <div class="step"><span class="step-num" style="background:#f39c12;">20%</span><p><strong>Savings</strong> — Emergency fund, retirement, investments, extra debt payments, sinking funds.</p></div>
      </div>
      <div class="tip-box" style="border-left-color:{C1};">
        <strong>Example:</strong> Earning R15,000/month? R7,500 to needs, R4,500 to wants, R3,000 to savings. Simple.
      </div>
    </div>''')

    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">My 50/30/20 Split</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="goal-grid">
        <div class="goal-item"><label>Monthly Income (After Tax)</label><div class="write-line"></div></div>
        <div class="goal-item"><label>50% Needs Budget</label><div class="write-line"></div></div>
        <div class="goal-item"><label>30% Wants Budget</label><div class="write-line"></div></div>
        <div class="goal-item"><label>20% Savings Budget</label><div class="write-line"></div></div>
      </div>
      <h3 style="color:{C1};margin-top:20px;">My Needs (List everything)</h3>
      <div class="write-line"></div><div class="write-line"></div><div class="write-line"></div><div class="write-line"></div>
      <h3 style="color:{C2};margin-top:20px;">My Wants (Be honest)</h3>
      <div class="write-line"></div><div class="write-line"></div><div class="write-line"></div><div class="write-line"></div>
    </div>''')

    # 12 monthly pages + quarterly review
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for i, month in enumerate(months):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Category</th><th>Budget (R)</th><th>Actual (R)</th><th>Difference</th>
        </tr></thead>
        <tbody>
          <tr><td colspan="4" style="background:{C1};color:white;font-weight:700;text-align:center;">NEEDS (50%)</td></tr>
          <tr><td>Rent / Bond</td><td></td><td></td><td></td></tr>
          <tr><td>Groceries</td><td></td><td></td><td></td></tr>
          <tr><td>Transport</td><td></td><td></td><td></td></tr>
          <tr><td>Electricity / Water</td><td></td><td></td><td></td></tr>
          <tr><td>Insurance</td><td></td><td></td><td></td></tr>
          <tr><td>Other Needs</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>Needs Total</strong></td><td></td><td></td><td></td></tr>
          <tr><td colspan="4" style="background:{C2};color:white;font-weight:700;text-align:center;">WANTS (30%)</td></tr>
          <tr><td>Takeaway / Eating Out</td><td></td><td></td><td></td></tr>
          <tr><td>Entertainment</td><td></td><td></td><td></td></tr>
          <tr><td>Subscriptions</td><td></td><td></td><td></td></tr>
          <tr><td>Other Wants</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C2};"><td><strong>Wants Total</strong></td><td></td><td></td><td></td></tr>
          <tr><td colspan="4" style="background:#f39c12;color:white;font-weight:700;text-align:center;">SAVINGS (20%)</td></tr>
          <tr><td>Emergency Fund</td><td></td><td></td><td></td></tr>
          <tr><td>Other Savings</td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:#f39c12;"><td><strong>Savings Total</strong></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="page-footer">Rand and Sense · 50/30/20 · {month}</div>
    </div>''')

        # Quarterly review every 3 months
        if (i + 1) % 3 == 0:
            q = (i + 1) // 3
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Q{q} Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="review-grid">
        <div class="review-item"><label>Avg Monthly Needs %</label><div class="write-line"></div></div>
        <div class="review-item"><label>Avg Monthly Wants %</label><div class="write-line"></div></div>
        <div class="review-item"><label>Avg Monthly Savings %</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Saved This Quarter</label><div class="write-line"></div></div>
      </div>
      <p class="prompt">Am I on track with 50/30/20? What needs adjusting?</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
    </div>''')

    return pages


def generate_no_spend_html():
    """30-Day No-Spend Challenge — 34 pages."""
    pages = []
    C1, C2 = NS_PRIMARY, NS_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#922b21 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">30 DAYS</div>
        <h1>No-Spend<br>Challenge</h1>
        <p class="cover-sub">Zero non-essential spending. Maximum savings.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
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

    # 30 daily check-in pages
    for day in range(1, 31):
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header">
        <h2 style="color:{C1};">Day {day}</h2>
        <div class="date-field">Date: <span class="line-short"></span></div>
      </div>
      <div class="goal-grid">
        <div class="goal-item"><label>Did I spend on non-essentials?</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Money saved today (R)</label><div class="write-line"></div></div>
      </div>
      <p class="prompt" style="color:{C1};">Urges I resisted today:</p>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>What I Wanted</th><th>Cost (R)</th><th>Did I Buy It?</th>
        </tr></thead>
        <tbody>
          <tr><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td></tr>
          <tr><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label>Running Total Saved</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Days Completed</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">Rand and Sense · No-Spend Challenge · Day {day}</div>
    </div>''')

    # Results page
    pages.append(f'''
    <div class="page text-page celebration">
      <h2 style="color:{C2};">CHALLENGE COMPLETE!</h2>
      <div class="divider accent" style="background:{C2};"></div>
      <p class="big-text" style="color:{C1};">30 days. You proved you don't need to spend to be happy.</p>
      <div class="goal-grid">
        <div class="goal-item"><label>Total Money Saved</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Days Without Spending</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Hardest Day</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Biggest Lesson</label><div class="write-line"></div></div>
      </div>
    </div>''')

    return pages


def generate_couples_html():
    """Couples Budget Planner — 32 pages."""
    pages = []
    C1, C2 = CP_PRIMARY, CP_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#6c3483 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};">TOGETHER</div>
        <h1>Couples<br>Budget<br>Planner</h1>
        <p class="cover-sub">Budget together. Less arguments. More savings.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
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

    # 12 monthly tracking + monthly money date check-ins
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    for month in months:
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Expense</th><th>Shared (R)</th><th>Partner 1 (R)</th><th>Partner 2 (R)</th>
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
        <div class="summary-item"><label>Saved Together</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>On Track?</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">Rand and Sense · Couples Budget · {month}</div>
    </div>''')

        # Money date every other month
        if (months.index(month) + 1) % 2 == 0:
            pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C2};">Money Date — {month}</h2>
      <div class="divider" style="background:{C2};"></div>
      <p class="prompt">What went well this month?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">What do we need to adjust?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">Are we on track with our shared goals?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">One thing we're proud of as a team:</p>
      <div class="write-line-tall"></div>
    </div>''')

    # Annual review
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">Annual Financial Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="review-grid">
        <div class="review-item"><label>Combined Income</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Spent</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Saved</label><div class="write-line"></div></div>
        <div class="review-item"><label>Goals Achieved</label><div class="write-line"></div></div>
      </div>
      <p class="prompt">Next year, we will:</p>
      <div class="write-line-tall"></div>
      <div class="write-line-tall"></div>
    </div>''')

    return pages


def generate_student_html():
    """Student Budget Tracker — 24 pages."""
    pages = []
    C1, C2 = ST_PRIMARY, ST_ACCENT

    pages.append(f'''
    <div class="page cover" style="background:linear-gradient(135deg,{C1} 0%,#1f618d 100%);">
      <div class="cover-inner">
        <div class="cover-badge" style="background:{C2};color:#1a1a2e;">STUDENT</div>
        <h1>Student<br>Budget<br>Tracker</h1>
        <p class="cover-sub">Make your money last the whole month.</p>
        <div class="cover-brand">randandsense</div>
        <div class="cover-compat">GoodNotes · OneNote · Notability · Print</div>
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
        <div class="goal-item"><label>Rent / Res</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Food / Meals</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Transport</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Data / Airtime</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Printing / Stationery</label><div class="write-line"></div></div>
        <div class="goal-item"><label>Entertainment</label><div class="write-line"></div></div>
      </div>
    </div>''')

    # 10 monthly pages (Feb–Nov academic year)
    months = ["February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November"]
    for month in months:
        # Weekly tracking
        pages.append(f'''
    <div class="page tracker-page">
      <div class="day-header"><h2 style="color:{C1};">{month}</h2></div>
      <table class="expense-table">
        <thead><tr style="background:{C1};color:white;">
          <th>Category</th><th>Week 1</th><th>Week 2</th><th>Week 3</th><th>Week 4</th><th>Total</th>
        </tr></thead>
        <tbody>
          <tr><td>Food / Meals</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Transport</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Data / Airtime</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Printing</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Entertainment</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Clothing</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr><td>Other</td><td></td><td></td><td></td><td></td><td></td></tr>
          <tr class="total-row" style="border-top-color:{C1};"><td><strong>TOTAL</strong></td><td></td><td></td><td></td><td></td><td></td></tr>
        </tbody>
      </table>
      <div class="day-summary">
        <div class="summary-item"><label>Budget</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Spent</label><div class="write-line-sm"></div></div>
        <div class="summary-item"><label>Left Over</label><div class="write-line-sm"></div></div>
      </div>
      <div class="page-footer">Rand and Sense · Student Budget · {month}</div>
    </div>''')

    # End of month review
    pages.append(f'''
    <div class="page text-page">
      <h2 style="color:{C1};">End-of-Month Review</h2>
      <div class="divider" style="background:{C2};"></div>
      <div class="review-grid">
        <div class="review-item"><label>Total Income</label><div class="write-line"></div></div>
        <div class="review-item"><label>Total Spent</label><div class="write-line"></div></div>
        <div class="review-item"><label>Left Over / Short</label><div class="write-line"></div></div>
        <div class="review-item"><label>Biggest Expense</label><div class="write-line"></div></div>
      </div>
      <p class="prompt">Did my money last the whole month?</p>
      <div class="write-line-tall"></div>
      <p class="prompt">What can I do differently next month?</p>
      <div class="write-line-tall"></div>
      <div class="tip-box" style="border-left-color:{C2};">
        <strong>Next step:</strong> If you're always running short, try the No-Spend Challenge for a month. randandcents.co.za
      </div>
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
