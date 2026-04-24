#!/usr/bin/env python3
"""Write 20 new video script JSON files."""
import json
from pathlib import Path

OUT = Path(__file__).parent / "video-scripts"

scripts = {

"car-insurance": {
  "title": "You're Paying Too Much For Car Insurance",
  "script": [
    ["s01", "Most South Africans are overpaying for car insurance by thousands of rands a year."],
    ["s02", "You took the first quote. You never shopped around."],
    ["s03", "And your insurer increased your premium quietly every single year."],
    ["s04", "A 2019 car is not worth what it was in 2019. But your premium acts like it is."],
    ["s05", "Call three insurers today. Same car. Same cover."],
    ["s06", "The difference can be 800 rand a month."],
    ["s07", "That's 9,600 rand a year you're throwing away."],
    ["s08", "Also. Third party is not always cheaper once you factor in an accident."],
    ["s09", "Excess waiver. No-claims bonus. Named driver discount. You're probably missing all of them."],
    ["s10", "Phone your broker. Or go online. It takes 20 minutes."],
    ["s11", "9,600 rand is a holiday. Or three months of groceries."]
  ],
  "scenes": [
    ["s01", "looking stressed holding a car insurance bill, shocked expression. Dark kitchen table.", "YOU'RE PAYING TOO MUCH FOR CAR INSURANCE", "zoom_in"],
    ["s02", "signing first insurance document without reading it, rushed expression. Office setting.", "YOU TOOK THE FIRST QUOTE YOU NEVER SHOPPED AROUND", "pan_up"],
    ["s03", "insurance company sending another letter, premium going up. Mailbox scene.", "YOUR INSURER INCREASES YOUR PREMIUM QUIETLY EVERY YEAR", "pan_down"],
    ["s04", "looking at old car parked outside, comparing it to the bill. Confused expression.", "A 2019 CAR IS NOT WORTH WHAT IT WAS IN 2019", "zoom_in"],
    ["s05", "on phone comparing quotes, laptop open with multiple tabs. Determined expression.", "CALL THREE INSURERS TODAY SAME CAR SAME COVER", "pan_up"],
    ["s06", "showing two quotes side by side, dramatic difference visible. Shocked expression.", "THE DIFFERENCE CAN BE 800 RAND A MONTH", "zoom_in"],
    ["s07", "money flying out of wallet representing yearly waste. Dark background.", "THAT'S 9,600 RAND A YEAR YOU'RE THROWING AWAY", "pan_down"],
    ["s08", "looking at car accident scene, worried about excess payment. Street setting.", "THIRD PARTY IS NOT ALWAYS CHEAPER AFTER AN ACCIDENT", "zoom_in"],
    ["s09", "reading insurance policy fine print, discovering missed discounts. Home setting.", "EXCESS WAIVER NO-CLAIMS BONUS YOU'RE MISSING ALL OF THEM", "pan_up"],
    ["s10", "on laptop comparing insurance quotes online, confident and calm. Warm home office.", "PHONE YOUR BROKER GO ONLINE IT TAKES 20 MINUTES", "zoom_in"],
    ["s11", "celebrating with saved money, imagining a holiday or groceries. Golden warm glow.", "9,600 RAND IS A HOLIDAY OR THREE MONTHS OF GROCERIES", "pan_down"]
  ],
  "description": "you're overpaying for car insurance and don't even know it. here's how to fix it. #money #southafrica #finance #rands #moneytok #insurance #carbills"
},

"bank-fees": {
  "title": "Your Bank Is Quietly Stealing From You",
  "script": [
    ["s01", "Your bank is charging you every single month and you've stopped noticing."],
    ["s02", "Monthly account fee. Card fee. ATM withdrawal fee. Notification fee."],
    ["s03", "Some South Africans pay over 400 rand a month just in bank charges."],
    ["s04", "That's 4,800 rand a year. For the privilege of keeping your own money."],
    ["s05", "Check your bank statement right now. Search for 'fees'."],
    ["s06", "Capitec charges around 7 rand a month for a transaction account."],
    ["s07", "TymeBank is free. Bank Zero is free. Discovery Bank has zero fees on the right plan."],
    ["s08", "Most people stay with ABSA or Standard Bank out of habit. Habit is expensive."],
    ["s09", "Switching banks takes one afternoon and saves you thousands."],
    ["s10", "Your bank is not your friend. It's a business. Treat it like one."],
    ["s11", "4,800 rand a year back in your pocket. Just for switching."]
  ],
  "scenes": [
    ["s01", "checking phone banking app, seeing list of fees. Dark room, shocked expression.", "YOUR BANK IS QUIETLY STEALING FROM YOU", "zoom_in"],
    ["s02", "list of bank fees appearing one by one on screen. Character counting them.", "MONTHLY FEE CARD FEE ATM FEE NOTIFICATION FEE", "pan_up"],
    ["s03", "bank statement showing over 400 rand in fees. Horrified expression.", "SOME SOUTH AFRICANS PAY OVER 400 RAND A MONTH IN BANK CHARGES", "pan_down"],
    ["s04", "calculator showing 4800 rand annual fees. Money disappearing.", "THAT'S 4,800 RAND A YEAR TO KEEP YOUR OWN MONEY", "zoom_in"],
    ["s05", "scrolling through bank statement on phone, highlighting fees. Focused expression.", "CHECK YOUR BANK STATEMENT RIGHT NOW SEARCH FOR FEES", "pan_up"],
    ["s06", "Capitec card in hand, looking relieved. R7 fee displayed.", "CAPITEC CHARGES AROUND 7 RAND A MONTH", "zoom_in"],
    ["s07", "showing three banking apps on phone screen, zero fee options. Satisfied.", "TYMEBANK IS FREE BANK ZERO IS FREE DISCOVERY HAS ZERO FEES", "pan_down"],
    ["s08", "old bank card gathering dust, habit keeping him stuck. Resigned expression.", "MOST PEOPLE STAY OUT OF HABIT HABIT IS EXPENSIVE", "zoom_in"],
    ["s09", "walking into bank to switch accounts, confident stride. Bright afternoon.", "SWITCHING BANKS TAKES ONE AFTERNOON", "pan_up"],
    ["s10", "standing outside bank building, realising it's just a business. Determined look.", "YOUR BANK IS NOT YOUR FRIEND IT'S A BUSINESS", "zoom_in"],
    ["s11", "counting saved money at desk, warm golden glow, celebrating small win.", "4,800 RAND A YEAR BACK IN YOUR POCKET JUST FOR SWITCHING", "pan_down"]
  ],
  "description": "your bank is charging you thousands a year and you don't even realise. here's what to do. #money #southafrica #finance #rands #moneytok #bankfees #capitec"
},

"petrol-budget": {
  "title": "Petrol Is Eating Your Salary",
  "script": [
    ["s01", "Petrol is one of the biggest budget killers in South Africa and nobody talks about it."],
    ["s02", "The average South African spends 3,000 to 5,000 rand a month just on fuel."],
    ["s03", "That's 60,000 rand a year. Going straight into the tank."],
    ["s04", "And every time the fuel price goes up, your salary doesn't."],
    ["s05", "Here's what nobody tells you. Your route costs money. Your driving style costs money."],
    ["s06", "Aggressive acceleration burns 20% more fuel. Smooth driving saves you hundreds."],
    ["s07", "Carpooling with one colleague cuts your fuel bill in half immediately."],
    ["s08", "Fill up on Wednesdays before a price increase. Never on a weekend at the highway."],
    ["s09", "Track your monthly fuel spend for 30 days. You will be shocked."],
    ["s10", "Small changes. Real money. Back in your pocket every month."]
  ],
  "scenes": [
    ["s01", "at petrol station filling up, watching meter climb higher and higher. Worried face.", "PETROL IS EATING YOUR SALARY", "zoom_in"],
    ["s02", "calculating fuel costs on phone, big number appearing. Dark car interior.", "THE AVERAGE SOUTH AFRICAN SPENDS 3,000 TO 5,000 RAND A MONTH ON FUEL", "pan_up"],
    ["s03", "money falling into a petrol tank, disappearing. Dramatic visual.", "THAT'S 60,000 RAND A YEAR STRAIGHT INTO THE TANK", "pan_down"],
    ["s04", "watching fuel price board increase at station. Frustrated expression.", "EVERY TIME FUEL GOES UP YOUR SALARY DOESN'T", "zoom_in"],
    ["s05", "sitting in traffic on highway, thinking about costs. Urban SA setting.", "YOUR ROUTE COSTS MONEY YOUR DRIVING STYLE COSTS MONEY", "pan_up"],
    ["s06", "aggressive driving vs smooth driving comparison. Dashboard showing fuel gauge.", "SMOOTH DRIVING SAVES YOU HUNDREDS A MONTH", "zoom_in"],
    ["s07", "carpooling with colleague, both laughing, splitting costs. Morning commute.", "CARPOOLING WITH ONE COLLEAGUE CUTS YOUR FUEL BILL IN HALF", "pan_down"],
    ["s08", "filling up at petrol station mid-week, smart timing. Satisfied expression.", "FILL UP ON WEDNESDAYS BEFORE A PRICE INCREASE", "zoom_in"],
    ["s09", "tracking fuel spend in notebook or app. Shocked but determined.", "TRACK YOUR MONTHLY FUEL SPEND FOR 30 DAYS", "pan_up"],
    ["s10", "counting saved money from fuel savings. Warm golden home setting. Smiling.", "SMALL CHANGES REAL MONEY BACK IN YOUR POCKET EVERY MONTH", "zoom_in"]
  ],
  "description": "petrol is silently eating your salary every month. here's how to fight back. #money #southafrica #finance #rands #petrol #fuelprices #moneytok"
},

"crypto-trap": {
  "title": "You're Going To Lose Your Money In Crypto",
  "script": [
    ["s01", "Your friend told you about a crypto that's going to 10x."],
    ["s02", "So you put in 5,000 rand. And watched it drop 60% in a week."],
    ["s03", "This is not investing. This is gambling. With extra steps."],
    ["s04", "Bitcoin is down 80% from its peak. Twice in the last five years."],
    ["s05", "Most altcoins are now worth zero. The people who got rich sold it to you."],
    ["s06", "The influencer promoting the coin? Got paid to promote it. Already sold."],
    ["s07", "If someone guarantees returns in crypto, they are lying. Period."],
    ["s08", "If you want exposure to crypto, put 5% max. Money you can lose completely."],
    ["s09", "The boring stuff wins. Index funds. Tax free savings. Compound interest."],
    ["s10", "Your future self will thank you for being boring with money."]
  ],
  "scenes": [
    ["s01", "friend showing crypto chart on phone, excited expression. Dark setting, late night.", "YOUR FRIEND TOLD YOU ABOUT A CRYPTO GOING TO 10X", "zoom_in"],
    ["s02", "watching crypto portfolio crash on phone screen. Devastated expression.", "YOU WATCHED IT DROP 60% IN A WEEK", "pan_down"],
    ["s03", "at casino slot machine, same expression as watching crypto. Dark comparison.", "THIS IS NOT INVESTING THIS IS GAMBLING WITH EXTRA STEPS", "zoom_in"],
    ["s04", "Bitcoin price chart showing massive drop. Character staring at screen.", "BITCOIN DOWN 80% FROM ITS PEAK TWICE IN FIVE YEARS", "pan_up"],
    ["s05", "altcoin going to zero on chart. Empty wallet. Shocked.", "MOST ALTCOINS ARE NOW WORTH ZERO", "zoom_in"],
    ["s06", "influencer on phone screen promoting coin. Character realising he was tricked.", "THE INFLUENCER PROMOTING IT GOT PAID AND ALREADY SOLD", "pan_down"],
    ["s07", "someone promising guaranteed crypto returns. Warning sign flashing.", "GUARANTEED RETURNS IN CRYPTO MEANS THEY ARE LYING", "zoom_in"],
    ["s08", "allocating only small portion of budget to crypto. Controlled, calm expression.", "PUT 5% MAX MONEY YOU CAN LOSE COMPLETELY", "pan_up"],
    ["s09", "looking at index fund growth chart, steady and reliable. Warm office setting.", "INDEX FUNDS TAX FREE SAVINGS COMPOUND INTEREST WIN", "zoom_in"],
    ["s10", "older version of character relaxing with financial security. Golden warm glow.", "YOUR FUTURE SELF WILL THANK YOU FOR BEING BORING WITH MONEY", "pan_down"]
  ],
  "description": "crypto made a lot of people broke. don't be one of them. #money #southafrica #finance #rands #crypto #moneytok #investing"
},

"tax-rebate": {
  "title": "SARS Owes You Money And You Don't Know It",
  "script": [
    ["s01", "SARS owes millions of South Africans money right now."],
    ["s02", "And most of them have no idea."],
    ["s03", "If you earn a salary, your employer deducts tax every month."],
    ["s04", "But if you have medical aid. Or a retirement annuity. Or home office expenses."],
    ["s05", "You are probably owed a refund."],
    ["s06", "The average SARS refund is between 3,000 and 8,000 rand."],
    ["s07", "Filing season opens in July. Takes 30 minutes online."],
    ["s08", "You need your IRP5 from your employer. Your medical aid certificate. Your RA statement."],
    ["s09", "SARS eFiling is free. A tax practitioner charges between 500 and 2,000 rand."],
    ["s10", "Most people leave this money on the table every single year."],
    ["s11", "Go claim what is yours."]
  ],
  "scenes": [
    ["s01", "SARS logo on screen with money behind it. Character looking confused.", "SARS OWES YOU MONEY AND YOU DON'T KNOW IT", "zoom_in"],
    ["s02", "character completely unaware, going about daily life while money sits unclaimed.", "MOST SOUTH AFRICANS HAVE NO IDEA", "pan_up"],
    ["s03", "payslip showing PAYE deduction every month. Dark office setting.", "YOUR EMPLOYER DEDUCTS TAX EVERY MONTH", "pan_down"],
    ["s04", "medical aid card, RA statement, home office in background. All rebate triggers.", "MEDICAL AID RETIREMENT ANNUITY HOME OFFICE EXPENSES", "zoom_in"],
    ["s05", "tax refund notification appearing on phone. Eyes lighting up.", "YOU ARE PROBABLY OWED A REFUND", "pan_up"],
    ["s06", "calculator showing 3000 to 8000 rand refund. Shocked happy expression.", "AVERAGE SARS REFUND IS 3,000 TO 8,000 RAND", "zoom_in"],
    ["s07", "calendar showing July, character filing online. Relaxed home setting.", "FILING SEASON OPENS JULY TAKES 30 MINUTES ONLINE", "pan_down"],
    ["s08", "gathering documents: IRP5, medical certificate, RA statement. Organised desk.", "YOU NEED YOUR IRP5 MEDICAL AID CERTIFICATE RA STATEMENT", "zoom_in"],
    ["s09", "eFiling website on laptop. Free option highlighted. Confident expression.", "SARS EFILING IS FREE AND TAKES 30 MINUTES", "pan_up"],
    ["s10", "money left on table year after year, literally and metaphorically.", "MOST PEOPLE LEAVE THIS MONEY ON THE TABLE EVERY YEAR", "zoom_in"],
    ["s11", "submitting tax return, getting refund notification, celebrating. Warm golden light.", "GO CLAIM WHAT IS YOURS", "pan_down"]
  ],
  "description": "SARS is sitting on your money and waiting for you to ask for it back. #money #southafrica #finance #rands #sars #taxreturn #moneytok"
},

"side-hustle": {
  "title": "One Income Is Not Enough Anymore",
  "script": [
    ["s01", "One salary is not enough anymore. Full stop."],
    ["s02", "Inflation is at 5%. Your raise was 3%. You are getting poorer every year."],
    ["s03", "The people getting ahead have multiple income streams."],
    ["s04", "You don't need a second job. You need a second income."],
    ["s05", "Sell something. Teach something. Fix something."],
    ["s06", "Your phone has a camera. Your car is an asset. Your skills have value."],
    ["s07", "Uber. Bolt. Airbnb your spare room. Sell on Takealot. Tutor matric kids."],
    ["s08", "Even 2,000 rand extra a month is 24,000 rand a year."],
    ["s09", "24,000 rand is an emergency fund. It's a holiday. It's a year of school fees."],
    ["s10", "The best time to start was last year. Second best time is today."]
  ],
  "scenes": [
    ["s01", "looking at single payslip, stressed, bills piling up around him. Dark kitchen.", "ONE SALARY IS NOT ENOUGH ANYMORE FULL STOP", "zoom_in"],
    ["s02", "inflation graph going up, salary staying flat. Concerned expression.", "INFLATION AT 5% YOUR RAISE WAS 3% YOU'RE GETTING POORER", "pan_up"],
    ["s03", "successful person with multiple income streams on screen. Motivated expression.", "PEOPLE GETTING AHEAD HAVE MULTIPLE INCOME STREAMS", "pan_down"],
    ["s04", "two streams of money flowing in, not one. Financial concept visual.", "YOU DON'T NEED A SECOND JOB YOU NEED A SECOND INCOME", "zoom_in"],
    ["s05", "brainstorming side hustle ideas on paper. Creative home setting.", "SELL SOMETHING TEACH SOMETHING FIX SOMETHING", "pan_up"],
    ["s06", "phone camera, car keys, laptop with skills. Assets all around him.", "YOUR PHONE YOUR CAR YOUR SKILLS ALL HAVE VALUE", "zoom_in"],
    ["s07", "Uber app, Airbnb listing, Takealot seller page on phone. Multiple options.", "UBER AIRBNB SPARE ROOM SELL ON TAKEALOT TUTOR MATRIC KIDS", "pan_down"],
    ["s08", "calculator showing 2000 x 12 = 24000. Simple math, big impact.", "EVEN 2,000 RAND EXTRA A MONTH IS 24,000 RAND A YEAR", "zoom_in"],
    ["s09", "imagining what 24,000 rand can do: emergency fund, holiday, school fees.", "24,000 RAND IS AN EMERGENCY FUND A HOLIDAY A YEAR OF SCHOOL FEES", "pan_up"],
    ["s10", "starting side hustle on laptop, determined expression. Warm golden light.", "THE BEST TIME TO START WAS LAST YEAR SECOND BEST IS TODAY", "zoom_in"]
  ],
  "description": "one income in 2026 South Africa is a financial risk. here's what to do about it. #money #southafrica #finance #rands #sidehustle #moneytok #makemoney"
},

"retirement-late": {
  "title": "Starting Retirement Savings At 40 Is Already Too Late",
  "script": [
    ["s01", "If you're 30 and haven't started saving for retirement, you are behind."],
    ["s02", "100 rand a day from age 25. At 10% returns. You retire with 6.5 million rand."],
    ["s03", "Start the same thing at 35. You retire with 3.5 million. Half as much."],
    ["s04", "Start at 45. You retire with 1.1 million. A third."],
    ["s05", "That's the brutal math of compound interest working against you."],
    ["s06", "Your employer probably offers a pension fund. Are you contributing the maximum?"],
    ["s07", "A retirement annuity gives you a tax deduction right now. You are leaving free money behind."],
    ["s08", "You don't need a financial advisor to start. Just start."],
    ["s09", "Sygnia, 10X, Easy Equities. Low fees. Long term. Automatic debit."],
    ["s10", "Every year you wait costs you more than a year. It costs you compound growth."],
    ["s11", "Start today. Even 500 rand a month."]
  ],
  "scenes": [
    ["s01", "30-year-old looking at empty retirement account on phone. Concerned expression.", "IF YOU'RE 30 AND HAVEN'T STARTED SAVING YOU ARE BEHIND", "zoom_in"],
    ["s02", "compound growth chart from age 25, massive wealth building. Warm golden glow.", "100 RAND A DAY FROM AGE 25 AT 10% YOU RETIRE WITH 6.5 MILLION", "pan_up"],
    ["s03", "same chart but starting at 35, much lower result. Stark comparison.", "START AT 35 YOU RETIRE WITH 3.5 MILLION HALF AS MUCH", "pan_down"],
    ["s04", "starting at 45, even lower bar on chart. Worried older version of character.", "START AT 45 YOU RETIRE WITH 1.1 MILLION A THIRD", "zoom_in"],
    ["s05", "compound interest formula on blackboard, time value of money concept.", "THAT'S THE BRUTAL MATH OF COMPOUND INTEREST AGAINST YOU", "pan_up"],
    ["s06", "employer pension fund documents on desk, contribution box unchecked.", "YOUR EMPLOYER OFFERS A PENSION FUND ARE YOU MAXING IT", "zoom_in"],
    ["s07", "tax refund document and retirement annuity certificate. Free money concept.", "RETIREMENT ANNUITY GIVES YOU A TAX DEDUCTION RIGHT NOW", "pan_down"],
    ["s08", "opening retirement savings app on phone without advisor. Simple and direct.", "YOU DON'T NEED A FINANCIAL ADVISOR TO START JUST START", "zoom_in"],
    ["s09", "low-fee investment platform on screen, simple setup. Confident expression.", "SYGNIA 10X EASY EQUITIES LOW FEES LONG TERM AUTO DEBIT", "pan_up"],
    ["s10", "calendar with years crossing off, each year costing more than the last.", "EVERY YEAR YOU WAIT COSTS YOU MORE THAN A YEAR", "zoom_in"],
    ["s11", "setting up first retirement debit order, golden warm glow, future secured.", "START TODAY EVEN 500 RAND A MONTH", "pan_down"]
  ],
  "description": "compound interest is either your best friend or worst enemy. start now not later. #money #southafrica #finance #rands #retirement #investing #moneytok"
},

"payday-loans": {
  "title": "Cash Loan Companies Are Destroying South Africans",
  "script": [
    ["s01", "African Bank. Capfin. Wonga. They are not helping you. They are trapping you."],
    ["s02", "A 5,000 rand loan at 28% interest over 24 months costs you 8,400 rand back."],
    ["s03", "You borrowed 5,000. You paid back 8,400. They made 3,400 off you."],
    ["s04", "And the moment you take one loan, they offer you another."],
    ["s05", "Then you're paying loan A with loan B. Then loan B with loan C."],
    ["s06", "This is called a debt spiral. Millions of South Africans are stuck in it right now."],
    ["s07", "Before you take a loan, ask yourself one question. What changes after this loan?"],
    ["s08", "If the answer is nothing, don't take it."],
    ["s09", "If you're already stuck, debt review or a consolidation loan can help."],
    ["s10", "The way out is less than the way in. But there is a way out."]
  ],
  "scenes": [
    ["s01", "cash loan company storefronts on a South African street. Character walking past.", "CASH LOAN COMPANIES ARE NOT HELPING YOU THEY ARE TRAPPING YOU", "zoom_in"],
    ["s02", "loan agreement showing 5000 borrowed and 8400 repayable. Shocked expression.", "A 5,000 RAND LOAN AT 28% COSTS YOU 8,400 RAND BACK", "pan_up"],
    ["s03", "calculator showing profit the lender makes. Character realising the trap.", "YOU BORROWED 5,000 THEY MADE 3,400 OFF YOU", "pan_down"],
    ["s04", "lender offering another loan the moment first is taken. Predatory smile.", "THE MOMENT YOU TAKE ONE LOAN THEY OFFER ANOTHER", "zoom_in"],
    ["s05", "domino effect of loan A to B to C. Debt snowball getting bigger.", "PAYING LOAN A WITH LOAN B THEN LOAN B WITH LOAN C", "pan_up"],
    ["s06", "debt spiral graphic. Millions of South Africans trapped. Dark scene.", "THIS IS A DEBT SPIRAL MILLIONS ARE STUCK IN IT RIGHT NOW", "zoom_in"],
    ["s07", "thinking deeply before signing loan agreement. Pause moment. Dark setting.", "BEFORE YOU TAKE A LOAN ASK WHAT CHANGES AFTER THIS LOAN", "pan_down"],
    ["s08", "putting pen down, deciding not to sign. Empowered refusal.", "IF THE ANSWER IS NOTHING DON'T TAKE IT", "zoom_in"],
    ["s09", "meeting with debt counsellor, consolidation documents on table. Hopeful.", "DEBT REVIEW OR CONSOLIDATION LOAN CAN HELP IF YOU'RE STUCK", "pan_up"],
    ["s10", "walking out into sunlight, financial freedom ahead. Warm golden glow.", "THE WAY OUT IS HARDER BUT THERE IS A WAY OUT", "zoom_in"]
  ],
  "description": "cash loan companies are designed to trap you in debt forever. know the truth. #money #southafrica #finance #rands #debt #loans #moneytok"
},

"sneaker-culture": {
  "title": "R3000 Sneakers Are Keeping You Broke",
  "script": [
    ["s01", "You spent 3,000 rand on sneakers."],
    ["s02", "You have no emergency fund."],
    ["s03", "You have no savings."],
    ["s04", "But you have clean Jordans."],
    ["s05", "This is the trap. Looking rich. Being broke."],
    ["s06", "Sneaker culture in South Africa is a R10 billion industry built on insecurity."],
    ["s07", "Nobody cares about your shoes as much as you think they do."],
    ["s08", "The people you're trying to impress are also broke. They're also impressing nobody."],
    ["s09", "R3,000 invested every year from age 22. By 40 you have over 200,000 rand."],
    ["s10", "200,000 rand or a cupboard full of shoes you don't wear anymore."],
    ["s11", "You choose."]
  ],
  "scenes": [
    ["s01", "buying expensive sneakers at a shoe store, smiling. Spending money.", "YOU SPENT 3,000 RAND ON SNEAKERS", "zoom_in"],
    ["s02", "checking bank account with zero savings. Contrast moment. Dark room.", "YOU HAVE NO EMERGENCY FUND", "pan_down"],
    ["s03", "empty savings account on phone screen. Sinking feeling.", "YOU HAVE NO SAVINGS", "pan_up"],
    ["s04", "looking down at fresh clean sneakers, proud but hollow feeling.", "BUT YOU HAVE CLEAN JORDANS", "zoom_in"],
    ["s05", "walking around looking wealthy, but empty pockets behind the scenes.", "LOOKING RICH BEING BROKE THAT'S THE TRAP", "pan_down"],
    ["s06", "sneaker store with long queue, South African setting. People spending big.", "SNEAKER CULTURE IS A R10 BILLION INDUSTRY BUILT ON INSECURITY", "zoom_in"],
    ["s07", "people walking by, not noticing shoes at all. Reality check moment.", "NOBODY CARES ABOUT YOUR SHOES AS MUCH AS YOU THINK", "pan_up"],
    ["s08", "two broke people trying to impress each other. Ironic scene.", "THE PEOPLE YOU'RE IMPRESSING ARE ALSO BROKE", "zoom_in"],
    ["s09", "investment chart showing 3000 a year growing to 200,000. Warm golden glow.", "R3,000 INVESTED YEARLY FROM AGE 22 GROWS TO 200,000 BY 40", "pan_up"],
    ["s10", "old cupboard full of unworn shoes vs bank account with 200k. Stark choice.", "200,000 RAND OR A CUPBOARD FULL OF SHOES YOU DON'T WEAR", "zoom_in"],
    ["s11", "making the smart choice, investing instead. Confident future-focused look.", "YOU CHOOSE", "pan_down"]
  ],
  "description": "sneaker culture is one of the biggest wealth traps in South Africa. let's talk about it. #money #southafrica #finance #rands #sneakers #moneytok #broke"
},

"airbnb-holiday": {
  "title": "You Can't Afford That Holiday",
  "script": [
    ["s01", "You booked a holiday you can't afford."],
    ["s02", "You put it on credit. Or a personal loan. Or buy now pay later."],
    ["s03", "And you came back more broke than when you left."],
    ["s04", "A 10,000 rand holiday on a credit card at 22% interest takes 18 months to pay off."],
    ["s05", "And costs you 13,000 rand by the time it's done."],
    ["s06", "A holiday you're still paying for long after you've forgotten the trip."],
    ["s07", "Save for the holiday first. Then go."],
    ["s08", "200 rand a week for a year is 10,400 rand. Cash. No interest. No debt."],
    ["s09", "Or go local. The Western Cape. The Drakensberg. Mozambique is cheaper than Bali."],
    ["s10", "Experiences should enrich your life. Not enslave your future self to debt."]
  ],
  "scenes": [
    ["s01", "packing bags excitedly for holiday. Credit card prominently visible.", "YOU BOOKED A HOLIDAY YOU CAN'T AFFORD", "zoom_in"],
    ["s02", "swiping credit card at airport check-in. Smile hiding worry.", "YOU PUT IT ON CREDIT OR BUY NOW PAY LATER", "pan_up"],
    ["s03", "coming back from holiday, looking at bank account. More broke than before.", "YOU CAME BACK MORE BROKE THAN WHEN YOU LEFT", "pan_down"],
    ["s04", "credit card statement for holiday showing interest accumulating. Dark kitchen.", "A 10,000 RAND HOLIDAY AT 22% TAKES 18 MONTHS TO PAY OFF", "zoom_in"],
    ["s05", "total cost calculator showing 13,000 rand for a 10,000 rand trip.", "IT COSTS YOU 13,000 RAND BY THE TIME YOU'RE DONE", "pan_up"],
    ["s06", "holiday memories faded but debt still on statement months later.", "A HOLIDAY YOU'RE PAYING FOR LONG AFTER YOU FORGOT THE TRIP", "zoom_in"],
    ["s07", "putting holiday money into savings jar first. Disciplined approach.", "SAVE FOR THE HOLIDAY FIRST THEN GO", "pan_down"],
    ["s08", "weekly savings of 200 rand adding up to 10,400. Simple calendar visual.", "200 RAND A WEEK FOR A YEAR IS 10,400 RAND CASH NO INTEREST", "zoom_in"],
    ["s09", "road trip in South Africa, Western Cape scenery, beautiful and affordable.", "GO LOCAL DRAKENSBERG WESTERN CAPE MOZAMBIQUE IS CHEAPER THAN BALI", "pan_up"],
    ["s10", "enjoying earned holiday with no financial stress. Warm golden sunset freedom.", "EXPERIENCES SHOULD ENRICH YOUR LIFE NOT ENSLAVE YOUR FUTURE", "zoom_in"]
  ],
  "description": "putting a holiday on credit is one of the most expensive mistakes you can make. #money #southafrica #finance #rands #holiday #moneytok #debt"
},

"social-media-flex": {
  "title": "You're Spending Money To Look Rich On Social Media",
  "script": [
    ["s01", "You ordered that meal because it looked good on Instagram."],
    ["s02", "You bought that outfit for the photo. Not to wear again."],
    ["s03", "You drove to that spot just for the content."],
    ["s04", "This is called performative spending. And it is making you broke."],
    ["s05", "South Africans spend an estimated 15% of their income on appearance-based purchases."],
    ["s06", "Things bought not for the thing. But for how it makes them look online."],
    ["s07", "The algorithm rewards fake rich. Real wealth is invisible. It sits in accounts."],
    ["s08", "Nobody posts their savings account balance. But that's where real wealth lives."],
    ["s09", "Next time you're about to buy something. Ask yourself. Would I buy this if nobody could see it?"],
    ["s10", "If the answer is no. Put it back."]
  ],
  "scenes": [
    ["s01", "ordering expensive food and immediately taking phone photo before eating.", "YOU ORDERED THAT MEAL BECAUSE IT LOOKED GOOD ON INSTAGRAM", "zoom_in"],
    ["s02", "buying outfit, wearing it once for photo, never again. Closet full of once-worn.", "YOU BOUGHT THAT OUTFIT FOR THE PHOTO NOT TO WEAR AGAIN", "pan_up"],
    ["s03", "driving to a scenic spot just to take content. Phone out immediately on arrival.", "YOU DROVE THERE JUST FOR THE CONTENT", "pan_down"],
    ["s04", "spending money, checking likes, dopamine hit. Dark addictive loop.", "THIS IS PERFORMATIVE SPENDING AND IT IS MAKING YOU BROKE", "zoom_in"],
    ["s05", "stat on screen: 15% of income on appearance-based purchases. Shocking.", "SOUTH AFRICANS SPEND 15% OF INCOME ON HOW THEY LOOK ONLINE", "pan_up"],
    ["s06", "buying things for how they look not for function or joy. Empty feeling.", "THINGS BOUGHT NOT FOR THE THING BUT FOR HOW IT LOOKS", "zoom_in"],
    ["s07", "algorithm showing fake rich content. Real wealth hidden in bank accounts.", "THE ALGORITHM REWARDS FAKE RICH REAL WEALTH IS INVISIBLE", "pan_down"],
    ["s08", "someone's savings account balance not posted. Hidden real wealth concept.", "NOBODY POSTS THEIR SAVINGS BALANCE BUT THAT'S WHERE WEALTH LIVES", "zoom_in"],
    ["s09", "standing in shop, holding item, asking the honest question.", "WOULD I BUY THIS IF NOBODY COULD SEE IT", "pan_up"],
    ["s10", "putting item back on shelf. Walking away. Empowered choice. Golden light.", "IF THE ANSWER IS NO PUT IT BACK", "zoom_in"]
  ],
  "description": "social media is making South Africans spend money they don't have to impress people they don't like. #money #southafrica #finance #rands #socialmedia #moneytok #broke"
},

"salary-advance": {
  "title": "Salary Advances Are A Debt Trap",
  "script": [
    ["s01", "Your employer offers salary advances. Your payroll app offers early access."],
    ["s02", "Feels like free money. It is not free money."],
    ["s03", "You borrow 3,000 rand before payday."],
    ["s04", "Payday comes. 3,000 is gone before you even see it."],
    ["s05", "Now you're short again. So you advance again."],
    ["s06", "This is called chasing your tail. Millions of South Africans do it every month."],
    ["s07", "The only way out is to break the cycle once."],
    ["s08", "Take one month where you do not advance. It will be painful. Do it anyway."],
    ["s09", "Sell something. Borrow from family. Cut everything that month."],
    ["s10", "One painful month resets the whole cycle."],
    ["s11", "Freedom from your salary advance is worth more than you think."]
  ],
  "scenes": [
    ["s01", "payroll app showing salary advance option. Tempting, easy button.", "YOUR EMPLOYER OFFERS SALARY ADVANCES YOUR APP OFFERS EARLY ACCESS", "zoom_in"],
    ["s02", "free money illusion. Character smiling at advance, not seeing the trap.", "FEELS LIKE FREE MONEY IT IS NOT FREE MONEY", "pan_up"],
    ["s03", "taking 3000 rand advance, feeling relief. But trap is springing.", "YOU BORROW 3,000 RAND BEFORE PAYDAY", "pan_down"],
    ["s04", "payday arrives, 3000 already deducted before seeing salary. Devastated.", "PAYDAY COMES 3,000 GONE BEFORE YOU EVEN SEE IT", "zoom_in"],
    ["s05", "needing advance again the following month. Same cycle repeating.", "NOW YOU'RE SHORT AGAIN SO YOU ADVANCE AGAIN", "pan_up"],
    ["s06", "chasing tail metaphor. Trapped on a hamster wheel. Dark setting.", "CHASING YOUR TAIL MILLIONS OF SOUTH AFRICANS DO THIS EVERY MONTH", "zoom_in"],
    ["s07", "breaking cycle concept. One brave decision to stop. Determined face.", "THE ONLY WAY OUT IS TO BREAK THE CYCLE ONCE", "pan_down"],
    ["s08", "gritting teeth through a tough month. No advance. Hard but doable.", "ONE MONTH WITHOUT ADVANCING PAINFUL BUT DO IT ANYWAY", "zoom_in"],
    ["s09", "selling item, calling family, cutting expenses for one month.", "SELL SOMETHING BORROW FROM FAMILY CUT EVERYTHING THAT MONTH", "pan_up"],
    ["s10", "one month reset complete. Back on track. New financial starting point.", "ONE PAINFUL MONTH RESETS THE WHOLE CYCLE", "zoom_in"],
    ["s11", "living paycheck free, money arriving fresh each month. Golden freedom glow.", "FREEDOM FROM SALARY ADVANCE IS WORTH MORE THAN YOU THINK", "pan_down"]
  ],
  "description": "salary advances feel like a lifeline but they keep you trapped every single month. #money #southafrica #finance #rands #salary #moneytok #debt"
},

"stokvel-trap": {
  "title": "Your Stokvel Is Not Building Wealth",
  "script": [
    ["s01", "Stokvels are a South African tradition. But most of them are done wrong."],
    ["s02", "You contribute 500 rand a month. 10 members. 5,000 rand every month paid out."],
    ["s03", "Sounds great. But you get your 5,000 once a year. And you spend it in a week."],
    ["s04", "On food. On clothes. On things you didn't budget for."],
    ["s05", "And then next month you're back to contributing."],
    ["s06", "A stokvel is a forced savings tool. Not a wealth tool. There is a difference."],
    ["s07", "What if your stokvel invested instead of paying out?"],
    ["s08", "500 rand per member per month. Invested in an index fund for 5 years."],
    ["s09", "That R500 becomes R40,000 per person instead of a December payout."],
    ["s10", "Talk to your stokvel about investing instead of spending."],
    ["s11", "Real wealth is built slowly. Not spent quickly."]
  ],
  "scenes": [
    ["s01", "stokvel meeting in a home, friends contributing money. Warm community setting.", "STOKVELS ARE SOUTH AFRICAN TRADITION BUT MOST ARE DONE WRONG", "zoom_in"],
    ["s02", "calculating stokvel contributions and payout. Money pooling together.", "500 RAND A MONTH 10 MEMBERS 5,000 RAND PAID OUT MONTHLY", "pan_up"],
    ["s03", "receiving 5000 rand payout, excited. But spending it in one week.", "YOU GET YOUR 5,000 ONCE A YEAR AND SPEND IT IN A WEEK", "pan_down"],
    ["s04", "buying groceries, clothes, random items with stokvel money. Instant spending.", "ON FOOD ON CLOTHES ON THINGS YOU DIDN'T BUDGET FOR", "zoom_in"],
    ["s05", "contributing again next month, cycle repeating. Same position as before.", "AND NEXT MONTH YOU'RE BACK TO CONTRIBUTING", "pan_up"],
    ["s06", "savings tool vs wealth building tool comparison. Two different outcomes.", "A STOKVEL IS FORCED SAVINGS NOT WEALTH BUILDING THERE'S A DIFFERENCE", "zoom_in"],
    ["s07", "stokvel members discussing investing instead of payouts. New idea energy.", "WHAT IF YOUR STOKVEL INVESTED INSTEAD OF PAYING OUT", "pan_down"],
    ["s08", "index fund on phone screen, stokvel money going in monthly. Smart investing.", "500 RAND PER MEMBER INVESTED IN INDEX FUND FOR 5 YEARS", "zoom_in"],
    ["s09", "R40,000 per person displayed. Comparison to December payout. Shock and awe.", "THAT R500 BECOMES R40,000 EACH INSTEAD OF A DECEMBER PAYOUT", "pan_up"],
    ["s10", "stokvel members agreeing to invest together. Community wealth building.", "TALK TO YOUR STOKVEL ABOUT INVESTING INSTEAD OF SPENDING", "zoom_in"],
    ["s11", "five years later, stokvel members wealthy together. Golden warm glow.", "REAL WEALTH IS BUILT SLOWLY NOT SPENT QUICKLY", "pan_down"]
  ],
  "description": "your stokvel is keeping you in the same position every year. here's how to fix it. #money #southafrica #finance #rands #stokvel #moneytok #investing"
},

"property-myth": {
  "title": "Buying Property Is Not Always A Good Investment",
  "script": [
    ["s01", "South Africans are obsessed with buying property. And it's costing them."],
    ["s02", "You bought a house for 1.2 million rand. 20 year bond. At 11% interest."],
    ["s03", "You will pay back 2.9 million rand over 20 years."],
    ["s04", "That's 1.7 million rand in interest. That the bank keeps."],
    ["s05", "Plus rates. Plus levies. Plus maintenance. Plus transfer costs."],
    ["s06", "Your 1.2 million rand house costs closer to 3.5 million all in."],
    ["s07", "Meanwhile the stock market returns an average of 12% per year in South Africa."],
    ["s08", "Renting and investing the difference often beats buying. The maths says so."],
    ["s09", "Property can be a great investment. But it is not automatically one."],
    ["s10", "Do the full maths before you sign. Including the interest. Including everything."]
  ],
  "scenes": [
    ["s01", "couple celebrating buying a house, not realising full cost. Excitement.", "SOUTH AFRICANS ARE OBSESSED WITH PROPERTY AND IT'S COSTING THEM", "zoom_in"],
    ["s02", "bond documents showing 1.2 million at 11% over 20 years. Dark study.", "YOU BOUGHT FOR 1.2 MILLION AT 11% INTEREST OVER 20 YEARS", "pan_up"],
    ["s03", "total repayment calculated at 2.9 million. Eyes going wide.", "YOU WILL PAY BACK 2.9 MILLION RAND OVER 20 YEARS", "pan_down"],
    ["s04", "bank's interest earnings highlighted. 1.7 million to the bank.", "THAT'S 1.7 MILLION IN INTEREST THAT THE BANK KEEPS", "zoom_in"],
    ["s05", "bills piling up: rates, levies, maintenance, transfer duty. Hidden costs.", "PLUS RATES LEVIES MAINTENANCE TRANSFER COSTS", "pan_up"],
    ["s06", "true cost of property calculated at 3.5 million all in. Shocked expression.", "YOUR 1.2 MILLION HOUSE COSTS CLOSER TO 3.5 MILLION ALL IN", "zoom_in"],
    ["s07", "JSE stock market chart showing 12% average returns. Comparison moment.", "THE STOCK MARKET RETURNS 12% PER YEAR ON AVERAGE IN SOUTH AFRICA", "pan_down"],
    ["s08", "renting vs buying calculator. Investing the difference wins in many cases.", "RENTING AND INVESTING THE DIFFERENCE OFTEN BEATS BUYING", "zoom_in"],
    ["s09", "balanced view, property can work but not automatically. Thoughtful expression.", "PROPERTY CAN BE GREAT BUT IT IS NOT AUTOMATICALLY A GOOD INVESTMENT", "pan_up"],
    ["s10", "doing full financial calculation before signing. Informed confident decision.", "DO THE FULL MATHS BEFORE YOU SIGN INCLUDING EVERYTHING", "zoom_in"]
  ],
  "description": "buying property is the biggest financial decision of your life. make sure you do the real maths first. #money #southafrica #finance #rands #property #bond #moneytok"
},

"nsfas-debt": {
  "title": "NSFAS Is A Debt You Will Regret",
  "script": [
    ["s01", "NSFAS paid for your degree. Now you have to pay it back."],
    ["s02", "Most graduates don't know what they owe until they're already earning."],
    ["s03", "The average NSFAS debt is between 80,000 and 200,000 rand."],
    ["s04", "You only start paying when you earn above 30,000 rand a month."],
    ["s05", "But interest accrues the whole time. Even while you're not paying."],
    ["s06", "Graduate with a degree that earns you 15,000 rand a month. You pay nothing. But debt grows."],
    ["s07", "Log in to NSFAS and find out exactly what you owe right now."],
    ["s08", "Make a plan to pay more than the minimum once you're earning enough."],
    ["s09", "A degree without a career plan attached is just expensive paper."],
    ["s10", "Understand your debt. Understand your earning potential. Then make a plan."]
  ],
  "scenes": [
    ["s01", "graduating in cap and gown, NSFAS debt growing behind him. Bittersweet.", "NSFAS PAID FOR YOUR DEGREE NOW YOU HAVE TO PAY IT BACK", "zoom_in"],
    ["s02", "first salary slip arriving, suddenly getting NSFAS repayment letter.", "MOST GRADUATES DON'T KNOW WHAT THEY OWE UNTIL THEY'RE EARNING", "pan_up"],
    ["s03", "large debt number on screen: between 80,000 and 200,000 rand. Shocked.", "AVERAGE NSFAS DEBT IS BETWEEN 80,000 AND 200,000 RAND", "pan_down"],
    ["s04", "income threshold at 30,000 rand. Character just below it, debt still growing.", "YOU ONLY START PAYING WHEN YOU EARN ABOVE 30,000 RAND A MONTH", "zoom_in"],
    ["s05", "interest meter ticking even while not paying. Silent debt growing.", "INTEREST ACCRUES THE WHOLE TIME EVEN WHILE NOT PAYING", "pan_up"],
    ["s06", "graduate earning 15,000 rand, debt growing silently in background.", "EARNING 15,000 RAND YOU PAY NOTHING BUT DEBT GROWS", "zoom_in"],
    ["s07", "logging into NSFAS portal, seeing real balance for first time. Confronting reality.", "LOG IN TO NSFAS RIGHT NOW FIND OUT EXACTLY WHAT YOU OWE", "pan_down"],
    ["s08", "making repayment plan, committing to pay more than minimum.", "MAKE A PLAN TO PAY MORE THAN MINIMUM ONCE YOU'RE EARNING ENOUGH", "zoom_in"],
    ["s09", "degree on wall but no career path attached. Expensive framed paper.", "A DEGREE WITHOUT A CAREER PLAN IS JUST EXPENSIVE PAPER", "pan_up"],
    ["s10", "making informed financial plan with degree, debt, and career together.", "UNDERSTAND YOUR DEBT YOUR EARNING POTENTIAL THEN MAKE A PLAN", "zoom_in"]
  ],
  "description": "NSFAS debt is growing while you sleep and most graduates don't even check the balance. #money #southafrica #finance #rands #nsfas #studentdebt #moneytok"
},

"wrong-bank-account": {
  "title": "You're Using The Wrong Bank Account",
  "script": [
    ["s01", "Most South Africans have a cheque account. And it's costing them a fortune."],
    ["s02", "Cheque accounts charge you per transaction. Per swipe. Per ATM. Per transfer."],
    ["s03", "Switch to a savings account or a low-fee account and pay a flat monthly rate."],
    ["s04", "Better still. Capitec. TymeBank. Bank Zero. All near-zero fees."],
    ["s05", "But here's the bigger issue. You have one account. One pot. Everything mixed."],
    ["s06", "Your salary lands. And it all looks like spending money."],
    ["s07", "Open three accounts. One for income. One for fixed bills. One for spending."],
    ["s08", "Your fixed bills account pays rent, insurance, subscriptions automatically."],
    ["s09", "Your spending account is your daily budget. When it's empty, you stop."],
    ["s10", "Structure your money and your money starts to behave."]
  ],
  "scenes": [
    ["s01", "cheque account statement showing multiple small fees. Dark kitchen table.", "MOST SOUTH AFRICANS HAVE A CHEQUE ACCOUNT AND IT'S COSTING THEM", "zoom_in"],
    ["s02", "fee after fee appearing on statement: swipe, ATM, transfer. Adding up fast.", "CHEQUE ACCOUNTS CHARGE PER TRANSACTION PER SWIPE PER ATM", "pan_up"],
    ["s03", "switching to flat-fee account on phone app. Relief expression.", "SWITCH TO A LOW-FEE ACCOUNT AND PAY A FLAT MONTHLY RATE", "pan_down"],
    ["s04", "Capitec TymeBank Bank Zero on phone screen. Near-zero fees option.", "CAPITEC TYMEBANK BANK ZERO ALL NEAR-ZERO FEES", "zoom_in"],
    ["s05", "one account with all money mixed together. Chaos and confusion.", "YOU HAVE ONE ACCOUNT ONE POT EVERYTHING MIXED TOGETHER", "pan_up"],
    ["s06", "salary landing, all looking like spending money. Dangerous illusion.", "YOUR SALARY LANDS AND IT ALL LOOKS LIKE SPENDING MONEY", "zoom_in"],
    ["s07", "three separate accounts on screen. Income, bills, spending. Clean system.", "OPEN THREE ACCOUNTS INCOME BILLS SPENDING", "pan_down"],
    ["s08", "auto payments going out from bills account. Rent insurance subscriptions sorted.", "BILLS ACCOUNT PAYS RENT INSURANCE SUBSCRIPTIONS AUTOMATICALLY", "zoom_in"],
    ["s09", "spending account with daily budget. Reaches zero, stops spending. Control.", "SPENDING ACCOUNT IS YOUR DAILY BUDGET WHEN IT'S EMPTY YOU STOP", "pan_up"],
    ["s10", "money structured and working. Calm controlled finances. Golden warm glow.", "STRUCTURE YOUR MONEY AND YOUR MONEY STARTS TO BEHAVE", "zoom_in"]
  ],
  "description": "the way you set up your bank account is either working for you or against you. here's the fix. #money #southafrica #finance #rands #banking #moneytok #budgeting"
},

"life-cover-wrong": {
  "title": "Your Life Cover Is A Waste Of Money",
  "script": [
    ["s01", "Most South Africans are over-insured for death and under-insured for disability."],
    ["s02", "You have 500,000 rand life cover. Great."],
    ["s03", "But if you become disabled tomorrow and can't work. What happens?"],
    ["s04", "Your income stops. Your bond doesn't. Your car payment doesn't."],
    ["s05", "Disability is three times more likely than death before age 65."],
    ["s06", "But everyone sells life cover because it pays commission. Disability doesn't pay as much."],
    ["s07", "Also. You don't need life cover if nobody depends on your income."],
    ["s08", "Single. No kids. No bond. You're probably overpaying for a product you don't need."],
    ["s09", "Review your cover every two years. As your life changes, your cover should change."],
    ["s10", "Insurance should protect what you'd lose. Not what your broker wants to sell."]
  ],
  "scenes": [
    ["s01", "life insurance policy on table, big premiums, wrong type of cover.", "OVER-INSURED FOR DEATH UNDER-INSURED FOR DISABILITY", "zoom_in"],
    ["s02", "life cover certificate showing 500,000 rand. Feeling secure but missing something.", "YOU HAVE 500,000 RAND LIFE COVER GREAT", "pan_up"],
    ["s03", "disability scenario: can't work, medical bills, financial pressure. Dark scene.", "BUT IF YOU BECOME DISABLED AND CAN'T WORK WHAT HAPPENS", "pan_down"],
    ["s04", "bond payment, car payment still coming in despite zero income. Disaster.", "YOUR INCOME STOPS YOUR BOND DOESN'T YOUR CAR PAYMENT DOESN'T", "zoom_in"],
    ["s05", "statistics showing disability 3x more likely than death. Eye-opening stat.", "DISABILITY IS 3X MORE LIKELY THAN DEATH BEFORE AGE 65", "pan_up"],
    ["s06", "broker selling life cover enthusiastically, commission-driven motivation.", "EVERYONE SELLS LIFE COVER BECAUSE IT PAYS COMMISSION", "zoom_in"],
    ["s07", "single person, no dependants, realising their life cover is unnecessary.", "YOU DON'T NEED LIFE COVER IF NOBODY DEPENDS ON YOUR INCOME", "pan_down"],
    ["s08", "single, no kids, no bond, overpaying for unnecessary product.", "SINGLE NO KIDS NO BOND YOU'RE PROBABLY OVERPAYING", "zoom_in"],
    ["s09", "reviewing insurance policy every two years as life changes. Smart habit.", "REVIEW YOUR COVER EVERY TWO YEARS AS YOUR LIFE CHANGES", "pan_up"],
    ["s10", "choosing right insurance for right reasons. Informed financial protection.", "INSURANCE SHOULD PROTECT WHAT YOU'D LOSE NOT WHAT BROKERS WANT TO SELL", "zoom_in"]
  ],
  "description": "most South Africans have the wrong type of life cover and are paying too much for it. #money #southafrica #finance #rands #insurance #lifecover #moneytok"
},

"pvt-school-trap": {
  "title": "Private School Is Destroying Middle-Class South Africa",
  "script": [
    ["s01", "You're sending your child to private school. At 80,000 rand a year."],
    ["s02", "Plus uniforms. Plus tours. Plus devices. Plus sport. Plus extras."],
    ["s03", "You're probably spending 120,000 rand a year per child."],
    ["s04", "And you're doing it on a credit card or a personal loan."],
    ["s05", "While your retirement savings account sits at zero."],
    ["s06", "Here is the brutal truth. A well-raised child from a good public school can outperform any private school kid."],
    ["s07", "Parenting, reading, stimulation at home. These things matter more than the school badge."],
    ["s08", "If you can genuinely afford private school, great."],
    ["s09", "But if you're sacrificing your retirement to pay school fees, you are making a mistake."],
    ["s10", "Your child needs a stable future. Not a fancy badge. So do you."]
  ],
  "scenes": [
    ["s01", "child in private school uniform, parent looking at expensive fees bill.", "YOU'RE SENDING YOUR CHILD TO PRIVATE SCHOOL AT 80,000 RAND A YEAR", "zoom_in"],
    ["s02", "extras bill: uniforms, tours, devices, sport, activities. Costs mounting.", "PLUS UNIFORMS TOURS DEVICES SPORT PLUS EXTRAS", "pan_up"],
    ["s03", "total annual cost per child: 120,000 rand. Parent's face dropping.", "YOU'RE PROBABLY SPENDING 120,000 RAND A YEAR PER CHILD", "pan_down"],
    ["s04", "credit card being used to pay school fees. Personal loan documents.", "YOU'RE DOING IT ON CREDIT CARD OR PERSONAL LOAN", "zoom_in"],
    ["s05", "retirement account showing zero savings. Stark and frightening visual.", "WHILE YOUR RETIREMENT SAVINGS SITS AT ZERO", "pan_up"],
    ["s06", "public school student succeeding, outperforming. Achievement without badge.", "A WELL-RAISED CHILD FROM A PUBLIC SCHOOL CAN OUTPERFORM ANY PRIVATE KID", "zoom_in"],
    ["s07", "parent reading to child at home, engaging, stimulating. Home beats school.", "PARENTING READING STIMULATION AT HOME MATTERS MORE THAN SCHOOL BADGE", "pan_down"],
    ["s08", "family who can genuinely afford it, stress-free private school decision.", "IF YOU CAN GENUINELY AFFORD IT GREAT", "zoom_in"],
    ["s09", "parent sacrificing retirement for school fees. Future personal crisis ahead.", "IF YOU'RE SACRIFICING RETIREMENT FOR SCHOOL FEES YOU'RE MAKING A MISTAKE", "pan_up"],
    ["s10", "stable family future, child succeeding, parent secure in retirement. Golden light.", "YOUR CHILD NEEDS A STABLE FUTURE NOT A FANCY BADGE SO DO YOU", "zoom_in"]
  ],
  "description": "private school is bankrupting middle-class South African parents who can't actually afford it. #money #southafrica #finance #rands #schoolfees #moneytok #parenting"
},

"emergency-fund": {
  "title": "Without An Emergency Fund You Are One Crisis Away From Debt",
  "script": [
    ["s01", "Your tyre burst this morning. That's 1,200 rand you don't have."],
    ["s02", "So you put it on credit. Or you call family."],
    ["s03", "Or you take a salary advance and spend the next month short."],
    ["s04", "This is life without an emergency fund. Every small crisis becomes a debt."],
    ["s05", "An emergency fund is 3 months of your expenses. Sitting. Doing nothing. Ready."],
    ["s06", "If you spend 10,000 rand a month, you need 30,000 rand parked and untouched."],
    ["s07", "It sounds impossible. But you don't build it all at once."],
    ["s08", "Start with 1,000 rand. Then 5,000. Then 10,000. Then 30,000."],
    ["s09", "Put it in a money market account. Earns interest. Still accessible."],
    ["s10", "The day you use your emergency fund instead of a credit card is the day everything changes."]
  ],
  "scenes": [
    ["s01", "flat tyre on the side of the road, panicking, checking empty wallet.", "YOUR TYRE BURST THIS MORNING THAT'S 1,200 RAND YOU DON'T HAVE", "zoom_in"],
    ["s02", "swiping credit card for tyre repair. Or calling family for help.", "SO YOU PUT IT ON CREDIT OR YOU CALL FAMILY", "pan_up"],
    ["s03", "salary advance taken, next month short again. The spiral beginning.", "SALARY ADVANCE TAKEN YOU SPEND NEXT MONTH SHORT", "pan_down"],
    ["s04", "every crisis becoming a debt. Medical, car, appliance. All on credit.", "EVERY SMALL CRISIS BECOMES A DEBT WITHOUT AN EMERGENCY FUND", "zoom_in"],
    ["s05", "emergency fund concept: 3 months expenses sitting ready. Safe and secure.", "AN EMERGENCY FUND IS 3 MONTHS EXPENSES SITTING DOING NOTHING READY", "pan_up"],
    ["s06", "spending 10,000 a month needs 30,000 parked. Calculation on paper.", "SPEND 10,000 A MONTH YOU NEED 30,000 PARKED AND UNTOUCHED", "zoom_in"],
    ["s07", "building savings step by step. It's not impossible it just takes time.", "IT SOUNDS IMPOSSIBLE BUT YOU DON'T BUILD IT ALL AT ONCE", "pan_down"],
    ["s08", "progress: 1000 then 5000 then 10000 then 30000. Milestone by milestone.", "START WITH 1,000 THEN 5,000 THEN 10,000 THEN 30,000", "zoom_in"],
    ["s09", "money market account on banking app earning interest. Accessible and growing.", "PUT IT IN A MONEY MARKET ACCOUNT EARNS INTEREST STILL ACCESSIBLE", "pan_up"],
    ["s10", "using emergency fund for crisis, NOT credit card. Relief and freedom. Golden light.", "THE DAY YOU USE YOUR FUND INSTEAD OF CREDIT IS WHEN EVERYTHING CHANGES", "zoom_in"]
  ],
  "description": "without an emergency fund every single crisis turns into more debt. here's how to build one. #money #southafrica #finance #rands #emergencyfund #moneytok #savings"
},

"grocery-habits": {
  "title": "You're Wasting Thousands At The Supermarket",
  "script": [
    ["s01", "The average South African household wastes 30% of its grocery budget."],
    ["s02", "You buy things you don't need. You buy things that go off. You buy for convenience."],
    ["s03", "That's 1,500 rand a month wasted in a 5,000 rand grocery budget."],
    ["s04", "18,000 rand a year thrown in the bin. Literally."],
    ["s05", "Shop with a list. Never hungry. Never tired."],
    ["s06", "Buy store brands. Same product. Half the price. Checkers house brand beats most name brands."],
    ["s07", "Freeze what you won't use in three days. Meal prep on Sundays."],
    ["s08", "Sixty60 and Pick n Pay ASAP are convenience taxes. Use them sparingly."],
    ["s09", "Cut your grocery bill by 20% this month without eating less."],
    ["s10", "1,000 rand saved on groceries is 1,000 rand working for your future."]
  ],
  "scenes": [
    ["s01", "supermarket trolley full of food, half of which will be thrown away. Waste scene.", "THE AVERAGE SOUTH AFRICAN HOUSEHOLD WASTES 30% OF GROCERY BUDGET", "zoom_in"],
    ["s02", "impulse buying at supermarket: snacks, extras, convenience items not on list.", "YOU BUY THINGS YOU DON'T NEED THINGS THAT GO OFF THINGS FOR CONVENIENCE", "pan_up"],
    ["s03", "calculating 30% of 5000 rand grocery budget = 1500 rand wasted. Shocking.", "THAT'S 1,500 RAND A MONTH WASTED IN A 5,000 RAND BUDGET", "pan_down"],
    ["s04", "food literally going in the bin. Expensive waste visual.", "18,000 RAND A YEAR THROWN IN THE BIN LITERALLY", "zoom_in"],
    ["s05", "shopping with a list, not hungry, focused. Efficient supermarket trip.", "SHOP WITH A LIST NEVER HUNGRY NEVER TIRED", "pan_up"],
    ["s06", "store brand vs name brand comparison. Same product, half the price.", "BUY STORE BRANDS SAME PRODUCT HALF THE PRICE", "zoom_in"],
    ["s07", "meal prepping on Sunday, freezing food, organised fridge.", "FREEZE WHAT YOU WON'T USE MEAL PREP ON SUNDAYS", "pan_down"],
    ["s08", "Sixty60 app with convenience fee shown. Use sparingly advice.", "SIXTY60 AND PICK N PAY ASAP ARE CONVENIENCE TAXES USE SPARINGLY", "zoom_in"],
    ["s09", "smaller grocery bill at checkout, same amount of food. Smart shopping.", "CUT YOUR GROCERY BILL BY 20% WITHOUT EATING LESS", "pan_up"],
    ["s10", "saved 1000 rands going straight into savings. Grocery savings = future wealth.", "1,000 RAND SAVED ON GROCERIES IS 1,000 RAND WORKING FOR YOUR FUTURE", "zoom_in"]
  ],
  "description": "South Africans are wasting thousands of rands at the supermarket every single month. here's how to stop. #money #southafrica #finance #rands #groceries #moneytok #budgeting"
}

}

# write files
for slug, data in scripts.items():
    path = OUT / f"{slug}.json"
    path.write_text(json.dumps(data, indent=2))
    print(f"✓ {slug}.json")

print(f"\n{len(scripts)} scripts written to {OUT}")
