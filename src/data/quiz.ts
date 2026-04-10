export interface QuizQuestion {
  id: number;
  question: string;
  options: { label: string; value: string }[];
}

export const quizQuestions: QuizQuestion[] = [
  {
    id: 1,
    question: "What's your biggest money struggle right now?",
    options: [
      { label: "I don't know where my money goes", value: "tracking" },
      { label: "I have debt I want to pay off", value: "debt" },
      { label: "I can't seem to save anything", value: "saving" },
      { label: "All of the above, honestly", value: "everything" },
    ],
  },
  {
    id: 2,
    question: "Have you tried budgeting before?",
    options: [
      { label: "Never — this is my first time", value: "never" },
      { label: "Yes, but I gave up after a few days", value: "tried" },
      { label: "I've tried apps but they don't stick", value: "apps" },
      { label: "I budget sometimes but not consistently", value: "inconsistent" },
    ],
  },
  {
    id: 3,
    question: "How do you prefer to plan?",
    options: [
      { label: "Writing things down on paper", value: "paper" },
      { label: "On my iPad or tablet", value: "tablet" },
      { label: "On my computer", value: "computer" },
      { label: "I'll use whatever works", value: "flexible" },
    ],
  },
  {
    id: 4,
    question: "How committed are you to sorting your finances?",
    options: [
      { label: "I just want to dip my toes in", value: "casual" },
      { label: "I'm ready to give it a proper go", value: "ready" },
      { label: "I'm dead serious — I need a full system", value: "serious" },
      { label: "I want to start small and build up", value: "gradual" },
    ],
  },
];

export interface QuizResult {
  title: string;
  description: string;
  recommendedSlug: string;
  recommendedName: string;
}

export function getQuizResult(answers: Record<number, string>): QuizResult {
  const struggle = answers[1];
  const commitment = answers[4];

  if (commitment === "casual" || commitment === "gradual") {
    return {
      title: "Start with the basics",
      description:
        "You're not looking to overhaul everything overnight — and that's smart. The 30-Day Budget Tracker is the perfect starting point. Track your spending for one month and see exactly where your rands are going.",
      recommendedSlug: "30-day-budget-tracker",
      recommendedName: "30-Day Budget Tracker",
    };
  }

  if (struggle === "debt") {
    return {
      title: "Let's tackle that debt",
      description:
        "Debt can feel overwhelming, but the snowball method works. Start with your smallest debt, pay it off, then roll that payment into the next one. The Debt Snowball Tracker makes it visual and satisfying.",
      recommendedSlug: "debt-snowball-tracker",
      recommendedName: "Debt Snowball Tracker",
    };
  }

  if (struggle === "everything" || commitment === "serious") {
    return {
      title: "You need the full system",
      description:
        "You're ready to take control of everything — budgeting, debt, savings, and expenses. The Complete Finance Bundle gives you every tool you need in one package, and saves you money compared to buying individually.",
      recommendedSlug: "complete-finance-bundle",
      recommendedName: "Complete Finance Bundle",
    };
  }

  if (struggle === "tracking") {
    return {
      title: "Let's find out where your money goes",
      description:
        "The first step to getting your finances sorted is knowing where your money actually goes. The Monthly Budget Planner Bundle gives you a full year of tracking so you can build the habit properly.",
      recommendedSlug: "monthly-budget-bundle",
      recommendedName: "Monthly Budget Planner Bundle",
    };
  }

  return {
    title: "Start with the basics",
    description:
      "Based on your answers, the 30-Day Budget Tracker is the best place to start. It's simple, practical, and designed to help you build the habit of tracking your money.",
    recommendedSlug: "30-day-budget-tracker",
    recommendedName: "30-Day Budget Tracker",
  };
}
