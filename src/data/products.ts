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
  image: string;
  images: string[];
  featured: boolean;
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
    image: "/images/bt-1-cover.png",
    images: [
      "/images/bt-1-cover.png",
      "/images/bt-2-categories.png",
      "/images/bt-3-day1.png",
      "/images/bt-4-day2.png",
      "/images/bt-5-review.png",
    ],
    featured: true,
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
    image: "/images/dt-1-cover.png",
    images: [
      "/images/dt-1-cover.png",
      "/images/dt-2-method.png",
      "/images/dt-3-inventory.png",
      "/images/dt-4-january.png",
      "/images/dt-5-celebrate.png",
    ],
    featured: true,
  },
  {
    slug: "monthly-budget-bundle",
    name: "Monthly Budget Planner Bundle",
    price: 4900,
    displayPrice: "R49",
    type: "bundle",
    description: "A full year of budget tracking. 12 monthly planners (January to December) with daily expense pages, monthly overviews, and year-end review. Save compared to buying individually.",
    shortDescription: "12 monthly planners — a full year of budget tracking.",
    whatsInside: ["12 monthly planners (Jan–Dec)", "Daily expense tracking pages", "Monthly overview & goals", "Quarterly review pages", "Year-end financial review"],
    includes: "12 monthly planners (Jan-Dec)",
    image: "/images/bt-1-cover.png",
    images: [
      "/images/bt-1-cover.png",
      "/images/bt-2-categories.png",
      "/images/bt-3-day1.png",
      "/images/bt-5-review.png",
    ],
    featured: true,
  },
  {
    slug: "complete-finance-bundle",
    name: "Complete Finance Bundle",
    price: 6900,
    displayPrice: "R69",
    type: "bundle",
    description: "Everything you need to take control of your money. Budget tracker, debt snowball tracker, savings goals planner, and expense log — all in one bundle. The complete system for getting your rands in order.",
    shortDescription: "Budget tracker + Debt tracker + Savings goals + Expense log. The full system.",
    whatsInside: ["30-Day Budget Tracker (36 pages)", "Debt Snowball Tracker (20 pages)", "Savings Goals Planner (16 pages)", "Monthly Expense Log (24 pages)", "Financial goals worksheet"],
    includes: "Budget tracker + Debt tracker + Savings goals + Expense log",
    image: "/images/bt-1-cover.png",
    images: [
      "/images/bt-1-cover.png",
      "/images/dt-1-cover.png",
      "/images/bt-3-day1.png",
      "/images/dt-3-inventory.png",
      "/images/bt-5-review.png",
    ],
    featured: true,
  },
];

export function getProduct(slug: string): Product | undefined {
  return products.find((p) => p.slug === slug);
}
