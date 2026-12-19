# Fund Peer Analysis | Methodology

## Review basis

The model evaluates 12 constructed fund records across **US Equity**, **Global Equity** and **Core Bond** groups, with four records per group. The records represent mutual funds, exchange-traded funds and closed-end funds. The numeric inputs are illustrative and are not represented as an extract from public fund fact sheets. The analysis workflow and review questions are informed by the public references below.

The comparison date is 30 September 2026. Expenses and returns are annual percentages stored as decimal values in CSV (for example `0.0076` = `0.76%`). AUM is expressed in USD millions.

## Measures

| Measure | Calculation | Notes |
|---|---|---|
| Total fee component check | Advisory fee + distribution fee + other operating expenses | Compared with input reported total |
| Fee difference (bps) | (Reported total - component sum) × 10,000 | Flags an absolute difference >1 bp |
| Peer mean expense | Mean reported expense ratio within peer group | No structure adjustment applied |
| Fund fee vs peer (bps) | (Fund expense ratio - peer mean) × 10,000 | Positive means above peer average |
| 1Y excess return (pp) | (1Y fund return - 1Y benchmark return) × 100 | Missing benchmark remains blank |
| 3Y excess return (pp) | (3Y annualised fund return - 3Y annualised benchmark return) × 100 | Annualised periods compared consistently |
| CEF premium/discount | Market price / NAV per share - 1 | Negative means below NAV, not a performance return |
| Record age | Review date - record date | Review if older than 120 calendar days |

## Controls and documentation

- Missing benchmark observations produce a review item rather than a zero return.
- Expense components are reconciled to the stated total expense ratio.
- A stale as-of date is flagged for follow-up.
- Closed-end vehicles require both a positive market price and NAV per share for premium/discount comparison.
- Results are compared **within** the defined peer group. Different mandates, fund structures, distribution arrangements and share classes can make direct comparisons imperfect.
- Investment returns and expense ratios serve different purposes. A fee gap is not by itself a conclusion about advisory service quality.
- The written advisory-review checklist is an information-request and research tool; it does not purport to make or document a fund board's approval decision.

## Source references

1. SEC Office of Investor Education and Assistance, *Mutual Fund and ETF Fees and Expenses – Investor Bulletin* (23 July 2025): https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/mutual-fund-and-etf-fees-and-expenses-investor-bulletin
2. SEC, *Disclosure Regarding Approval of Investment Advisory Contracts by Directors of Investment Companies* (2004): https://www.sec.gov/rules-regulations/2004/06/disclosure-regarding-approval-investment-advisory-contracts-directors-investment-companies
3. SEC, *Investment Company Governance*: https://www.sec.gov/rules-regulations/2005/06/investment-company-governance
4. Investor.gov, *How to Read a Mutual Fund Prospectus — Fee Table and Performance*: https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/how-read-0

The methodology references define disclosure and governance concepts, not the constructed observations in `data/fund_peer_input.csv`.
