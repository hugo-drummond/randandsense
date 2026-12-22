export interface Product {
  slug: string;
  name: string;
  price: number;
  displayPrice: string;
  type: "single" | "bundle";
  description: string;
  shortDescription: string;
  whatsInside: string[];
  pages?: number;
  includes?: string;
  /** Slugs in this bundle, used to work out the real saving. */
  bundleOf?: string[];
  image: string;
  /** Real pages from inside the planner. The cover is drawn by PlannerCover. */
  images: string[];
  featured: boolean;
  comingSoon?: boolean;
}

export const products: Product[] = [
  {
    slug: "30-day-budget-tracker",
    name: "30-Day Budget Tracker",
    price: 2500,
    displayPrice: "R25",
    type: "single",
    description: "Track every rand for 30 days. Daily pages for income, expenses, savings goals, and spending categories. Simple enough to fill in over your morning coffee. Works on iPad, tablet, computer, or printed out.",
    shortDescription: "Track every rand for 30 days. Daily expense pages, savings goals, spending categories.",
    whatsInside: ["30 daily tracking pages", "Monthly overview & goals page", "Expense category breakdowns", "Savings progress tracker", "30-day review & reflection"],
    pages: 36,
    image: "/images/covers/30-day-budget-tracker.png",
    images: ["/images/30-day-budget-tracker-2.png", "/images/30-day-budget-tracker-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "debt-snowball-tracker",
    name: "Debt Snowball Tracker",
    price: 1900,
    displayPrice: "R19",
    type: "single",
    description: "Pay off your debts one by one using the snowball method. List your debts smallest to largest, track payments, and watch them disappear. Includes payment schedule, progress bars, and milestone celebrations.",
    shortDescription: "Pay off debts one by one. Track payments and watch them disappear.",
    whatsInside: ["Debt inventory page", "Payment schedule planner", "Monthly payment tracker", "Progress bars & milestones", "Debt-free celebration page"],
    pages: 20,
    image: "/images/covers/debt-snowball-tracker.png",
    images: ["/images/debt-snowball-tracker-2.png", "/images/debt-snowball-tracker-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "savings-goal-tracker",
    name: "Savings Goal Tracker",
    price: 1900,
    displayPrice: "R19",
    type: "single",
    description: "Set a savings target and track your progress week by week. It can be an emergency fund, a holiday or a car. Includes visual progress bars and milestone celebrations.",
    shortDescription: "Set a target, track weekly. Watch your savings grow.",
    whatsInside: ["Savings goal setup page", "12 monthly tracking pages", "Visual progress bars", "Milestone celebrations", "Goal achieved page"],
    pages: 16,
    image: "/images/covers/savings-goal-tracker.png",
    images: ["/images/savings-goal-tracker-2.png", "/images/savings-goal-tracker-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "expense-log",
    name: "Monthly Expense Log",
    price: 1900,
    displayPrice: "R19",
    type: "single",
    description: "A simple monthly expense log. Write down everything you spend, categorise it, and see your totals at the end of each month. There are no formulas to set up.",
    shortDescription: "Simple monthly expense tracking. Write it down, see the totals.",
    whatsInside: ["Monthly expense pages", "Category summaries", "Needs vs wants breakdown", "Monthly totals page", "Year overview"],
    pages: 24,
    image: "/images/covers/expense-log.png",
    images: ["/images/expense-log-2.png", "/images/expense-log-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "50-30-20-planner",
    name: "50/30/20 Budget Planner",
    price: 2500,
    displayPrice: "R25",
    type: "single",
    description: "Built around the 50/30/20 rule. Allocate 50% to needs, 30% to wants, and 20% to savings. Pre-built categories and automatic percentage tracking make it simple.",
    shortDescription: "The 50/30/20 rule made simple. Needs, wants and savings.",
    whatsInside: ["50/30/20 allocation guide", "Monthly budget pages", "Pre-set category splits", "Savings tracking", "Quarterly review"],
    pages: 28,
    image: "/images/covers/50-30-20-planner.png",
    images: ["/images/50-30-20-planner-2.png", "/images/50-30-20-planner-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "no-spend-challenge",
    name: "30-Day No-Spend Challenge",
    price: 1500,
    displayPrice: "R15",
    type: "single",
    description: "Challenge yourself to spend nothing on non-essentials for 30 days. Track your urges, log what you saved, and see how much you kept in your pocket.",
    shortDescription: "30 days, zero non-essential spending. See how much you save.",
    whatsInside: ["Challenge rules page", "30 daily check-in pages", "Urge tracker", "Daily savings tally", "Challenge results page"],
    pages: 34,
    image: "/images/covers/no-spend-challenge.png",
    images: ["/images/no-spend-challenge-2.png", "/images/no-spend-challenge-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "couples-budget-planner",
    name: "Couples Budget Planner",
    price: 2900,
    displayPrice: "R29",
    type: "single",
    description: "Budget together without the arguments. Track joint and individual expenses, set shared savings goals, and have monthly money check-ins. Built for two people managing one household.",
    shortDescription: "Budget together. Joint expenses, shared goals, less arguments.",
    whatsInside: ["Joint income tracker", "Shared vs individual expenses", "Combined savings goals", "Monthly money date check-in", "Annual financial review"],
    pages: 32,
    image: "/images/covers/couples-budget-planner.png",
    images: ["/images/couples-budget-planner-2.png", "/images/couples-budget-planner-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "student-budget-tracker",
    name: "Student Budget Tracker",
    price: 1500,
    displayPrice: "R15",
    type: "single",
    description: "Built for students living on NSFAS, bursaries, or part-time income. Track your allowance, meal budget, transport costs, and data spending. Keep your money lasting the whole month.",
    shortDescription: "Built for students. Track allowance, meals, transport, data.",
    whatsInside: ["Monthly allowance planner", "Weekly spending tracker", "Meal budget section", "Transport & data tracking", "End-of-month review"],
    pages: 24,
    image: "/images/covers/student-budget-tracker.png",
    images: ["/images/student-budget-tracker-2.png", "/images/student-budget-tracker-3.png"],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "monthly-budget-bundle",
    name: "Monthly Budget Planner Bundle",
    price: 4900,
    displayPrice: "R49",
    type: "bundle",
    description: "A full year of budget tracking. 12 monthly planners (January to December) with daily expense pages, monthly overviews, and year-end review. Save compared to buying individually.",
    shortDescription: "12 monthly planners for a full year.",
    whatsInside: ["12 monthly planners (Jan–Dec)", "Daily expense tracking pages", "Monthly overview & goals", "Quarterly review pages", "Year-end financial review"],
    includes: "12 monthly planners (Jan-Dec)",
    image: "/images/covers/monthly-budget-bundle.png",
    images: [],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "debt-free-bundle",
    name: "Debt-Free Bundle",
    price: 3900,
    displayPrice: "R39",
    type: "bundle",
    description: "Everything you need to get out of debt. Debt snowball tracker, expense log to find extra money, and savings goal tracker to build your emergency fund after. The full debt-free system.",
    shortDescription: "Snowball tracker + Expense log + Savings goals. Get debt-free.",
    whatsInside: ["Debt Snowball Tracker (20 pages)", "Monthly Expense Log (24 pages)", "Savings Goal Tracker (16 pages)", "Debt-free action plan"],
    includes: "Debt tracker + Expense log + Savings goals",
    bundleOf: ["debt-snowball-tracker", "expense-log", "savings-goal-tracker"],
    image: "/images/covers/debt-free-bundle.png",
    images: [],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "complete-finance-bundle",
    name: "Complete Finance Bundle",
    price: 6900,
    displayPrice: "R69",
    type: "bundle",
    description: "Everything you need to take control of your money. Budget tracker, debt snowball tracker, savings goals planner and expense log in one bundle.",
    shortDescription: "Budget tracker + Debt tracker + Savings goals + Expense log. The full system.",
    whatsInside: ["30-Day Budget Tracker (36 pages)", "Debt Snowball Tracker (20 pages)", "Savings Goals Planner (16 pages)", "Monthly Expense Log (24 pages)", "Financial goals worksheet"],
    includes: "Budget tracker + Debt tracker + Savings goals + Expense log",
    bundleOf: ["30-day-budget-tracker", "debt-snowball-tracker", "savings-goal-tracker", "expense-log"],
    image: "/images/covers/complete-finance-bundle.png",
    images: [],
    featured: true,
    comingSoon: true,
  },
  {
    slug: "ultimate-finance-bundle",
    name: "Ultimate Finance Bundle",
    price: 9900,
    displayPrice: "R99",
    type: "bundle",
    description: "Every planner we make. All 8 individual products in one bundle for R99 instead of R166. Budget tracker, debt snowball, savings goals, expense log, 50/30/20 planner, no-spend challenge, couples planner, and student tracker.",
    shortDescription: "All 8 planners. One price. The ultimate money toolkit.",
    whatsInside: ["All 8 individual planners", "200+ total pages", "Every budgeting method covered", "Couples & student editions", "Lifetime updates"],
    includes: "All 8 planners",
    bundleOf: ["30-day-budget-tracker", "debt-snowball-tracker", "savings-goal-tracker", "expense-log", "50-30-20-planner", "no-spend-challenge", "couples-budget-planner", "student-budget-tracker"],
    image: "/images/covers/ultimate-finance-bundle.png",
    images: [],
    featured: true,
    comingSoon: true,
  },
];

export function getProduct(slug: string): Product | undefined {
  return products.find((p) => p.slug === slug);
}

/** What a bundle saves in rand against buying the same planners one by one. 0 when there is nothing to compare. */
export function bundleSaving(p: Product): number {
  if (!p.bundleOf) return 0;
  const separate = p.bundleOf.reduce((sum, s) => sum + (getProduct(s)?.price ?? 0), 0);
  return Math.max(0, Math.round((separate - p.price) / 100));
}
