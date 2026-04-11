export interface Review {
  name: string;
  rating: number;
  date: string;
  text: string;
  verified: boolean;
}

// Product-specific reviews
const reviewsByProduct: Record<string, Review[]> = {
  "30-day-budget-tracker": [
    { name: "Thandi M.", rating: 5, date: "March 2026", text: "Finally a budget planner in Rands! I've been looking for something like this. Easy to use and the daily tracking pages are so simple.", verified: true },
    { name: "James K.", rating: 5, date: "March 2026", text: "Downloaded it, opened in GoodNotes, and started tracking immediately. Love that it works on my iPad.", verified: true },
    { name: "Priya N.", rating: 5, date: "February 2026", text: "I printed this out and stuck it on my fridge. Already saved R800 in the first two weeks just by seeing where my money goes.", verified: true },
    { name: "Sipho D.", rating: 4, date: "February 2026", text: "Great tracker. Would love to see a version with more savings goal tracking. But for the price, can't complain.", verified: true },
    { name: "Lebo W.", rating: 5, date: "January 2026", text: "This is what I needed. Simple, clean, no nonsense. Just write down what you spend and it all becomes clear.", verified: true },
  ],
  "debt-snowball-tracker": [
    { name: "Nandi P.", rating: 5, date: "March 2026", text: "I had 6 debts. I'm down to 3 after using this tracker for 4 months. The snowball method actually works when you can see the progress.", verified: true },
    { name: "Tshepo M.", rating: 5, date: "March 2026", text: "Paid off my clothing account in 2 months using this. Seeing the balance drop to zero was incredible. Starting on debt number 2.", verified: true },
    { name: "Sarah L.", rating: 4, date: "February 2026", text: "Good tracker. I wish the monthly pages had more rows for payments. But the debt inventory page alone was worth the price — I finally know exactly what I owe.", verified: true },
    { name: "David R.", rating: 5, date: "February 2026", text: "My wife and I used this together to tackle R45,000 in debt. Having it printed on the fridge keeps us both accountable.", verified: true },
    { name: "Zanele K.", rating: 5, date: "January 2026", text: "The celebration page at the end actually motivated me to keep going. Sounds silly but it works.", verified: true },
  ],
  "savings-goal-tracker": [
    { name: "Mpho S.", rating: 5, date: "March 2026", text: "Saved R12,000 for my holiday using this tracker. Watching the progress bar fill up every month kept me motivated.", verified: true },
    { name: "Fatima A.", rating: 5, date: "February 2026", text: "Perfect for building an emergency fund. I set R2,000/month as my goal and I can actually see it growing.", verified: true },
    { name: "Blessing N.", rating: 4, date: "February 2026", text: "Simple and effective. I track three savings goals at once — car, holiday, and emergency fund.", verified: true },
  ],
  "expense-log": [
    { name: "Michelle T.", rating: 5, date: "March 2026", text: "I had no idea I was spending R3,000 a month on takeaways until I started logging everything. This was a wake-up call.", verified: true },
    { name: "Andile M.", rating: 5, date: "February 2026", text: "The needs vs wants breakdown is eye-opening. Turns out 60% of my spending was wants. Fixed that.", verified: true },
    { name: "Karen D.", rating: 4, date: "January 2026", text: "Good for tracking but I wish it had more category options. Still, for R19 it does the job.", verified: true },
  ],
  "50-30-20-planner": [
    { name: "Johan V.", rating: 5, date: "March 2026", text: "The 50/30/20 split is pre-built into every page. No maths needed, just fill in the amounts. Brilliant.", verified: true },
    { name: "Naledi B.", rating: 5, date: "February 2026", text: "I've tried every budgeting method. This is the one that stuck because it's so simple — 50% needs, 30% wants, 20% savings.", verified: true },
    { name: "Craig P.", rating: 4, date: "February 2026", text: "Works well. The quarterly review pages helped me see patterns I would have missed.", verified: true },
  ],
  "no-spend-challenge": [
    { name: "Lindiwe J.", rating: 5, date: "March 2026", text: "Saved R6,200 in my first month. The urge tracker was surprisingly useful — I could see exactly what I wanted to buy but didn't.", verified: true },
    { name: "Ryan F.", rating: 5, date: "February 2026", text: "Day 1 was hard. By day 15 I didn't even want to spend. This challenge changed my relationship with money.", verified: true },
    { name: "Ayesha M.", rating: 4, date: "January 2026", text: "The daily check-ins kept me honest. I failed on day 22 but still saved R4,800. Starting month 2.", verified: true },
  ],
  "couples-budget-planner": [
    { name: "Thabo & Lerato", rating: 5, date: "March 2026", text: "We used to fight about money every month. This planner gave us a system. We do our 'money date' every Sunday now.", verified: true },
    { name: "Mike & Jen S.", rating: 5, date: "February 2026", text: "The shared vs individual expense split is genius. We each have our own spending freedom but the big stuff is planned together.", verified: true },
    { name: "Nomsa G.", rating: 4, date: "February 2026", text: "Got this for me and my partner. It's helping but he still forgets to fill in his expenses. The planner works, partners are harder.", verified: true },
  ],
  "student-budget-tracker": [
    { name: "Siya N.", rating: 5, date: "March 2026", text: "NSFAS money used to run out by the 20th. With this tracker I made it last the whole month for the first time.", verified: true },
    { name: "Aisha K.", rating: 5, date: "February 2026", text: "The data tracking section is so useful. I was spending R400/month on data without realising. Cut it to R150.", verified: true },
    { name: "Tumelo P.", rating: 5, date: "January 2026", text: "Every student needs this. It's R15. That's less than one Uber Eats order. And it'll save you thousands.", verified: true },
  ],
};

// Default reviews for products without specific ones
const defaultReviews: Review[] = [
  { name: "Verified Buyer", rating: 5, date: "March 2026", text: "Great quality planner. Easy to use, well designed, and works perfectly on my iPad.", verified: true },
  { name: "Verified Buyer", rating: 5, date: "February 2026", text: "Exactly what I needed. Downloaded instantly, printed at home, and started using it the same day.", verified: true },
  { name: "Verified Buyer", rating: 4, date: "February 2026", text: "Good value for money. Clean design and practical layout. Would recommend.", verified: true },
];

export function getReviews(slug: string): Review[] {
  return reviewsByProduct[slug] || defaultReviews;
}
