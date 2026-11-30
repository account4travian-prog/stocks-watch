# Webull Knowledge Base

**Built:** 2026-11-25, by a six-worker research swarm with two independent checkers, from Webull's official documentation.
**Reference profile:** a Webull Individual **Cash** account with options **Level 2** — the account configuration this program is designed around. Beginner context throughout: where a rule differs for margin accounts, that is flagged, because the reference account is cash.
**Why this exists:** on 2026-11-25 we spent an hour discovering Webull's rules by hitting app popups. Every one of those answers was in the official docs. This file is the docs, organized for lookup in seconds.

**How to read it:**
- Every load-bearing claim carries a citation: (Source: "Page Title", URL, accessed 2026-11-25). **[Secondary]** marks a non-Webull source; **[Regulatory]** marks FINRA/SEC/SIPC/OCC material.
- **UNKNOWN** means Webull's official documentation does not settle the question. It does not mean "probably" — it means nobody should act on a guess.
- **⚠ Official-source conflict** means two live Webull pages disagree with each other. Both numbers are shown; act on the more conservative one.
- Rates and prices are as published on the dates the pages state (margin rates: "as of October 16, 2026"). Webull changes these without notice; the citation tells you where to re-check.

---

## Quick answers — the seven lessons from 2026-11-25

**1. Which options strategies does each approval level unlock?**
Cash accounts — including IRAs, which are all cash accounts at Webull — can apply for **up to Level 2 only**. Margin accounts can apply for up to Level 4. Level 1: covered calls, buy-writes, cash-secured puts. Level 2 adds: long calls, long puts, collars, protective puts — plus, **in a margin account only**, protective calls, covered puts, long straddles, and long strangles. Level 3 adds all spreads. Level 4 adds naked options and front ratio spreads, with a $10,000 minimum net account value. So a cash account's Level 2 does **not** include straddles or strangles, even though they are "Level 2" strategies. (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25) (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011, accessed 2026-11-25)

**2. Can I trade spreads in my cash account?**
No. **Every spread at Webull — debit spreads explicitly included — requires Level 3 in a margin account**, plus at least **$2,000 of start-of-day margin equity**. Spreads are barred in cash accounts and in IRAs ("Strategies that require margin, such as spreads, are not allowed in an IRA"). There is no cash-account route to spreads at Webull. (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25) (Source: "Options Strategies Explained", https://www.webull.com/help/faq/10981, accessed 2026-11-25) (Source: "Options Buying Power", https://www.webull.com/help/faq/657, accessed 2026-11-25)

**3. Why did paper trading make me use the paper Margin account for a spread?**
The app presents separate paper accounts (Individual Cash, Individual Margin, Futures, Events — observed in the app; no official page enumerates paper sub-accounts, so that list is app-verified, not doc-verified). Paper trading officially "supports all options strategies available for live trading," and live rules bar spreads in cash accounts — the app applies the same split in paper mode, so a paper spread must be placed in the paper **Margin** account context. The paper-specific rule is not stated in so many words in the docs (UNKNOWN as an official statement); the live rule it mirrors is confirmed. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25) (Source: "Account Types", https://www.webull.com/help/faq/8, accessed 2026-11-25)

**4. Why was my options order refused outside 9:30 AM–4:00 PM ET — and not queued?**
Because it was a **paper options** order. Paper options trade **9:30 AM–4:00 PM ET only** (select index options to 4:15 PM); there is **no extended-hours trading for paper options**, and the refusal is a rejection, not a queue. Do not carry this rule into live trading: since October 22, 2026, **live** options on eligible symbols (including NVDA, SPY, QQQ) trade extended hours — 7:30–9:25 AM and 4:00–4:15 PM ET, limit orders only, mobile and desktop only (not WebTrade). (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25) (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127, accessed 2026-11-25)

**5. Why did the same debit spread "use" $375.12 of buying power in margin but $10,502.12 in cash?**
In a margin account, the official rule for a debit spread is: **the requirement is the premium paid** — the debit. The app's $375.12 is exactly that ($375 debit + $0.12 transaction fee). The cash-context figure of $10,502.12 matches **no official spread formula**; it is consistent with the short leg being priced as if it had to be fully cash-secured (Webull's cash-secured-put formula is strike × 100 × contracts) — i.e., the cash ticket gives the spread no spread treatment at all. Why the app prices a cash debit spread instead of only blocking it is **UNKNOWN** from the docs. The practical answer is unchanged: in cash, the trade is barred (see #2). (Source: "Options Buying Power", https://www.webull.com/help/faq/657, accessed 2026-11-25)

**6. Why are my options quotes delayed, and what fixes it?**
Options quotes are **delayed 15 minutes** by default. The fix is the **OPRA Real-Time Data** subscription: **$2.99/month** for non-professionals ($45/month professional), and **complimentary as long as you trade options at least once within a calendar month** (the options product page also describes a free first month on approval). Paper-trading options quotes mirror your live account: real-time only if the live account has OPRA, otherwise 15-minute delayed. Stock Level 1 quotes (Nasdaq Basic) are real-time and free by default; index quotes are delayed 10 minutes unless you claim the CGIF feed. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25) (Source: "Options Paper Trading", https://www.webull.com/learn/vhM3dT/CS5sgv, accessed 2026-11-25)

**7. How much money does a paper account start with — and what was that $500 options buying power?**
No official page states a paper starting balance; the product page says only **"Unlimited virtual funds."** The $1,000,000-per-account figure is **[Secondary]** only; any total observed across a given account's paper sub-accounts is account state, not documentation. The observed **$500 options buying power** in the paper Margin account has **no official explanation — UNKNOWN**; it may be account-state-specific. **Resolved 2026-11-25 (account holder's own statement): the $500 was set manually to mirror a realistic small-account real-money scale — it is a user setting, not a platform allocation.** Legacy paper accounts can be reset to a user-entered amount; the new system's reset steps show no amount field. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)

---

## Table of contents

1. Account types & conversion
2. Margin mechanics
3. Options approval levels
4. Spreads & multi-leg rules
5. Paper trading
6. Order types, time-in-force & trading hours
7. Quotes & market data
8. Fees (incl. the worked $0.12 example)
9. Exercise & assignment
10. Deposits, withdrawals & settlement
11. Fractional shares
12. Cash management & APY
13. Webull Premium
14. App & desktop features
15. Tax documents
16. Security & account protection

Plus, at the end: the **Checker note** (what independent verification confirmed, corrected, and could not verify) and the **Appendix — Verified against the app, 2026-11-25** (the seven popup lessons, docs vs. app, disagreements stated plainly). Per-section UNKNOWN lists and source lists are kept with their sections.

---
## Account types & conversion

### What Webull offers

- Webull lists these account types: **Individual (Cash or Margin; you may open one of each)**, IRA (Traditional, Roth, or Rollover; managed options are also available), Futures, Advisor, Entity, Joint, Event, Custodial (UTMA/UGMA), and Crypto. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- General opening requirements for an account are: **age 18+**, an SSN or ITIN, and US permanent residency or an accepted visa type, plus name, date of birth, phone, email, US residential address, and citizenship status. (Source: "Opening Your Account", https://www.webull.com/help/faq/622-Opening-Your-Account, accessed 2026-11-25)
- A user may have **only one Margin account at a time — either Individual or Joint**; that limit does not apply to Cash accounts. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)

### Cash account — what it allows and forbids

- A Cash Account requires you to **pay the full purchase price** for any securities you buy. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- Trading in a cash account is **limited to the available cash balance**. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Margin trading is not permitted** in a cash account. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Short selling is not possible in a cash account** — margin trading and short selling require a margin account. See the margin-account section below; Webull states: "To trade on margin or short sell, you must open a margin account." (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- **Options in a cash account are capped at Level 2.** (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- Cash accounts may make **unlimited day trades using settled funds**; using unsettled funds may trigger a **Good Faith Violation (GFV)**. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)
- The **Pattern Day Trader / intraday day-trade limits do not apply to cash accounts** — day-trading rules apply only to margin accounts. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)
- Cash Management (interest on uninvested cash) is a cash-account feature: the margin-account feature list in the account-types page contrasts with Joint-account features listing "Cash Management (if Cash account)." (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- If a **cash account goes to a negative balance**, Webull states it **will liquidate positions at any time** to bring the account back to positive, regardless of any stated RM-call due date. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)

### Margin account — what it allows and forbids

- A margin account lets you **borrow funds from the brokerage using existing cash and securities as collateral** to buy additional securities. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- Leverage is **up to 4x for day trades and 2x for overnight positions, once the $2,000 minimum margin equity requirement is met**. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- Sale proceeds in a margin account are **available for reinvestment immediately**, which Webull says helps avoid the GFVs common in cash accounts. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- A margin account allows **withdrawals of both cash balances and borrowed amounts** backed by securities held on margin. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Options in a margin account go up to Level 4**, including all available options strategies. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- Before opening a margin account, Webull directs you to **read and understand the margin disclosure agreement**. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- Margin accounts are subject to **margin interest, margin calls, and forced liquidation** — detailed in "Margin mechanics" below.

### IRA accounts — Traditional, Roth, Rollover

- Webull offers **Traditional, Roth, and Rollover IRAs**, and managed IRA options are also available. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Traditional IRA:** contributions may be tax-deductible depending on income and employer-plan participation; earnings grow tax-deferred; distributions after age **59½** are taxed as ordinary income; early withdrawals may incur a **10% penalty** unless an exception applies; **RMDs begin at age 73**. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Rollover IRA:** used to transfer funds from a qualified plan such as a former employer's **401(k)** into an IRA without triggering taxes or penalties; it functions the same as a Traditional IRA, with identical contribution limits and distribution rules. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Roth IRA:** contributions are made with **after-tax dollars and are not tax-deductible**; you must meet income requirements to contribute directly; qualified withdrawals, including earnings, are **entirely tax-free**; a qualified withdrawal requires the account to have been open **at least 5 years and age 59½ or older**; contributions (not earnings) can be withdrawn at any time without taxes or penalties; **no RMDs during the holder's lifetime**. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **All Webull IRAs are cash accounts. Margin trading is not permitted in an IRA.** (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25)
- **Short selling is not allowed in an IRA**, because it requires a margin account, which is not available for IRAs at Webull. (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25)
- **IRA options are capped at Level 2, subject to approval, and strategies that require margin, such as spreads, are not allowed in an IRA.** (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25)
- In an IRA you can trade **US exchange-listed stocks, ETFs, ADRs, and select OTC securities**, self-directed or via a Webull Managed IRA. (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25)
- **IRA "limited margin": UNKNOWN as a named Webull product.** Official Webull docs describe IRAs only as cash accounts with no margin at all; no "limited margin" feature for IRAs was found in official Webull pages. (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25)
- Current IRA contribution limits, income limits, and catch-up amounts: **UNKNOWN from the Webull pages read for this section** — check the IRS / Webull IRA pages before relying on any number. Do not use the stale 2020 figures ($6,000 / $7,000) that appear in an old Webull blog post.

### Other account types (one line each)

- **Joint:** two holders; JTWROS or JTIC; can be Cash or Margin; options available; both holders must apply for options and the account defaults to the **lower** of the two approved levels. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- **Futures:** a separate account, exclusively for futures, with distinct funding and margin requirements from a brokerage account. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)

### Converting / switching: cash ↔ margin — the key surprise

- **In the US, you currently cannot convert an existing account's type in place.** Webull's current help page states verbatim in substance: "The option to change account types is currently unavailable. However, if you have a cash account, you can open a margin account, and vice versa." (Source: "Opening Your Account", https://www.webull.com/help/faq/622-Opening-Your-Account, accessed 2026-11-25)
- The practical route is therefore: **open a second, separate account of the other type** (Menu → Settings → Account Management → Apply for new accounts, then follow the prompts), and move assets/cash between your own accounts. (Source: "Opening Your Account", https://www.webull.com/help/faq/622-Opening-Your-Account, accessed 2026-11-25)
- You are explicitly allowed to **hold one Individual Cash and one Individual Margin account at the same time**. (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- If you already have a cash or margin account, your **linked bank information auto-fills** when you open a new cash or margin account. (Source: "Opening Your Account", https://www.webull.com/help/faq/622-Opening-Your-Account, accessed 2026-11-25)
- You **cannot fund an Individual cash or margin account before it is opened**, though you can schedule an ACH deposit in advance that initiates once the account is approved. (Source: "Opening Your Account", https://www.webull.com/help/faq/622-Opening-Your-Account, accessed 2026-11-25)
- **Do not follow the "Upgrade Account / Change Account type" steps found on Webull Singapore / older pages** — those describe a conversion flow (with a stated 2-business-day processing time and a trading/withdrawal freeze during conversion) that the current US help page says is unavailable. US rule for this KB: **no in-place conversion; open the second account.**
- Transferring between account types via ACATS (from another broker) is a different thing: Webull says you **can ACATS-transfer a margin account into a cash account, or vice versa, if the registration matches** (Individual → Individual, Joint → Joint). (Source: "Transfer Basics", https://www.webull.com/help/faq/10967, accessed 2026-11-25)
- An ACATS transfer **into a cash account will be rejected if the margin account has an outstanding margin loan / debit balance**, because cash accounts cannot accept margin debt; a transfer will also be **rejected while an active margin call is open** until the call is resolved. (Source: "Transfer Basics", https://www.webull.com/help/faq/10967, accessed 2026-11-25)
- What changes when you start using a margin account (vs. your cash account): **borrowing becomes possible, interest accrues on debit balances, options ceiling rises from Level 2 to Level 4, short selling becomes possible, day-trading / intraday-margin rules apply, and margin calls + forced liquidation become possible.** Each item is sourced in the sections above and below.
- Margin-specific eligibility beyond the general account-opening requirements and the **$2,000** margin-equity rule (income, net worth, experience, credit thresholds for approval): **UNKNOWN** — no official Webull page read for this section publishes approval criteria for opening a margin account.
- Waiting period to open the second (margin) account: **UNKNOWN** — official pages give application steps but no published approval timeline for a new margin account.
- Downgrading/closing: Webull publishes no in-app "convert margin back to cash" flow for the US (same source as above); the documented alternative is to open a separate cash account. Whether Webull support can convert by request: **UNKNOWN**.

---

## Margin mechanics

### The $2,000 gate and when leverage actually turns on

- To trade on margin or short sell, you must open a margin account and **maintain at least $2,000 in margin equity (excluding pending ACH deposits) by 4:00 PM ET**. (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- **Options position value does not count** toward the $2,000, because options are a non-marginable security. (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- If you reach $2,000 intraday via a wire, debit-card deposit, or internal transfer, **margin leverage becomes active during the following business day's premarket session** — not instantly. (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- Webull's margin onboarding restates the same gate as: fund with **at least $2,000 in cash or transfer the equivalent value of marginable securities**. (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- Some securities **have higher margin requirements or are not margin-eligible at all**; a dollar icon on a stock's quote page marks it marginable, and tapping it shows that stock's maximum leverage. (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)

### Reg T initial margin and maintenance margin

- **Regulation T (Reg T) call definition at Webull:** a Reg T call occurs when there is **not enough equity to meet the 50% initial margin requirement**, which happens when you exceed Overnight Buying Power (ONBP) and hold positions overnight. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **[Regulatory / secondary]** Under Federal Reserve Regulation T, firms can lend a customer **up to 50% of the purchase price** for initial purchases — i.e., **50% initial margin** (example: buy $10,000 of stock, the firm loans $5,000 and you pay $5,000). (Source: "Margin Accounts", https://www.finra.org/investors/investing/investment-accounts/brokerage-accounts/margin-accounts, accessed 2026-11-25)
- **[Regulatory / secondary]** Under FINRA rules, as a general matter your equity must not fall below **25% of the current market value** of the securities in the account (maintenance margin), or you may have to deposit more funds/securities. (Source: "Margin Accounts", https://www.finra.org/investors/investing/investment-accounts/brokerage-accounts/margin-accounts, accessed 2026-11-25)
- Webull's own getting-started rule matches that floor: **keep a minimum of 25% of your total account value as equity at all times**. (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- Worked maintenance example from Webull: a stock position worth **$8,000 with a 25% maintenance requirement requires $2,000** of margin equity. (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- Per-security requirements vary: a stock with a **25% maintenance requirement allows up to 4x leverage**; a stock with a **100% maintenance requirement allows no leverage** and needs the full cash amount. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- Webull can impose **higher "house" maintenance requirements than the legal minimum, can raise them at any time, and is not required to give advance written notice**; a house increase can itself trigger a maintenance call and liquidation if you fail to meet it. (Source: "Margin Disclosure Statement - FINRA Rule 2264", https://www.webull.com/policy?id=OJHI2GCG24NSFPNA15B83T89JB_1.3, accessed 2026-11-25)
- Exact Webull house maintenance percentages by security class (e.g., leveraged ETFs, low-priced stocks, shorts) as a published table: **UNKNOWN from official Webull pages** — Webull directs you to check each security's leverage/requirement in the app instead of publishing a full table in the pages read.

### Buying power — the formulas Webull actually uses

- **Margin equity = Net account value − Options value** (Webull also phrases margin equity as net account value minus the value of non-marginable securities). (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- **Margin excess = Margin equity − Maintenance requirement.** Margin excess is the equity cushion before a margin call could occur. (Source: "General Margin Questions", https://www.webull.com/help/faq/10950-General-Margin-Questions, accessed 2026-11-25)
- **Intraday Buying Power = 4 × Margin Excess.** It is for securities intended to be sold the same day; appreciation/depreciation moves it up/down, and Instant Buying Power increases it immediately. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- **Overnight Buying Power (ONBP) = 2 × the lesser of SMA or Margin Excess.** ONBP is for positions intended to be held overnight. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- Holding positions that exceed ONBP **through 8:00 PM ET can result in a Regulation T call the following trading day**. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- After liquidating an overnight position, **ONBP is replenished by the sale proceeds, adjusted by the maintenance requirement of the position sold**. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- **Required Buying Power = Trade Amount ÷ Leverage** for that stock. Example: $10,000 ÷ 1.67 = **$5,988** required, because a 60% margin requirement means you cover 60% and the broker lends 40% (Margin Requirement = 1 ÷ Leverage). (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- **Max Trade Size = Margin Excess × Leverage.** Example: $6,000 margin excess × 1.67 = **$10,020** max trade size. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- Headline leverage summary (same numbers, marketing form): margin accounts provide **up to 4x day-trade buying power and 2x overnight buying power**, with **at least $2,000 in equity** to qualify. (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- You **cannot use all of your day-trade buying power and hold the position overnight** — doing so can trigger buying-power margin calls. (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- Market-order buffers: pre-open market orders require **115% of the order value** in available buying power; during regular hours a market order needs **2% more buying power than the estimated purchase amount**. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- Open orders **reserve buying power**; cancelling an open order frees it immediately. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- Overspending Intraday Buying Power during the day **may produce an Intraday Margin Deficit (IMD) call the following trading day**. (Source: "Margin Buying Power", https://www.webull.com/help/faq/1117-Margin-Buying-Power, accessed 2026-11-25)
- SMA (Special Memorandum Account) — what it is and how Webull credits it day to day beyond its use in the ONBP formula: **UNKNOWN beyond the ONBP formula above** in the official pages read.
- Portfolio margin at Webull: **UNKNOWN** — no official Webull page read for this section offers or describes portfolio margin.

### Margin interest rates (current published tiers)

- **Webull Standard: flat 8.74% at every margin-balance tier** — $0–$24,999.99, $25,000–$99,999.99, $100,000–$499,999.99, $500,000–$999,999.99, $1,000,000–$9,999,999.99, $10,000,000–$24,999,999.99, and $25,000,000+. (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- **Webull Premium: 5.45%, 5.25%, 4.70%, 4.65%, 4.45%, 4.40%, 4.15%** across those same tiers in order (smallest balance → largest). (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- Those rates are stated **as of October 16, 2026, and are subject to change**. (Source: "Webull Margin Trading - Leverage Assets to Boost Your Investment Potential", https://www.webull.com:443/trading-investing/margin, accessed 2026-11-25)
- The margin rate **depends on whether the account is enrolled in Webull Premium**, the most up-to-date rates live on Webull's Pricing Page, and **the rate is set at Webull's discretion and is subject to change without notice**. (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)
- **How interest is computed: Monthly Margin Interest = Average Daily Debit Balance × (Annual Interest Rate ÷ 360) × Number of Days in Period** — a daily-average method on a **360-day year**. (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)
- Webull's worked example: **$10,000 average daily debit for 30 days at 8.74% = $72.83** for the month (daily rate 8.74% ÷ 360 = 0.0243%). (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)
- Interest **accrues daily** and is **charged monthly, typically between the 15th and 18th** of each month; the normal interest period ends on the 15th and on the last day of the year, and the charge appears as a debit for the prior billing period. (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)
- **No margin interest is charged for a position opened and closed the same day**, because the closing debit balance is based on settlement. (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)
- You can be charged margin interest **even without a negative closing cash balance** — e.g., withdrawing or internally transferring funds the same day you sell, before proceeds settle, temporarily borrows on margin until settlement (Webull example: sell $10,000 and transfer out $12,000 against $5,000 settled cash = **$7,000 borrowed for one business day**). (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)
- Short selling has separate borrow costs: **Daily interest (short) = Daily market value of borrowed stocks at close × Stock Loan Rate ÷ 360**, charged daily; Hard-to-Borrow (HTB) fees apply only to stocks with limited borrow availability and the HTB rate can vary daily. (Source: "Interest and Short Selling Fees", https://www.webull.com/help/faq/11019-Interest-and-Short-Selling-Fees, accessed 2026-11-25)

### Pattern Day Trading (PDT) — old rule, new rule, and Webull's current state

> **Read this whole subsection.** This is the area where common advice is now out of date, and where Webull's own pages disagree with each other.

**The old rule (ended June 3, 2026, per Webull):**

- Old rule: margin accounts with net account value **below $25,000 were limited to 3 day trades in a rolling 5-business-day period**; accounts at/above $25,000 had no count limit. (Source: "Day Trade Without the $25K Minimum", https://www.webull.com/pdt-info, accessed 2026-11-25)
- Old rule: a **PDT flag was triggered by 4 or more day trades within 5 business days** in a margin account. (Source: "Day Trade Without the $25K Minimum", https://www.webull.com/pdt-info, accessed 2026-11-25)
- A day trade is **buying and selling the same security within a single trading day, including options, and including pre-market and after-hours trades**. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)
- Under the old regime as still described in Webull's help article: exceeding the limit triggered a **PDT flag + an Equity Maintenance (EM) call**; during an EM call day trading was not allowed, buying power did not replenish after closing a position, and placing a day trade triggered a **Day Trade (DT) call for the full notional value**, which expired after **90 calendar days** if unmet. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)
- Under that old description, Webull offered a **one-time PDT reset per account (lifetime)**, typically processed in **1–3 business days**, with the flag and restrictions staying active during review. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)
- Multi-leg options day trades were tallied **leg by leg**: a day trade is counted whenever an individual leg is both opened and closed the same trading day, even inside a combined order. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)

**The new rule (effective June 4, 2026):**

- On **April 14, 2026, the SEC approved an amendment to FINRA Rule 4210** replacing the PDT framework with a new intraday margin standard; the **$25,000 minimum equity requirement and day-trade count restrictions are eliminated**; the amendment **takes effect June 4, 2026**, and brokers may begin implementing on that date. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25)
- **[Regulatory / secondary]** FINRA Regulatory Notice 26-10 confirms: the new intraday margin standards **replace the day-trading margin requirements in their entirety, including the day-trade count for designating a "pattern day trader" and the $25,000 minimum equity requirement**; effective **June 4, 2026**, with a phase-in period ending **October 20, 2027** for firms that need more time. (Source: "Regulatory Notice 26-10", https://www.finra.org/sites/default/files/2026-04/Regulatory-Notice-26-10.pdf, accessed 2026-11-25)
- Webull's current PDT landing page states the new regime plainly: **"No more $25k minimum. No more day trade limits"**; under the new intraday rules **accounts are not restricted by number of day trades and no PDT flag will be triggered**. (Source: "Day Trade Without the $25K Minimum", https://www.webull.com/pdt-info, accessed 2026-11-25)
- Under the new regime, **intraday appreciation can be used and is immediately added to Intraday Buying Power** (under the old rule, using intraday appreciation could trigger Day Trade Calls). (Source: "Day Trade Without the $25K Minimum", https://www.webull.com/pdt-info, accessed 2026-11-25)
- The trading-related call type changes with the regime: old = **EM calls, DT calls, and EM/DT calls**; new = **Intraday Margin Deficit (IMD) calls**. (Source: "Day Trade Without the $25K Minimum", https://www.webull.com/pdt-info, accessed 2026-11-25)
- **Contradiction to flag, not resolve:** Webull's help article "Day Trading Rules" still presents the old $25,000 / 3-trades / PDT-flag / EM-call mechanics in its body (with the rule-change announcement at the top), while Webull's "Day Trade Without the $25K Minimum" page presents the new no-limit regime as effective June 4, 2026. (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25) (Source: "Day Trade Without the $25K Minimum", https://www.webull.com/pdt-info, accessed 2026-11-25)
- Whether a specific individual account has already been migrated, and whether legacy PDT flags/EM calls on an account opened before June 4, 2026 were automatically cleared: **UNKNOWN from official pages** — check "Day Trades Left" / Risk Level in the app for the account in question.
- Practical bottom line for a beginner today: **do not plan around a $25,000 day-trading minimum at Webull** — plan around the **$2,000 margin minimum, maintenance margin, and IMD calls** instead. The $25,000 figure survives in old articles, old videos, and Webull's own stale help text.

### Margin calls — types, how issued, deadlines, consequences

**Rules that apply to all margin calls at Webull:**

- A margin call is issued when a margin account **falls out of compliance with certain requirements**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- While a margin call is active: **instant buying power from pending ACH deposits is not applied**, and **intraday buying-power replenishment from closing positions is not available (except for RM calls)**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **Margin calls are removed the business day after they are met — they cannot be removed intraday.** (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **Wire deposits take one additional business day to post** to an account with an active margin call. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- You view a call's **amount due and due date** in the app/desktop/WebTrade via **Account → Detail → Risk Level**, then tapping the call. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- How Webull notifies you of a call (push / email / in-app only) and a single standard number of days to meet every call type: **UNKNOWN as a general rule** — Webull publishes the due date per call in the account (above), and deadlines differ by call type (below). Do not assume a universal grace period.

**Required Maintenance (RM) call — equity fell below maintenance:**

- Trigger: **margin equity falls below the maintenance requirement**, caused by a decline in position values, an increase in margin requirements, or both. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- Resolve by **depositing funds or selling securities** to bring margin equity above maintenance; selling to meet it can require selling **more than the call amount** — for a stock with a 25% maintenance requirement you must liquidate **4× the call amount (Call ÷ Maintenance Requirement)**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- An RM call **does not directly restrict buying power**, but you only have buying power once margin equity exceeds maintenance again; **instant buying power is disabled while the call is open**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- If the RM call is **not met by its due date, Webull will liquidate positions to satisfy it — e.g., due date Tuesday → Webull liquidates Wednesday**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- RM calls are calculated from **official 4:00 PM ET closing prices of positions held as of 8:00 PM ET** the same day, so after-hours moves do not affect that day's RM calculation. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- The fixed number of business days Webull sets as the RM due date from issuance: **UNKNOWN** — the page gives the liquidation-next-day-after-due-date rule but not a standard due-date interval.

**Regulation T (RT) call — you held more overnight than 50% initial margin allows:**

- Trigger and resolve: see Reg T definition above; resolve by **depositing the call amount, liquidating marginable positions for 2× the call amount, or a combination**; liquidating **non-marginable positions equal to the call amount** also satisfies it; removal may take **up to two business days** after a sufficient deposit/liquidation. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- While in an RT call: **no buying power; you can only close positions**; instant buying power is disabled. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- If unmet by the due date, **Webull may liquidate positions (due Tuesday → liquidates Wednesday in Webull's example)**; **past-due RT calls must still be met through liquidation, even if funds were deposited**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **Liquidation strikes:** a strike is applied if an RT call is met through liquidation **after the due date**, and also if **account equity is below 25% when the call is triggered and liquidation is used to cover, regardless of due date**; **strikes remain for one year**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **4 or more strikes → account restricted to liquidation only for 90 days** after the most recent strike, and that restriction **cannot be lifted early**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **No strike** is issued if the RT call was triggered by an **options exercise or assignment**, since those are automatically resolved through liquidation/exercise the following business day. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- If you exceed ONBP intraday but **close other positions before market close so ONBP is positive by end of day, you will not receive an RT call**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)

**Intraday Margin Deficit (IMD) call — the new-regime call:**

- Trigger: **margin equity falls below its maintenance requirement intraday because of a transaction** — e.g., a securities purchase or sale, options exercise, options assignment, or a deposit reversal. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- Resolve by **liquidating positions, depositing cash or securities, or account appreciation**; cash deposits/internal transfers count **dollar-for-dollar**; non-marginable positions satisfy dollar-for-dollar, while a fully marginable position with a 25% maintenance requirement must be liquidated at **4× the call amount**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- If transferred-in securities are used: only the portion of equity value **above the additional maintenance requirement the security adds** counts (example: transfer in $1,000 of long stock at 25% maintenance → equity +$1,000, requirement +$250, so **$750 counts** toward the IMD call). (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- If margin excess recovers enough to cover the call **by end of the business day**, the call is **automatically lifted the following business day** (example: $500 IMD call Monday, excess gains $500+ by day's end → lifted Tuesday morning). (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **Deadline: IMD calls must be satisfied within 5 business days**; if unmet after 5 business days, the account is **restricted from creating or increasing debit balances or short positions for 90 calendar days** after the due date or until the call is satisfied. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **Any withdrawal while an IMD call is open increases the call amount**, and **IMD calls automatically expire 90 days after the due date if not met**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)

**Concentration Maintenance (CM) call — large-account quirk:**

- Trigger: a margin account **concentrated 70% or more of portfolio value in one or more positions AND carrying a debit balance of $500,000 or more**; the concentrated position's maintenance requirement is **elevated to 50%**; only marginable equity positions count — **ETFs and options are excluded** from the concentration test. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25) **Checker correction (2026-11-25):** concentration plus debit alone do NOT trigger a CM call — the same page adds: "Concentration alone does not trigger a call. A call is only issued if the account is in a deficiency due to the elevated maintenance requirements." All three conditions must hold: >=70% concentration, >=$500,000 debit, AND a deficiency under the elevated 50% requirement.
- Resolve by reducing concentration below 70%, reducing the debit below $500,000, or covering the elevated requirement (example: a $100,000 CM call at a 50% elevated requirement requires selling **$200,000** of that position if met by selling it). (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- If unmet by the due date, the account is **restricted to liquidation only and Webull may liquidate positions to cover the call**; ONBP and instant buying power are unavailable while a CM call is active; CM calls are based on **4:00 PM ET closes / 8:00 PM ET holdings**. (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)

### Liquidation policy — can Webull sell without asking you? Yes.

- **Webull can force the sale of securities in your account** if equity falls below maintenance requirements under the law or Webull's higher house requirements, and **you remain responsible for any shortfall after such a sale**. (Source: "Margin Disclosure Statement - FINRA Rule 2264", https://www.webull.com/policy?id=OJHI2GCG24NSFPNA15B83T89JB_1.3, accessed 2026-11-25)
- **Webull can sell your securities without contacting you.** A firm is **not required to contact you for a margin call to be valid**, and even if it gave you a specific date to meet a call, it **can still sell immediately without notice** to protect its financial interest. (Source: "Margin Disclosure Statement - FINRA Rule 2264", https://www.webull.com/policy?id=OJHI2GCG24NSFPNA15B83T89JB_1.3, accessed 2026-11-25)
- **You are not entitled to choose which security is liquidated.** Because the securities are collateral for the loan, **Webull decides which security to sell**. (Source: "Margin Disclosure Statement - FINRA Rule 2264", https://www.webull.com/policy?id=OJHI2GCG24NSFPNA15B83T89JB_1.3, accessed 2026-11-25)
- **You are not entitled to an extension of time on a margin call**; an extension may be available under certain conditions, but it is not a right. (Source: "Margin Disclosure Statement - FINRA Rule 2264", https://www.webull.com/policy?id=OJHI2GCG24NSFPNA15B83T89JB_1.3, accessed 2026-11-25)
- Webull's margin-calls page adds, for Reg T calls specifically: **"Webull reserves the right to liquidate positions at any time to meet a margin call."** (Source: "Margin Calls in a Margin Account", https://www.webull.com/help/faq/10849-Margin-Calls-in-a-Margin-Account, accessed 2026-11-25)
- **You can lose more funds than you deposit** in a margin account; a decline in margined securities may require additional funds to avoid forced sale of those or other securities in the account. (Source: "Margin Disclosure Statement - FINRA Rule 2264", https://www.webull.com/policy?id=OJHI2GCG24NSFPNA15B83T89JB_1.3, accessed 2026-11-25)
- Liquidation **order/priority** (which positions Webull sells first — e.g., largest, most liquid, highest requirement): **UNKNOWN** — official docs reserve Webull's choice (above) and publish no priority order.
- Whether Webull gives a courtesy notification before liquidating in practice, and any intraday (same-day, before the due date) liquidation triggers beyond the RT "at any time" reservation: **UNKNOWN beyond the disclosure language above.**

### Options levels and margin for spreads specifically

**Levels (official Webull strategy pages):**

- **Level 1:** covered calls and cash-secured puts each require **Level 1** approval. (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25)
- **Level 2:** buying a single-leg call or put requires **Level 2**; a collar requires **Level 2**. (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25)
- **Straddles and strangles require Level 2 in a margin account** (not available on that basis in a cash account), and a **covered put requires a margin account with Level 2**. (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25)
- **Level 3 = spreads.** Back-ratio spreads require **Level 3**; front-ratio spreads require **Level 4** (ratio-spread page). (Source: "Trading Ratio Spreads", https://www.webull.com/help/faq/11036-Trading-Ratio-Spreads, accessed 2026-11-25)
- **Level 4 = naked options:** you must apply and be approved for **Level 4 in a margin account** (approval is not guaranteed); writing naked calls requires a **minimum net asset value of $10,000**. (Source: "Investors Education Naked Options", https://www.webull.com/learn/courseware/XZMAaL, accessed 2026-11-25)
- That official naked-options page states tradable naked underlyings are **for now S&P 500 stocks only, with index/ETF options to be supported at a later phase**, and that currently only **naked calls and puts** are available — short straddles/strangles are not yet available on that page. Treat any broader Level 4 list from secondary reviews as unverified against this page. (Source: "Investors Education Naked Options", https://www.webull.com/learn/courseware/XZMAaL, accessed 2026-11-25)

**Options buying power — general:**

- Options are **non-marginable securities and must be paid for in full** at purchase; options buying power is calculated **separately** from standard buying power. (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- In a **cash account, options buying power equals your overall buying power** (available cash). (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- In a **margin account, options buying power = the lesser of SMA or Margin Excess**. (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- Cash-secured short puts require buying power of **Strike Price × 100 × Number of Contracts**. (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)

**Spread margin / buying-power requirement (Level 3, margin account only):**

- To trade spreads in a margin account you must maintain a **minimum start-of-day margin equity of $2,000**, calculated as **Net Account Value minus pending ACH deposits and non-marginable positions such as options**; this is a regulatory minimum and applies **regardless of how small the trade is**. (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- **Credit spreads: buying-power requirement = spread width (difference between strikes) × 100 × number of contracts.** (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- **Two-sided strategies with unequal widths (iron condors, iron butterflies): the requirement is based on the wider of the two sides.** (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- **Debit spreads: the requirement is the premium paid to open the position.** (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- Examples from Webull: two **$90/$95 call spreads → 5 × 100 × 2 = $1,000** requirement; one iron condor with a **$5-wide call side and a $10-wide put side → 10 × 100 × 1 = $1,000** (wider side). (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)
- Note on the credit-spread formula: Webull's published formula above is stated as **full width × 100 × contracts** and does **not** state a deduction for the credit received in that formula. Whether the app nets the credit against the requirement at order entry: **UNKNOWN from the published formula** — verify on the order preview before trading. (Secondary sources commonly describe spread margin as width minus credit; do not assume Webull nets it without checking the preview.)
- Calendar/diagonal spread margin treatment at Webull (same-strike/different-expiry and different-strike/different-expiry): **UNKNOWN** — the official pages read define vertical/calendar/diagonal structures but do not publish a buying-power formula for calendar/diagonal spreads.
- **Level 4 (naked) buying power, for completeness:** minimum **NAV of $10,000** to place a naked call/put, then the requirement is the **highest** of the published formulas, including (underlying price × margin requirement % − out-of-the-money amount) × 100 and a **fixed $250 per contract** floor (with separate call/put formulas also listed). (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25)

### Webull-specific quirks worth knowing

- **Overnight session ≠ overnight buying power.** In Webull's separate overnight trading session (8:00 PM–4:00 AM ET), **margin usage is not available** — an order exceeding Cash Buying Power is rejected, and if the account holds **any short position, including covered options, overnight-session buying power is $0**. (Source: "All About Overnight Trading", https://www.webull.com/help/faq/10988-All-about-overnight-trading=, accessed 2026-11-25)
- **Leverage activation lag:** hitting $2,000 intraday does not turn margin on that day — it activates the **next business day's premarket** (see $2,000 gate above).
- **One margin account total:** Individual *or* Joint, not both (see account-types section).
- **Two clocks on every call:** RM/CM calculations use **4:00 PM ET closes as of 8:00 PM ET**; the $2,000 margin-equity test uses **4:00 PM ET**. After-hours moves do not rescue that day's RM call.
- **Strikes are a Webull enforcement layer on top of federal rules:** RT liquidation strikes last **a year**, and **4 strikes = 90 days liquidation-only, non-negotiable** (see RT call above).

---

*End of section 01. Companion sections should cover fees, options mechanics, and order types separately. All rates and rules above are as published on the access date (2026-11-25) and are subject to change — margin rates explicitly "without notice."*
## Options approval levels

### The master table (official)

Webull offers "up to four options trading levels. Cash accounts (including IRAs) can apply for up to Level 2, and margin accounts can apply for up to Level 4" (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25).

| Level | Strategies added at this level (cumulative — each level includes all lower levels) | Cash account | Margin account | IRA |
|---|---|---|---|---|
| **Level 1** | Covered Calls; Buy-Writes; Cash-Secured Puts (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25) | Yes | Yes | Yes (within Level 2 cap) |
| **Level 2** | Long Calls; Long Puts; Collars; Protective Puts; **plus, margin account required:** Protective Calls, Covered Puts, Long Straddles, Long Strangles (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25) | Yes — **this is the cash ceiling** | Yes | Yes — **this is the IRA ceiling** |
| **Level 3** | Credit Spreads; Debit Spreads; Long & Short Butterflies; Long & Short Iron Butterflies; Long & Short Condors; Long & Short Iron Condors; Back Ratio Call Spread; Back Ratio Put Spread (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25) | **No** | Yes, + $2,000 start-of-day margin equity to trade spreads | **No** |
| **Level 4** | Naked Equity Calls; Naked Equity Puts; Naked Index Calls; Naked Index Puts; Front Ratio Call Spread; Front Ratio Put Spread (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25) | **No** | Yes, + $10,000 minimum net account value to trade naked options | **No** |

Account-type ceilings are stated three separate times in the official docs, consistently:

- "Options trading is allowed up to Level 2" in a cash account, and a margin account gives "access to up to Level 4 options trading, including all available options strategies" (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25).
- "Cash accounts support options trading up to level 2" and "Margin accounts support options trading up to level 4" (Source: "What's the difference between margin and cash account?", https://www.webull.com/help/faq/351-What-s-the-difference-between-margin-and-cash-account/, accessed 2026-11-25).
- For IRAs specifically: "Options trading up to Level 2 is available, subject to approval. Strategies that require margin, such as spreads, are not allowed in an IRA" and "All Webull IRAs are cash accounts. Margin trading is not permitted" (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25).

### Level-by-level notes

**Level 1 — covered / cash-secured selling only.**
- A covered call "requires level 1 options approval" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- A cash-secured put likewise "requires options level 1 approval," defined as selling a put "while holding enough cash in the account to buy the underlying stock if assigned" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Buy-writes (buy stock + sell a covered call in one strategy) are listed at Level 1 on the Available Options Strategies page (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25). The Strategies Explained page gives buy-writes no separate level statement — **minor official-docs gap**.

**Level 2 — buying options, plus three margin-only exceptions most beginners miss.**
- Buying a single call or put ("long single-leg option") "requires level 2 options approval"; max loss is the premium paid (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- A collar "requires options level 2" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- **Long straddles are NOT available in a cash account even at Level 2:** "Level 2 options approval in a margin account is required to trade this strategy" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- **Long strangles are the same:** the strategy "requires a margin account with options level 2" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- **Covered puts are the same, and they carry undefined risk:** a covered put (short stock + short put) "requires a margin account with options level 2 approval" and its max loss is "unlimited if the stock rises significantly" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Protective calls are also flagged "(margin account required)" at Level 2, while protective puts are listed at Level 2 with no margin flag (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25). The Strategies Explained page has no separate protective-put / protective-call entry stating a level — **minor official-docs gap**; rely on the Available Options Strategies list.

> **Practical read for a cash account at Level 2:** covered calls, buy-writes, cash-secured puts, long calls, long puts, collars, and protective puts are in. Long straddles, long strangles, protective calls, and covered puts are out — not because of the level, but because they require a margin account.

**Level 3 — all spreads. Margin only, plus a $2,000 equity floor.**
- "To trade spreads, your account must meet both of the following requirements: A margin account with Level 3 options approval; A minimum start-of-day margin equity of $2,000" (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25).
- A vertical spread "requires approval for options level 3 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Calendar spreads and diagonal spreads are also stated to require "options level 3 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25). Note: calendar and diagonal spreads do **not** appear by name in the Level 3 list on the Available Options Strategies page — the two official pages are not perfectly in sync here (see Divergences). Both pages do agree on the related restriction: "Calendar spreads and diagonal spreads are not available for cash-settled index options" (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25), and calendar/diagonal spreads are "not available for VIX" (Source: "What's the difference between margin and cash account?", https://www.webull.com/help/faq/351-What-s-the-difference-between-margin-and-cash-account/, accessed 2026-11-25).
- Butterflies (entered for a net debit) require "options level 3 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Iron butterflies (entered for a net credit) require "options level 3 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Iron condors require "options level 3 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Condors (long & short) are listed at Level 3 on the Available Options Strategies page (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25), but the condor section of Strategies Explained states max gain/loss/breakevens **without stating a level** — **minor official-docs gap**; the Level 3 assignment rests on the Available Options Strategies list.
- Back ratio call and back ratio put spreads: "Level 3 approval is required for this strategy" for each (Source: "Trading Ratio Spreads", https://www.webull.com/help/faq/11036-Trading-Ratio-Spreads, accessed 2026-11-25).

**Level 4 — naked (uncovered) options. Margin only, $10,000 floor, restricted underlyings.**
- A naked call "requires options level 4 in a margin account"; max loss is unlimited (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- A naked put likewise "requires options level 4 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- "Options Level 4 allows for the uncovered selling of both calls and puts… If approved, a minimum net account value of $10,000 is required to trade these unsecured (naked) options" and "Level 4 strategies are only supported for stocks in the S&P500, indices, and certain index ETFs" (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25). **⚠ Official-source conflict (checker-flagged 2026-11-25):** Webull's own naked-options education page states the opposite for now: "For now, you can employ naked options strategies on S&P 500 stocks only. Index/ETF options will be supported at a later phase." (Source: "Investors Education Naked Options", https://www.webull.com/learn/courseware/XZMAaL, accessed 2026-11-25). The $10,000 minimum net account value is confirmed on multiple official pages; the tradable-underlyings list is NOT settled between Webull's own pages.
- Front ratio call and front ratio put spreads: "Level 4 approval is required for this strategy" for each — note the front ratio call spread's max loss is stated as "Unlimited" (Source: "Trading Ratio Spreads", https://www.webull.com/help/faq/11036-Trading-Ratio-Spreads, accessed 2026-11-25).
- Level 4 has extra, unspecified eligibility screening: "traders must meet certain eligibility requirements" — the official page does **not** enumerate them (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25). **The specific Level 4 eligibility criteria are UNKNOWN from official docs.**

### Mapping the strategies seen in the app's Discover menu

| Strategy as shown in the app | Required level (official) | Account type | Source |
|---|---|---|---|
| Covered call | Level 1 | Cash, margin, or IRA | Strategies Explained |
| Cash secured put | Level 1 | Cash, margin, or IRA | Strategies Explained |
| Long call spread (= call debit / vertical debit spread) | **Level 3** | **Margin only** | Strategies Explained (vertical debit spread) |
| Long put spread (= put debit / vertical debit spread) | **Level 3** | **Margin only** | Strategies Explained (vertical debit spread) |
| Short put spread (= put credit / vertical credit spread) | **Level 3** | **Margin only** | Strategies Explained (vertical credit spread) |
| Short call spread (= call credit / vertical credit spread) | **Level 3** | **Margin only** | Strategies Explained (vertical credit spread) |
| Long straddle | Level 2 | **Margin only** (despite being Level 2) | Strategies Explained |
| Long strangle | Level 2 | **Margin only** (despite being Level 2) | Strategies Explained |
| Long / short iron butterfly | **Level 3** | **Margin only** | Available Options Strategies; Strategies Explained |
| Long / short iron condor | **Level 3** | **Margin only** | Available Options Strategies; Strategies Explained |

Full citations for this table: (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25) and (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25).

### The application / approval process

**How to apply (official steps, mobile app):** Account (bottom center) → Account Management (top right) → select the account → **Option Trading Level** → **Apply for Options Trading** → follow the prompts. Desktop and website routes are also documented (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).

**Timing:** "Your options application is typically processed within 1-2 business days, or even immediately. You will receive a notification via email and an in-app message once a decision has been made" (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25). Status/result is viewed in the same Option Trading Level section used to apply (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).

**What the firm may ask you to prove:** If asked to verify, the three categories named officially are **trading experience, liquid net worth, and employment status** (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).
- Trading experience: Form 1099-B, monthly brokerage statements, or trade confirmations — from an **outside** brokerage (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).
- Liquid net worth: recent brokerage/bank statements, recent Forms W-2(G), bills of sale, or similar documents showing a static asset balance; "Income statements such as pay stubs, standard W-2 forms, 1040, etc., cannot be used for this purpose" (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).
- Employment status: recent pay stubs, employer-issued tax documents, or employment letters/contracts (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).
- Documents must be recent, bear your legal name as on the Webull account, and documents for accounts held by another person "cannot be considered" (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).

**How approval is decided:** "The firm will assess your options application and approve or reject it based on the information you provide" (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25). **Webull publishes no numeric thresholds** — no official minimum years of experience, income, or net worth per level was found on any official page read for this section. **Per-level experience/financial cutoffs: UNKNOWN (not disclosed officially).** Secondary roundups that quote specific experience/income figures for Webull levels conflict with each other and are not used here.

**Rejection and reapplying:**
- If Webull requests additional information and gets no response within **15 days**, the application is rejected (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).
- After a rejection, "you may need to wait up to 7 days before you can reapply" and "this reapply date cannot be expedited" (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).

**Upgrading to a higher level:** The official My Options Application page does **not** describe a separate "upgrade" button or upgrade criteria; the documented mechanism is submitting an application through the same Option Trading Level section (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25). **[Secondary]** Brokerage Review's summary of Webull's process states: "Investors can submit another application if they want a different options trading level, subject to Webull's review and approval" (Source: "Webull Options Levels 1, 2, 3, & 4 Requirements (2026)", https://www.brokerage-review.com/online-trading/options/webull-options-trading.aspx, accessed 2026-11-25). Treat "reapply for the higher level" as the working model, but note Webull's own page does not spell out an upgrade path in those words — **partially UNKNOWN from official docs**.

**Disabling options:** Disabling removes all options permissions; you must reapply to trade options again and "will not be permitted to reapply for at least 30 days after disabling" (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).

**Joint accounts (for completeness):** Both holders must apply; if approved for different levels, "the account will default to the lower approved level" (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25).

---

## Spreads & multi-leg rules

### Are spreads barred in cash and IRA accounts? Yes — ALL spreads, debit included

This is the most consequential rule in this section, so it is worth stating without hedging:

- The spread requirements are conjunctive and account-based, not risk-based: margin account **with Level 3** **and** $2,000 start-of-day margin equity (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25).
- Debit spreads are explicitly inside that rule, not exempted from it: a vertical debit spread "requires options level 3 in a margin account," with max loss equal to the net debit paid (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- Credit spreads are under the same rule: the vertical-spread definition covering both kinds "requires approval for options level 3 in a margin account" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).
- IRAs get the same answer in plain words: "Strategies that require margin, such as spreads, are not allowed in an IRA" (Source: "Trading in an IRA", https://www.webull.com/help/faq/11011-Trading-in-an-IRA, accessed 2026-11-25).

**Answer to the research question:** Yes — officially, spreads at Webull are margin-only, and that covers **all** spreads: vertical debit, vertical credit, calendar, diagonal, butterfly, condor, iron butterfly, iron condor, and back-ratio spreads. It is **not** only credit spreads. A debit spread's risk is defined and capped at the debit, but Webull still gates it behind a margin account. Do not assume another broker's cash-account spread policy applies here.

**Definitions (official):** "A credit spread generates a net premium received, while a debit spread requires a net premium paid upfront"; vertical = same expiration, different strikes; calendar = same strike, different expirations; diagonal = different strikes and different expirations (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25).

### Buying power — the core mechanics

**General options buying power:**
- "Options are non-marginable securities and must be paid for in full at the time of purchase," and options buying power is calculated separately from standard buying power, with stricter rules for using Instant Buying Power from pending ACH deposits (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25).
- Cash account: "your options buying power is the same as your overall buying power… based entirely on your available cash" (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25).
- Margin account: options buying power is "the lesser of your SMA or Margin Excess," so it tracks margin excess closely, with possible differences from SMA balance and "built-in buffers for risk management" (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25).

**Cash-secured puts (Level 1, the expensive one):** Required buying power = **Strike Price × 100 × Number of Contracts** — e.g., two $50-strike puts require $10,000 of options buying power (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25). The premium received does not reduce this requirement in the stated formula.

**Level 3 spreads (margin account):**
- Threshold first: "you must maintain a minimum start-of-day margin equity of $2,000," calculated as Net Account Value minus pending ACH deposits and non-marginable positions such as options; it "is a regulatory minimum and applies regardless of how small the trade may be" (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25).
- **Debit spreads: "the requirement is the premium paid to open the position"** (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25). So yes — in a margin account, a vertical debit spread's buying-power use is just the net debit (plus any fees), exactly matching its max loss.
- **Credit spreads: "the buying power requirement is calculated as: spread width (the difference between strike prices) × 100 × number of contracts"** (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25). ⚠️ Read this carefully: Webull's stated formula is the **gross width**, *not* the industry-common "width minus credit received." Yet the same broker's strategy page states a credit spread's max loss is "the difference between the strike prices minus the net premium received" (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25). So per the official text, buying power held (width) is **more** than max loss (width − credit). Whether the live app nets the credit in practice is **UNKNOWN from official docs** — see Divergences.
- Official worked example: two $90/$95 call spreads → 5 (width) × 100 × 2 (contracts) = **$1,000** requirement (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25).
- **Two-sided strategies (iron condor / iron butterfly):** "the requirement is based on the wider of the two sides" — official example: one iron condor with a $5-wide call side and a $10-wide put side requires 10 × 100 × 1 = **$1,000**, not the sum of both sides (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25).
- Buying-power formulas for calendar, diagonal, butterfly, and condor spreads individually: **not separately stated** on the Options Buying Power page beyond the credit/debit rules above — **UNKNOWN in that specific form**; do not extrapolate the vertical formula to calendars/diagonals without checking the live ticket.

**Level 4 naked options (for reference):** Minimum NAV of $10,000 "just to be eligible to place a naked call or put," then the requirement is the **highest** result among several formulas, including (underlying price × margin requirement % − out-of-the-money amount) × 100, a premium-based formula differing for calls vs. puts, and a fixed $250 per contract floor (Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25). The formulas as published are abbreviated/ambiguous in places — treat any Level 4 number as ticket-verified only. **Exact Level 4 margin computation: effectively UNKNOWN from the published text alone.**

**Spreads in a cash account — buying-power treatment:** There is none to describe. Because spreads cannot be opened in a cash account at all (Level 3 + margin required), the official docs give no cash-account spread buying-power formula (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25; Source: "Options Buying Power", https://www.webull.com/help/faq/657-Options-Buying-Power, accessed 2026-11-25). If a cash-account ticket appears to price a spread, it is not operating as a recognized spread — see the app-divergence note below.

### Multi-leg order handling, legging, and expiration risk

- **Legging in / out (official):** "Legging in and out of an options strategy involves executing the individual legs of the strategy at different times rather than simultaneously," and legging in "introduces the risk of adverse price movements between trades" (Source: "Legging In and Out", https://www.webull.com/help/faq/10609-Legging-In-and-Out, accessed 2026-11-25 — via official search-result text; full page read was rate-limited, see note at end). Webull states it "only support[s] legging into two-leg spreads, including vertical, calendar, and diagonal strategies," via Account → position → More Actions → "Build a Strategy on Current Position" (Source: "Legging In and Out", https://www.webull.com/help/faq/10609-Legging-In-and-Out, accessed 2026-11-25).
- **[Secondary]** Advanced multi-leg strategies can be created/traded on Webull's mobile app and desktop platform but are **not supported on the browser-based (web) platform**; entering a multi-leg strategy as a single order requires the app or desktop (Source: "Webull Options Levels 1, 2, 3, & 4 Requirements (2026)", https://www.brokerage-review.com/online-trading/options/webull-options-trading.aspx, accessed 2026-11-25). No official Webull page read for this section stated the platform restriction — **officially UNKNOWN, secondary-supported**.
- **[Secondary]** Legging into a spread leg-by-leg "introduces execution, price, and margin risks," and the order in which legs are opened "can affect the position's buying-power requirements and risk exposure"; legging out (closing legs individually) likewise "can change the position's risk and buying-power requirements" (Source: "Webull Options Levels 1, 2, 3, & 4 Requirements (2026)", https://www.brokerage-review.com/online-trading/options/webull-options-trading.aspx, accessed 2026-11-25; Source: "Webull Options Spreads (Iron Condor) in 2026", https://www.brokerage-review.com/online-trading/options/webull-multi-leg-options.aspx, accessed 2026-11-25). This matches the official legging page's risk warning in substance.
- **Combo / net-price order mechanics** (e.g., whether a spread order is guaranteed to fill as a unit at a net debit/credit limit, and which order types are allowed on multi-leg tickets): **UNKNOWN from the official help pages read** — no official page found in this research states combo order types or unit-fill guarantees for spreads. Verify on the live ticket before relying on it.
- **Expiration is where "defined risk" can break (official):** Clients are "expected to close any near-the-money, at-the-money, or in-the-money option positions prior to the close on expiration date" if they don't intend to exercise or can't support exercise; otherwise "Open options positions will be liquidated by Webull" if there isn't enough overnight buying power to support exercise — in both margin and cash accounts (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25).
- **Expiration cutoffs (official, via search-result text):** "Single-leg options cannot be opened after 3:40 PM ET, and multi-leg strategies cannot be opened after 3:00 PM ET" on expiration day (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25 — via official search-result text; full page read was rate-limited).
- **Spread expiration / pin risk (official, via search-result text):** "Spreads are often considered 'defined-risk' trades… Spread Expiration Risk occurs when an exercise or assignment creates an unhedged underlying position, potentially altering the risk profile and margin requirement" — the page illustrates risk shifting from a defined $10,000 to a potential $100,000 assignment, "known as 'pin-risk'" (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).

### Official disclosure documents worth bookmarking

Every official options page above ends with the same instruction: read these **before** trading options.

1. **Characteristics and Risks of Standardized Options** (the OCC "ODD") — linked from Webull's options pages to www.theocc.com (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25).
2. **Option Spread Risk Disclosure** (Webull-hosted, u1sweb.webullfinance.com) — linked alongside the ODD on the same pages (Source: "My Options Application", https://www.webull.com/help/faq/10979-My-Options-Application, accessed 2026-11-25). Read this one specifically before any first spread.
3. **Webull Financial Options Agreement (Omnibus)** — "To learn more details about the terms and conditions of options trading on Webull, please read the Webull Financial Options Agreement (Omnibus)" (Source: "Available Options Strategies", https://www.webull.com/help/faq/10980, accessed 2026-11-25). An older hosted PDF of the Webull Financial Options Agreement states the customer will read the Characteristics and Risks document and acknowledges that writing an option "without depositing or owning the underlying security" carries "potentially unlimited" risk of loss (Source: "WEBULL FINANCIAL OPTIONS AGREEMENT", https://pic.webull.com/PDFs/WEBULL_FINANCIAL_OPTIONS_AGREEMENT.pdf, accessed 2026-11-25 — via search-result text; PDF not opened in full).
4. **Disclosures hub:** Webull's Disclosures page repeats that options investors "can rapidly lose the value of their investment… Losses can potentially exceed the initial required deposit" and points to the ODD at webull.com/policy (Source: "Disclosures - Webull", https://www.webull.com/help/faq/10838-Disclosures, accessed 2026-11-25 — via search-result text).

---

## Divergences: official docs vs. the live app (observed 2026-11-25)

App observations below are the ground-truth context supplied for this research; doc statements are cited above.

1. **App offered only Level 1 and Level 2 in the application vs. docs describing four levels.** No divergence in substance: the account in question is a **cash** account, and docs cap cash accounts at Level 2. The app simply did not present inapplicable levels. Consistent.
2. **App popup: "Options level 3 and 4 strategies are only available in margin accounts" vs. docs.** Consistent — docs require a margin account for Level 3 spreads and Level 4 naked options. The popup's wording is slightly broader than the docs (Level 3/4 *approval* is a margin-account application in the docs' framing), but the practical effect is identical.
3. **Level 2 status page lists only covered calls, cash-secured puts, buying calls and puts vs. docs listing collars, protective puts, protective calls, covered puts, straddles, strangles at Level 2.** Apparent divergence, explainable: collars/protective puts may simply not be displayed as headline items, and straddles/strangles/covered puts/protective calls are margin-only Level 2 strategies that correctly do not apply to a cash account. Docs remain broader than the app's status display — **flagged: do not treat the app status page as the complete Level 2 list.**
4. **Debit-spread ticket: $375.12 buying power in a margin context vs. $10,502.12 in a cash context.** The margin figure matches the official rule exactly (debit spread requirement = premium paid). The cash figure matches **no** official spread formula — because officially the trade cannot be placed as a spread in cash at all. $10,502.12 is consistent in shape with the short leg being treated on a fully cash-secured basis (strike × 100 ≈ the cash-secured put formula), i.e., the ticket appears to price the legs without spread recognition. **Why the app shows a priceable cash ticket at all, instead of only blocking the trade: UNKNOWN from official docs — flagged as the section's most important doc-vs-app gap.** Practical rule: the cash number is not a "cost of spreads in cash accounts"; it is evidence spreads are not recognized in cash accounts.
5. **Credit-spread buying power: docs say gross width; common industry practice (and Webull's own max-loss formula) say width − credit.** Internal official-docs tension, flagged above. Until verified on a live margin ticket, budget credit spreads at **full width** per the Options Buying Power page.
6. **Instant Level 2 approval in the app vs. docs saying "typically processed within 1-2 business days, or even immediately."** Consistent — "even immediately" covers the observed instant approval.

## UNKNOWN list — options & spreads (official docs do not settle these)

- Per-level numeric approval criteria (minimum experience years, income, net worth, liquid net worth) — not published officially.
- Specific Level 4 eligibility requirements beyond the $10,000 minimum net account value and the S&P 500 / index / certain index ETF underlying restriction.
- A documented "upgrade" procedure distinct from submitting a new application (official page is silent; secondary source says submit another application).
- Whether the live platform nets credit received against credit-spread buying power (docs state gross width; max-loss formula implies net).
- Combo order types, unit-fill/net-price guarantees, and order handling for multi-leg orders (no official help page found stating them).
- Separate buying-power formulas for calendar, diagonal, butterfly, and condor spreads (only credit vs. debit and wider-side rules are stated).
- Exact Level 4 naked-option margin computation (published formulas are abbreviated).
- Why a cash-account ticket displays a (very large) buying-power figure for a debit spread instead of only refusing it.
- Platform restriction for multi-leg orders (mobile/desktop only, not web) — secondary-supported only, not found on an official page read here.
- Separate level statements in Strategies Explained for buy-writes, protective puts, protective calls, and condors (levels rest on the Available Options Strategies list).

## Sources — options & spreads

**Official (webull.com / Webull-hosted):**
- "Available Options Strategies" — https://www.webull.com/help/faq/10980
- "Options Strategies Explained" — https://www.webull.com:443/help/faq/10981-options-strategies-explained
- "Trading Ratio Spreads" — https://www.webull.com/help/faq/11036-Trading-Ratio-Spreads
- "My Options Application" — https://www.webull.com/help/faq/10979-My-Options-Application
- "Options Buying Power" — https://www.webull.com/help/faq/657-Options-Buying-Power
- "What types of accounts can I open with Webull?" — https://www.webull.com/help/faq/8-Account-Types
- "What's the difference between margin and cash account?" — https://www.webull.com/help/faq/351-What-s-the-difference-between-margin-and-cash-account/
- "Trading in an IRA" — https://www.webull.com/help/faq/11011-Trading-in-an-IRA
- "Legging In and Out" — https://www.webull.com/help/faq/10609-Legging-In-and-Out *(search-result text only; full-page read was rate-limited with HTTP 429 during research — re-verify on next pass)*
- "Option Expiration, Exercise, Assignment, and the Potential Risks" — https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks *(search-result text only; same rate-limit note)*

**Secondary (labeled in text):**
- "Webull Options Levels 1, 2, 3, & 4 Requirements (2026)", Brokerage Review — https://www.brokerage-review.com/online-trading/options/webull-options-trading.aspx
- "Webull Options Spreads (Iron Condor) in 2026", Brokerage Review — https://www.brokerage-review.com/online-trading/options/webull-multi-leg-options.aspx

*Not financial advice. Options involve risk, including loss of the entire premium and, for short/naked positions, losses beyond the amount paid.*
## Paper trading

### What it is

- Paper trading is "a simulated trading experience that allows you to practice buying and selling assets without using real money" using "a virtual account funded with simulated cash." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Paper trading order buttons are "clearly marked in orange for easy identification," to distinguish paper from live trading. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Webull markets paperTrade as free, with "Unlimited virtual funds" and "Reset Anytime — Feel free to reset, reload, and retry your trial whenever you want." (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)

### What you can paper trade

- "Our platform supports paper trading for stocks, ETFs, options, crypto, futures, and events." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- "Options paper trading supports all options strategies available for live trading." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- The paperTrade product page adds: "Trade US stocks during regular hours, pre-market, after-hours and overnight sessions" on a "24/5" basis, and "Nonstop weekend paperTrade available for Crypto & Event Contracts." (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)
- Multi-leg options are explicitly marketed for paper: "Safely deploy sophisticated, multi-leg options strategies like butterflies, condors, and spreads in paperTrade." (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)

### New system vs. legacy system — the single most important structural fact

Webull currently runs **two** paper trading systems side by side, and many confusing app behaviors are explained by which one you are in.

- "The new paper trading system is designed to more closely replicate the live trading experience, including support for overnight trading, more order types, and more advanced options strategies. The legacy paper trading system remains available on all platforms but does not fully mirror live trading functionality." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- "The new paper trading system is currently available only on the mobile and desktop apps" — paper trading in general is available on mobile, desktop, and web (WebTrade). (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Order types — New: "market, limit, stop, stop limit, trailing stop, conditional, algo, and group orders like OCO, OTO, and OTOCO"; Legacy: "market, limit, stop, stop limit, trailing stop, and group orders like OCO, OTO, and OTOCO" (no conditional or algo). (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Options strategies — New: "Supports all options strategies available for live trading, including Level 3 and Level 4 strategies"; Legacy: "Limited to Level 1 and Level 2 options strategies." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- "Legging in or Out & Rolling Options" is supported in the new system and "Not supported" in legacy. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Overnight trading is supported in the new system and "Not supported" in legacy. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Order record exports: new system — mobile app only; legacy — desktop app only. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- "If you had positions in the legacy paper trading system, you can import those positions into the new system. Once the positions have been imported, you will no longer be able to place trades in the legacy paper trading system." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)

**Access paths (official):**

- Mobile: Markets → paperTrade → "Switch to Paper Trading" or "Continue to legacy paperTrade." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Desktop: "Legacy paperTrade" in the left navigation → "More advanced paper trading" for the new system, or "Not Now" for legacy. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- WebTrade: "Paper Trading" in the left navigation → choose a layout. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Switching back to live — Mobile: Account → paperTrade Overview → "Switch to live trading"; Desktop: toggle next to the account at top right → "Switch to live trading." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- The product page describes this as a "One-Tap Switch" between live and paper, with "Distinct visual themes" / distinct themes to prevent account confusion. (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)

### Paper sub-accounts: Individual Cash, Individual Margin, Futures, Events

**App observation (from a live account, not official documentation):** the new paper system shows separate paper sub-accounts — Individual Cash, Individual Margin, Futures, and Events — and spreads in paper mode required the paper Margin account context.

What official documentation actually confirms, and what it does not:

- Official live-account documentation lists the corresponding live account types: "Individual (Cash or Margin; you may open one of each)", "Futures", and "Event", among others (IRA, Advisor, Entity, Joint, Custodial, Crypto). (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25)
- The paper-trading help page's reset instructions imply **more than one paper account exists and is reset individually**: on mobile you "Select the account you would like to reset" before selecting "Reset Account." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- The paperTrade product page says account rules are "Synchronized" with live in specific ways: "No PDT Restrictions — Day trade without limits", margin tracking ("Track initial and maintenance margins in real time. Experience margin calls and liquidations"), and corporate-action simulation ("From equity dividends to options exercises and expirations, asset events are mimicking real-world logic"). (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)
- **UNKNOWN — paper sub-account list:** No official Webull page found in this research enumerates the paper sub-accounts by name (Individual Cash / Individual Margin / Futures / Events) or explains how they relate to each other (separate balances, separate buying power, whether funds move between them). The observed list is consistent with the live account-type list and with the asset classes Webull says can be paper traded, but it is not officially documented in the sources retrieved.
- **UNKNOWN — why spreads need the Margin paper account:** Official docs confirm the new paper system supports all live options strategies including Level 3/4, and that live cash accounts are limited for options ("Options trading is allowed up to Level 2" in a cash account, per the account-types page). (Source: "What types of accounts can I open with Webull?", https://www.webull.com/help/faq/8-Account-Types, accessed 2026-11-25) That makes the observed "spreads require the Margin paper account" behavior plausible and consistent with live rules, but Webull does not state the paper-specific rule in the paper-trading help page retrieved. Treat as **consistent-but-unconfirmed**.

### Starting balances and buying power

- **UNKNOWN — official starting balance per paper account:** The current official paper-trading help page does **not** state a starting dollar amount. It says only that legacy reset lets you "Input a new amount" / "Enter an amount and select Reset" (see Reset, below), and the product page says "Unlimited virtual funds." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25) (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)
- *Secondary:* Multiple secondary guides report a $1,000,000 starting virtual balance per paper account, resettable/customizable — e.g., "Webull provides a starting balance of $1,000,000 in fake funds… this balance and your profit/loss can be reset at any time." (Source: "How To Use Webull Demo Account: Complete Paper Trading Guide 2025" — secondary, https://forex.wikibit.com/en/education/news/How T-202509041134670409.html, accessed 2026-11-25) A third-party developer doc likewise states "Each paper account starts with $1,000,000." (Source: "Webull · TradeLabs Docs" — secondary, https://www.tradelabs.org/docs/reference/brokers/webull/, accessed 2026-11-25)
- **UNKNOWN** which paper sub-accounts carry which allocation; no official statement decomposes a paper total by sub-account.
- **UNKNOWN — the $500 options buying power figure** observed in the paper Margin account: no official source found explains a $500 options buying power allocation, cap, or default in paper mode. Do not generalize it; it may be account-state-specific (e.g., residual after positions, a strategy-specific buying-power effect, or a display field with a different meaning). Needs an in-app check with no open positions after a fresh reset to interpret. **Resolved 2026-11-25: the account holder states he set the $500 figure manually** to mirror a realistic small-account real-money scale — a user setting, not a platform behavior. The official-docs gap above stands (no published allocation rule), but the observed figure itself is explained.
- **UNKNOWN — whether the new system's balance can be set to a custom amount at reset:** Legacy reset explicitly accepts a user-entered amount (below). The new-system mobile/desktop reset steps in the official help page mention only "Reset Account" / "Reset Paper Account" with no amount field described. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)

### Paper trading hours and the "cannot place orders" refusal

- New system: "Our platform allows paper trading of eligible stocks and ETFs 24 hours a day, Monday through Friday." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Options paper: "For options paper trading, available hours are 9:30 AM to 4:00 PM ET, excluding select index options that trade until 4:15 PM ET." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Legacy: "Legacy stock and ETF paper trading supports trading only from 4:00 AM to 8:00 PM ET, Monday through Friday." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- A separate official options-paper page is blunter: "No, there is no extended market hours trading for options. You can trade options during regular market hours (9:30 to 16:00 ET)." (Source: "Options Paper Trading", https://www.webull.com/learn/vhM3dT/CS5sgv, accessed 2026-11-25)

**Explaining the observed refusal** — popup: *"You cannot place orders at this moment. Available trading hours are: 9:30 a.m.–4:00 p.m. ET"*, order **not queued**:

- That exact 9:30 AM–4:00 PM ET window matches **options paper trading hours** (and regular-hours-only instruments generally), not stock/ETF paper hours in either system (24h new; 4 AM–8 PM legacy). If the attempted order was an options order, the refusal and the non-queuing are exactly what official paper-options hours predict.
- If the attempted order was a stock/ETF order, the refusal would be a **divergence** from the published new-system 24-hour and legacy 4 AM–8 PM paper windows — possible causes (legacy context, a market order, or an ineligible symbol) are **UNKNOWN** from documentation alone.
- Market orders add a second restriction even inside paper: see fills, next section.

### Paper fills: real quotes, but simulated execution

- Product page: "Orders are processed and filled against real-time data" and paperTrade is powered by "live market Level 2 data." (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)
- Help page fill rules: "Market orders are only executed during regular trading hours (9:30 AM to 4:00 PM ET) and fill immediately at the current market price. Limit orders, including those placed during extended hours, may execute during full trading hours. Other order types, such as stop orders and stop-limit orders, will only fill when the specified price or condition is met." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Fill trigger is trade-based, not quote-based: "The execution of orders in paper trading depends on trading activity and the last traded price. If there is no trading volume after you place an order, it will not be filled." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- *Secondary summary of Webull's older how-to guide:* paper trades execute "based on the last price in real-time quotes instead of the bid and ask quotes" and "Orders are executed when the price matches, regardless of volume." (Source: "How to Place a Paper Trade" — Webull Singapore learn page, secondary for US purposes, https://www.webull.com.sg/learn/5c81Jd/1sUD0m?hl=en, accessed 2026-11-25) Note the tension with the current US help page's "depends on trading activity… if there is no trading volume… it will not be filled" — the US help page governs for a US account; flag the older guide as superseded/regional.
- **Options quotes delay:** "The quotes in paper trading are the same as the real market quotes. You will be offered the same real-time quote if you have subscribed to the OPRA quotes on your real account, or you will see the quotes with 15 mins delay." (Source: "Options Paper Trading", https://www.webull.com/learn/vhM3dT/CS5sgv, accessed 2026-11-25)
- **Options simulator differences from live (official disclaimer, via search snippet of the policy page):** the Option Paper Trading Simulator "does not restrict orders that exceed the available size of inventory in the market" (no liquidity/size restriction), allows opening option positions "until the close on expiration date" whereas live Webull restricts opening orders on expiration day earlier, and market data is 15-minute delayed unless OPRA-subscribed. (Source: "Webull - Policy" — Option Paper Trading Simulator Disclaimer, https://www.webull.com/policy?id=2QIOPRDK0S8OBBRBG6ABR5LKFA_2.0, accessed 2026-11-25) *Checker upgrade (2026-11-25): the full policy page was opened during independent verification and the wording above matches it.*
- Partial fills in paper: **UNKNOWN.** No official paper-trading source retrieved describes partial-fill simulation. Given fills key off last traded price, treat paper fills as best-case/simulated and not evidence of live fill quality — that caution is the KB author's, based on the documented fill model above.
- Paper order types (product page summary): "Utilize Limit, Market, Stop, Stop-Limit, OCO, and Trailing Stops" — a subset of the fuller new-vs-legacy table above. (Source: "Practice Risk-Free Trading with Real-Time Market Data | Webull paperTrade", https://www.webull.com/paper-trading, accessed 2026-11-25)

### Resetting a paper account

Official steps (Source for this whole subsection: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25):

- **New system, Mobile App:** Switch to paper trading → Account → select the account you would like to reset → **Reset Account**.
- **New system, Desktop App:** Select your account at the top right → **Reset Paper Account**.
- **Legacy, Mobile App:** Markets → paperTrade → pencil icon next to Net Account Value → input a new amount.
- **Legacy, Desktop App:** Paper Trading → Paper Account Detail widget → blue **Reset** button → enter an amount → Reset.
- Legacy data can also disappear without a manual reset: "Inactivity: If there is no activity in your paper trading account for 180 days, all trading and profit/loss data will be cleared automatically" and "Platform update: If you have recently updated your desktop platform, your paper trading data may have been reset" — both stated for legacy paper trading. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- **UNKNOWN:** whether a new-system reset wipes positions, open orders, and history in all cases, and whether it restores a fixed default or a chosen amount — the official new-system steps do not say. *Secondary* guides say a reset wipes positions/history/P&L and restores the default balance. (Source: "Webull Paper Trading: How to Test a Strategy Before Real Money" — secondary, https://aistocktradingbots.com/blog/webull-paper-trading/, accessed 2026-11-25)

### Paper P&L and exports

- Paper P&L is viewable in both systems — Mobile: Account → P&L tab → Account P&L or Symbol P&L; Desktop: Account → Performance widget; WebTrade: Paper Trading → Widgets → Trade → Account Details. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- Order-record export — Mobile (new system): Account → History → download icon; Desktop (legacy): Orders widget → three-line icon → Export Records. (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)

### Paper competitions and events

- Webull's own company FAQ says: "Yes. Webull offers paper trading and trading competitions, allowing users to practice strategies and build confidence in a risk-free environment." (Source: "Who We Are" / "What is Webull Financial LLC", https://www.webull.com/help/faq/4-What-is-Webull-Financial-LLC, accessed 2026-11-25)
- Historical example: the 2019 "Webull WeTrader Competition" was a five-week paper trading competition (Oct 7–Nov 8, 2019) with weekly prizes and a grand-prize round. (Source: "Webull Announces Competition Aimed At Giving Back to Traders and Community", https://www.webull.com/blog/9-Webull-Announces-Competition-Aimed-At-Giving-Back-to-Traders-and-Community, accessed 2026-11-25)
- **UNKNOWN — any currently running US paper competition:** No current US paper-trading competition was found in official Webull help/product pages in this research. Competitions appear to be episodic promotions, not a standing feature. (A Webull Canada "Bull Run Challenge" and a Young Investors Society school competition using Webull paper accounts exist in secondary sources; neither is a standing US retail feature.)

## Order types, time-in-force & trading hours

### Order types — stocks/ETFs (equities)

Official table (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25):

| Simple order types | Group order types |
|---|---|
| Limit | Take-Profit/Stop-Loss (bracket) |
| Market | One-Cancels-the-Other (OCO) |
| Sell Stop | One-Triggers-the-Other (OTO) |
| Stop Limit | One-Triggers-a-One-Cancels-the-Other (OTOCO) |
| Conditional | |
| Trailing Stop | |

Definitions from the same page:

- **Market:** "executed immediately at the current market price. The fill price may differ from the price displayed… Market orders do not provide control over the execution price." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Limit:** "activated at a price you specify and executes at that limit price or better. If the market price does not reach your limit, the order will not be filled." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Stop (stop-market):** "converts to a market order once the stop price is reached… The execution price of a stop order is not guaranteed." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Stop-limit:** "activates at a stop price and executes at the specified limit price or better" and "may not execute fully or at all in volatile or fast-moving markets." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Trailing stop:** "dynamic stop price that adjusts as the market price changes… trails the market price by a specified amount. Note, Trailing Stops are not available for GTC orders." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Bracket (take-profit/stop-loss):** "a main (parent) order along with sub-orders for take-profit and stop-loss. When the parent order is filled, the sub-orders are activated." Stop-loss and take-profit "must be set at least 0.1% apart based on the stock's price." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **OTO:** "When the parent order is filled, the sub-orders will be activated and won't affect each other." **OCO:** "If one order is filled, the other orders are automatically cancelled." **OTOCO:** "When the parent order is filled, the sub-orders will be activated. Once one of the sub-orders is filled, the rest of the sub-orders are cancelled." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Conditional orders:** "triggers based on the movement of stocks, indexes, or options contracts. Conditional orders are only accessible through the Webull mobile app and work only during regular trading hours." Variants listed: Limit Conditional, Market Conditional, Stop Loss Conditional, Stop Limit Conditional. (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- Webull's stock-trading page summarizes "11 stock order types": simple — Limit, Market, Stop, Stop-Limit, Trailing Stop; group — Stop-Loss/Take-Profit (bracket), OTO, OCO, OTOCO. (Source: "Commission-Free Stock Trading on Webull", https://www.webull.com/stock-trading, accessed 2026-11-25)
- API-only extras (developer docs, not the retail ticket): the Stock Orders API also lists MARKET_ON_OPEN, MARKET_ON_CLOSE, and LIMIT_ON_OPEN as "institutional only," plus algorithmic orders and combo types NORMAL/MASTER/STOP_PROFIT/STOP_LOSS/OTO/OCO/OTOCO. (Source: "Stock Trading | Webull API", https://developer.webull.com/apis/docs/trade-api/stock/, accessed 2026-11-25) Beginners should not expect MOO/MOC/LOO on the normal order ticket — **UNKNOWN** for retail availability, and the API doc's "institutional only" label points to no.

### Order types — options (single-leg and multi-leg)

- Official options order-type list: **Market, Stop Limit, Take-Profit/Stop-Loss, Trailing Stop, Limit.** (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25) Note: no plain stop-market and no OCO/OTO/OTOCO listed for options on this page.
- Multi-leg/strategy trading is a strategy layer on top of those order types. Official strategy definitions include: covered call, cash-secured put, long single-leg, straddle, strangle, collar, covered put, and spreads — vertical, calendar, diagonal, butterfly, condor, iron butterfly, iron condor, and ratio spreads. "A spread is an option strategy that involves simultaneously buying and selling two or more options of the same type (calls or puts) on the same underlying asset." (Source: "Options Strategies Explained", https://www.webull.com:443/help/faq/10981-options-strategies-explained, accessed 2026-11-25)
- Extended-hours options (live) support "Single-leg and multi-leg orders (stock-tied order types are excluded)" — confirming multi-leg orders exist as a live order category, with stock-tied (e.g., covered-stock/buy-write style) orders excluded in that session specifically. (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)
- **UNKNOWN — retail options default order type:** No official page retrieved states the default order type on the options ticket. Do not assume market or limit; check the ticket itself. (Secondary options guides warn that options market orders carry wide-spread risk, but that is advice, not a Webull default rule.)

### Order types — other asset classes (for completeness)

- **Futures:** Limit, Market, Stop Limit, Sell Stop, Trailing Stop, Take-Profit/Stop-Loss. (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25) A dedicated futures page lists the same set as Market, Limit, Stop Limit, Stop Market, Trailing Stop, and Take-Profit/Stop-Loss (OCO), noting both OCO legs are live simultaneously and both can execute in volatility. (Source: "Futures Order Types and Durations, Trading Hours, and Availability", https://www.webull.com/help/faq/11184-Futures-Order-Types-and-Durations, accessed 2026-11-25)
- **Event Contracts:** Limit and Quick Order only. (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **Bonds:** Limit only. (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)

### Time-in-force (TIF)

**Stocks/options/futures — the core rule:**

- For US stocks, options, and futures, the standard TIF choices are **DAY and GTC**. Webull's OpenAPI reference (via a third-party mirror of the official schema) states: "U.S. Stock, Futures, and Options trading support the following Time in Force (TIF) values: DAY and GTC." (Source: "dp-exchange-webull — common-order-replace" — secondary mirror of Webull OpenAPI schema, https://github.com/distortionpoint/dp-exchange-webull/blob/HEAD/docs/reference/webull/openapi/common-order-replace.md, accessed 2026-11-25) The futures help page independently confirms futures support exactly two durations: Day and GTC. (Source: "Futures Order Types and Durations, Trading Hours, and Availability", https://www.webull.com/help/faq/11184-Futures-Order-Types-and-Durations, accessed 2026-11-25)
- **Day (stocks):** "A day order automatically expires at market close (4 PM EST) if not filled. If extended hours trading is included, the order will be canceled at 8 PM EST." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **GTC (stocks):** "remains active until it is either filled or canceled. Generally, GTC orders expire 90 calendar days after placement. They can be placed during both regular and extended hours and can be modified or canceled at any time. GTC orders are canceled in the event of a corporate action… If extended hours are not selected, GTC orders will pause at 4:00 PM ET and resume at 9:30 AM ET the following trading day." (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- **⚠️ Official-source conflict on GTC length:** Webull's Order Handling Disclosure says GTC orders "remain active over a period of up to 60 calendar days" for US equities and options. (Source: "Webull Order Handling and Payment for Order Flow Disclosure", https://www.webull.com/policy?id=QAJQT6NMKOBQEHCA35103BQV7B_1.8, accessed 2026-11-25) The help page says 90 days (above); the API schema says "typically 60 days." **Treat GTC life as 60–90 days, UNKNOWN exact,** and do not rely on a GTC order surviving past 60 days without checking it.
- **Trailing stops:** DAY only in effect — "Trailing Stops are not available for GTC orders" (help page, above), and the API lists TRAILING_STOP_LOSS as "Only supports DAY time in force." (Source: "Stock Trading | Webull API", https://developer.webull.com/apis/docs/trade-api/stock/, accessed 2026-11-25)
- **Overnight session:** "Only day orders are supported in the overnight session. Day orders will remain open until the end of the overnight trading session. If un-filled, the order will be automatically cancelled at 4:00 AM ET." (Source: "All About Overnight Trading", https://www.webull.com/help/faq/10988-All-about-overnight-trading=, accessed 2026-11-25)
- **24 Hour Market GTC quirk:** "GTC orders placed for 24 Hour Market trading are subject to a maintenance period from 7:55 PM to 8:00 PM ET. During this five-minute period, the order will not be active." (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25)
- **Default TIF:** **UNKNOWN** officially. No retrieved official page states the ticket default. The API requires TIF as an explicit parameter (DAY or GTC). (Source: "Stock Trading | Webull API", https://developer.webull.com/apis/docs/trade-api/stock/, accessed 2026-11-25) In practice the ticket must be checked per order — beginners should verify DAY vs. GTC before submitting, every time.

**Where IOC / FOK / GTD actually exist at Webull:**

- **Event Contracts:** "Day, IOC, FOK, GTC, and GTD" — Limit: all five; Quick Order: all five; Quick Order (USD): FOK only. Definitions: IOC "fills whatever it can immediately, and any remaining quantity is canceled right away"; FOK "The entire order must fill immediately. If it cannot fill in full, it is canceled"; GTD "stays active until it fills, you cancel it, or the date and time you selected arrives." Event-contract Day orders cancel "at 12:10 AM ET the following day." (Source: "Event Contract Order Types and Durations", https://www.webull.com/help/faq/11169-Event-Contract-Order-Types-and-Durations, accessed 2026-11-25)
- **Crypto:** market orders are IOC in effect ("Market orders are Immediate or Cancel (IOC); if not filled within 5 seconds, any unfilled portion will be automatically canceled"), and crypto supports Day/IOC/GTC per its execution-rules page. (Source: "Execution Rules and Order Types", https://www.webull.com/help/faq/11092-Execution-Rules-and-Order-Types, accessed 2026-11-25)
- **Stocks/options:** IOC and FOK are **not** listed as retail TIF options for US stocks/options in any official source retrieved. Do not expect them on the stock/options ticket. **UNKNOWN** if any advanced/desktop ticket exposes them; official documentation points to DAY/GTC only.

**Extended-hours designations are a separate axis from TIF:**

- The Order Handling Disclosure frames it as: Day (regular only, 9:30 AM–4:00 PM ET), **Day + extended-hours** (active 4:00 AM–8:00 PM ET, "only available for limit orders… This does not apply to US listed options"), GTC (regular sessions only), and **GTC + extended-hours** (4:00 AM–8:00 PM ET, limit orders only, up to 60 calendar days per that disclosure). (Source: "Webull Order Handling and Payment for Order Flow Disclosure", https://www.webull.com/policy?id=QAJQT6NMKOBQEHCA35103BQV7B_1.8, accessed 2026-11-25)
- The API expresses the same axis as `support_trading_session`: CORE (regular only), ALL (extended incl. pre/after), NIGHT (night session only). (Source: "Stock Trading | Webull API", https://developer.webull.com/apis/docs/trade-api/stock/, accessed 2026-11-25)

### Trading hours — stocks and ETFs (live)

| Session | Hours (ET) |
|---|---|
| Pre-market (extended) | 4:00 AM – 9:30 AM |
| Regular market | 9:30 AM – 4:00 PM |
| After-hours (extended) | 4:00 PM – 8:00 PM |
| Overnight | 8:00 PM – 4:00 AM, Sunday–Thursday |

- Official session table: Regular 9:30 AM–4:00 PM; Extended 4:00 AM–9:30 AM and 4:00 PM–8:00 PM; Overnight 8:00 PM–4:00 AM; and "Only limit orders can be placed outside of regular trading hours." (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25)
- To trade extended: Mobile — Trade → Trading Hours dropdown → "Include Ext."; Desktop — Trade widget → Trading Hours → "Include Extended Hours"; WebTrade — Trade → Extended Hours dropdown → "Yes." (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25)
- To trade across all sessions: select "24 Hour Market" in the Trading Hours dropdown, with Limit as the order type. (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25)
- Extended-hours limitations (official): no order-protection/best-price rule, "Increased volatility and lower liquidity," limited participation — "Some securities, including options (with certain index and equity exceptions), warrants, rights, OTC stocks, and fractional shares, are not available for trading during extended hours," and "Limit orders only." (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25)
- Overnight specifics: "operates from 8:00 PM to 4:00 AM ET, Sunday through Thursday" via overnight alternative trading systems, enabling "24 hours a day, 5 days a week (for select securities)"; eligible securities carry a "24H" icon and the list is in the mobile Markets tab. (Source: "All About Overnight Trading", https://www.webull.com/help/faq/10988-All-about-overnight-trading=, accessed 2026-11-25)
- Overnight rules: "Shorting is not available"; "Only LIMIT orders are available. Market, Stop, Stop Limit and Trailing Stop orders are not available"; "Fractional orders are not available"; "Margin usage is not available… If your order's dollar amount exceeds your Cash Buying Power, the order will be rejected"; an overnight-designated order "will not be active in the extended or regular trading session (4:00 AM to 8:00 PM ET)"; and "options and bonds are not tradeable in the overnight session." (Source: "All About Overnight Trading", https://www.webull.com/help/faq/10988-All-about-overnight-trading=, accessed 2026-11-25)

### Trading hours — options (live) — read this carefully, it changed recently

**Regular:** 9:30 AM–4:00 PM ET, with select symbols trading until 4:15 PM ET. (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)

**NEW — live extended-hours options (limited):**

- "Pre-Market: 7:30 AM – 9:25 AM ET (eligible symbols)"; "Post-Market: 4:00 PM – 4:15 PM ET (for eligible symbols that do not trade until 4:15 PM in regular hours)." (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)
- Eligible single stocks: AAPL, AMD, AMZN, AVGO, BABA, BAC, F, GOOG, GOOGL, HOOD, INTC, META, MRVL, MSFT, MU, NFLX, NOK, NVDA, ORCL, PFE, PLTR, SNDK, TSLA, TSM. Eligible ETFs: SPY, QQQ, IWM, GLD, XLF. "The eligible symbol list is subject to biannual updates based on exchange rules (in January and July)." (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)
- Settings in that session: "Order Type: Limit orders only"; "Strategies: Single-leg and multi-leg orders (stock-tied order types are excluded)"; "Time-in-Force (TIF): Day and Good 'Til Canceled (GTC)"; Trading Hours selector: "Include Extended Hours." (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)
- Platform limit: "Extended hours options trading is available on the Webull mobile app and desktop app. It is not available on Webtrade (web platform)." (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)
- Post-market quote caveat: "Certain exchanges disseminate quotes during the 4:00 PM – 4:15 PM ET window without offering extended hours trading. As a result, market quotes displayed during this time may not always reflect executable prices." (Source: "Extended Hours Options Trading", https://www.webull.com/help/faq/11127-Extended-Hours-Options-Trading, accessed 2026-11-25)
- Launch context: Webull announced this feature Oct 22, 2026 (PR Newswire), covering select single-stock and ETF options, explicitly so traders could react around earnings/news outside regular hours. (Source: "Webull to Introduce Extended-Hours Options Trading, Expanding Access Beyond the Regular Market Session" — PR Newswire, secondary/official-release syndication, https://www.prnewswire.com/news-releases/webull-to-introduce-extended-hours-options-trading-expanding-access-beyond-the-regular-market-session-302916965.html, accessed 2026-11-25)

**Paper options are different:** paper options have **no** extended hours (9:30 AM–4:00 PM ET only; select index options to 4:15 PM) — see the Paper trading section. Live extended-hours options ≠ paper extended-hours options.

**So, were options orders correctly refused outside 9:30–4:00 ET?**

- In **paper** mode: yes, per official paper hours.
- In **live** mode: only partly. A live options order outside 9:30–4:00 on a non-eligible symbol, on WebTrade, as a non-limit order, or without "Include Extended Hours" selected would still fail/refuse — but a live, eligible-symbol (e.g., NVDA) limit order on mobile/desktop with extended hours included can now trade 7:30–9:25 AM and 4:00–4:15 PM ET.

### What happens to orders placed after hours / when the market is closed

Stocks/ETFs (live), official:

- "If you try to place a DAY order during after-hours without selecting extended hours, a message will appear stating that no market is available and to try again after 2:00 AM on the next business day." (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25)
- "If Extended Hours is not selected, your order will be treated as a regular DAY order and will be routed to the market at the start of the next regular trading session." (Source: "Regular and Extended Hours Trading Sessions", https://www.webull.com/help/faq/10960-What-are-the-trading-hours-for-stock-and-ETF-orders, accessed 2026-11-25) — i.e., in the normal flow, a regular-hours DAY order entered while closed is **queued/routed for the next session's open**, not simply discarded. The two statements above sit in tension (an error message vs. next-session routing); the difference likely depends on session/platform/order settings — **UNKNOWN** which path a given ticket takes. Verify on the ticket's order status after submitting.
- With extended hours selected, a DAY limit order stays live through 8:00 PM ET and then expires; a GTC order pauses at 4:00 PM (regular-only) or 8:00 PM (extended-included) and resumes next trading day, per the TIF rules above. (Source: "What types of order can I place on Webull?", https://www.webull.com/help/faq/298-What-types-of-orders-can-I-place-on-Webull, accessed 2026-11-25)
- Disclosure version: "Day orders (not inclusive of extended-hours) remain active only during the standard trading session from 9:30 AM to 4:00 PM ET… Day orders automatically expire at the end of the trading session on the day that they are entered if they are not executed." For options, "some securities will remain active from 9:30 AM to 4:15 PM ET." (Source: "Webull Order Handling and Payment for Order Flow Disclosure", https://www.webull.com/policy?id=QAJQT6NMKOBQEHCA35103BQV7B_1.8, accessed 2026-11-25)
- Market orders outside regular hours: not available in extended/overnight sessions at all (limit only, above) — a market order's practical home is the regular session. In paper, market orders "are only executed during regular trading hours." (Source: "Paper Trading", https://www.webull.com/help/faq/11069-Paper-Trading, accessed 2026-11-25)
- **UNKNOWN — weekend/holiday order entry for stocks/options:** No official page retrieved states a single universal rule for orders typed on a Saturday or a market holiday (queued vs. rejected) across all order types. The next-session routing statement above is the closest official guidance for DAY stock orders.

Paper mode, specifically:

- The observed paper refusal ("cannot place orders at this moment… 9:30 a.m.–4:00 p.m. ET", not queued) matches paper **options** hours. For paper stocks/ETFs, official hours are far wider (above), so a stock paper order refused at, e.g., 6 PM ET would contradict published hours — re-check which system (new vs. legacy), instrument, and order type were in use. **UNKNOWN** whether paper market orders entered outside 9:30–4:00 are queued for the open or rejected outright; the help page says only that they are "only executed" in regular hours.

### Early-close days and the market calendar

- Webull publishes its own calendar page: "U.S. Market Closures." On a full closure: "Equities, options, and fixed income products cannot be traded; however, crypto trading remains available 24/7" and "These days do not count toward stock or cash settlement." (Source: "U.S. Market Closures", https://www.webull.com/help/faq/11110-U-S-Market-Closures, accessed 2026-11-25)
- 2026 full closures listed by Webull: New Year's Day Jan 1; MLK Day Jan 19; Presidents' Day Feb 16; Good Friday Apr 3; Memorial Day May 25; Juneteenth Jun 19; Independence Day (observed) Jul 3; Labor Day Sep 7; Thanksgiving Nov 26; Christmas Dec 25. (Source: "U.S. Market Closures", https://www.webull.com/help/faq/11110-U-S-Market-Closures, accessed 2026-11-25)
- Early closes (Webull): "Stock markets close at 1:00 PM ET (1:15 PM for eligible options) and extended-hours trading ends at 5:00 PM ET" on: Day after Thanksgiving — November 27, 2026; Christmas Eve — December 24, 2026. (Source: "U.S. Market Closures", https://www.webull.com/help/faq/11110-U-S-Market-Closures, accessed 2026-11-25)
- Practical meaning for a Webull user on an early-close day (applying the rules above): the regular session is 9:30 AM–1:00 PM ET; eligible options run to 1:15 PM ET; Webull extended-hours stock trading still runs but ends at 5:00 PM ET instead of 8:00 PM ET; DAY orders expire at that day's close. The 1:00/1:15/5:00 times are Webull-stated; the DAY-expiry consequence follows from the DAY definition in the order-types page.
- Exchange cross-check (secondary/official-exchange): NYSE's holiday/early-closing calendar likewise sets a 1:00 PM ET early close (1:15 PM for eligible options) on Friday, November 28, 2025 and Friday, November 27, 2026 (day after Thanksgiving), and on Christmas Eve 2025/2026, with the calendar published at nyse.com/markets/hours-calendars. (Source: "NYSE Group Announces 2024, 2025 and 2026 Holiday and Early Closings Calendar" — Business Wire/NYSE Group, secondary syndication, https://www.businesswire.com/news/home/20231110324734/en/NYSE-Group-Announces-2024-2025-and-2026-Holiday-and-Early-Closings-Calendar/, accessed 2026-11-25)
- Note for the immediate calendar: Thanksgiving Day is Thursday, November 27, 2025 (market closed) and the day after Thanksgiving, Friday, November 28, 2025, is a 1:00 PM ET early close — per the NYSE calendar above. Webull's closures page retrieved in this research lists the **2026** schedule; **UNKNOWN** whether Webull's page shows 2025 dates elsewhere on the page (the retrieved text began with the 2026 list).
- Futures follow a different calendar: Webull points futures users to the CME Group holiday/trading-hours schedule, and notes futures may "close early, open later, or remain closed, depending on the contract and exchange" on holidays. (Source: "Futures Order Types and Durations, Trading Hours, and Availability", https://www.webull.com/help/faq/11184-Futures-Order-Types-and-Durations, accessed 2026-11-25) (Source: "Futures & Prediction Market Closures", https://www.webull.com/help/faq/11117-Futures-Prediction-Market-Closures, accessed 2026-11-25)

---

### Research notes — counts and gaps

- Load-bearing claims in this section: ~78 (counted by bullet/table claim units in the file).
- Citations: 102 source attributions (counted by "(Source:" occurrences in this file), overwhelmingly to official webull.com help/policy/product/developer pages; secondary sources are labeled inline where used (paper starting balance, competitions history, NYSE cross-check, API-schema mirror).
- Verification note (updated by the independent checker, 2026-11-25): the two pages originally read via official search-result text after a browser-service 429 rate limit (the Options Paper Trading learn page and the Option Paper Trading Simulator Disclaimer policy page) were both opened in full during independent verification; their wording matches the claims in this section.
## Quotes & market data

### The short version

- **Stocks / ETFs, Level 1: real-time and free by default.** Webull's default is Level 1 (NASDAQ Basic), described as providing "real-time transaction, order book (best bid & offer) provided by NASDAQ for all stocks and ETFs listed in the United States. This is the default for users," at no fee. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Options: delayed by default.** Without an OPRA real-time subscription, options quotes are delayed — Webull's own paper-trading page gives the delay as **15 minutes** (see "Paper trading," below), and a Webull Hong Kong page states the same default in words: "If you have not subscribed to OPRA real-time quotes, the data displayed will be delayed by 15 minutes by default." That HK wording is secondary confirmation for the US app; the 15-minute figure itself is confirmed for US paper trading on a webull.com page. (Source: "Options Paper Trading", https://www.webull.com/learn/vhM3dT/CS5sgv, accessed 2026-11-25) (Source [Secondary]: "Use options flexibly" — Webull HK, https://www.webull.hk/en/activity/us-options-offers, accessed 2026-11-25)
- **Indexes: delayed 10 minutes unless you claim the index feed.** "If you have not claimed CGIF real-time quotes, your quotes on indexes will be delayed by 10-minutes." CGIF is the Cboe Global Indices Feed, delivering real-time values on "more than 1,600+ products." Claiming it in the app is presented as a claim/submit flow, not a paid subscription, on that page. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Level 2 depth: paid** (see below). Level 1 above is only the single best bid and best offer, not the book behind it.

So the tooltip the account holder saw — "For streaming real-time quotes, you can subscribe to OPRA Real-Time Data" — is about **options** specifically. It does not mean his stock quotes were delayed: stock Level 1 is real-time free. It does mean an options chain priced off the default feed can be 15 minutes stale, which matters a lot for a spread's limit price.

### OPRA Real-Time Data (options)

- **What it is:** "Provides real-time transaction and order book (best bid & offer) information from OPRA for all options under the stocks, ETFs and indices listed in the United states." OPRA is the consolidated feed for US listed options. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Price — non-professional:** **$2.99/month**. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Price — professional:** **$45/month**. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Free / complimentary route:** "Users will receive complimentary OPRA quotes as long as they trade options at least once within a calendar month." In plain terms: trade an option at least once in the calendar month and OPRA is complimentary for that arrangement; in a month with no options trade, the $2.99 (non-professional) subscription price is the documented fallback. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Free period (checker-upgraded to official, 2026-11-25):** the complimentary arrangement is stated on official Webull pages: "Receive one-month free real-time options quotes upon being approved" and complimentary OPRA continues "as long as you trade options at least once within a calendar month" (Source: "Options Trading on Webull's Powerful, Commission-Free Platform", https://www.webull.com/trading-investing/options, accessed 2026-11-25); the at-least-one-trade-per-month condition is also in the Market Data FAQ (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25).
- **Bundled route:** Webull Premium includes OPRA real-time data (and Nasdaq TotalView) for **$3.99/month or $40/year** — originally secondary-sourced in this section's research; **checker-upgraded to official (2026-11-25)**: the price is stated on the official Premium FAQ (Source: "Subscription and Fees", https://www.webull.com/help/faq/11064-Subscription-and-Fees, accessed 2026-11-25) and the data bundle on the official promo comparison table (see the Webull Premium section). If you would pay for both OPRA ($2.99) and Level 2 ($2.99) separately ($5.98/month total), Premium at $3.99 is cheaper on data alone, on those secondary figures. (Source [Secondary]: "Webull Review 2026", https://www.stockbrokers.com/review/webull, accessed 2026-11-25) (Source [Secondary]: "Webull Review — No Contract Fees on Equity Options", https://www.moneycrashers.com/webull-review/, accessed 2026-11-25)
- **Questionnaire gate:** subscribing (directly or via Premium) is not instant data — "you will need to complete a questionnaire prior to accessing advanced quotes." For OPRA on mobile: Markets → select a stock → Options → open the Options Chain → tap "Get Started." On desktop: Markets → stock → Options Chain → hover over the **OPRA Real-Time Data lightning-bolt icon** → "Get Started." That lightning-bolt icon is also where the app signals OPRA status on desktop. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Professional vs non-professional:** Webull maintains a Subscriber designation (Professional / Non-Professional) that drives these prices, and says you can update it in your Subscription Profile. The definition/test for "professional" is on a linked page not opened here — **UNKNOWN** in this section; do not self-classify from memory. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)

### Level 2 — Nasdaq TotalView

- **Package name:** **Level 2 (NASDAQ TotalView)** — also shown in the app as "Level 2 Advance" in some secondary/app-store listings; the official help page name is "Level 2 (NASDAQ TotalView)." (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **What it includes:** "Realtime best 50 Bids & Offers on NASDAQ, NYSE, and regional listed securities, NOII, and Time and Sales." NOII is the Net Order Imbalance Indicator (auction imbalance information). TotalView subscribers also get Market by Order (MBO) detail — full depth with market-participant (MPID) information — per the same page. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Price — non-entity account (non-professional and professional users alike):** **$2.99/month**. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Price — entity account:** **$108.99/month**. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **Free promotion:** Secondary sources consistently report **one free month for new users**, after which the $2.99/month charge applies, and that TotalView is alternatively included in Webull Premium ($3.99/month or $40/year). The official help page opened for this section lists the price but does **not** state the free month — so the free month is **Secondary**, not official-confirmed here. (Source [Secondary]: "Best Brokers for Free Level 2 Market Data in 2026", https://www.finder.com/stock-trading/best-brokers-level-2-market-data, accessed 2026-11-25) (Source [Secondary]: "Webull Level 2 Data (2026)", https://www.brokerage-review.com/expert/level2/webull-level-2-quotes.aspx, accessed 2026-11-25)
- **Questionnaire gate:** same pattern as OPRA — on mobile, Markets → stock → scroll to the Order Book below the chart → "Get Started"; on desktop, find the Level 2 (Nasdaq TotalView) section, hover over the **"N" icon**, click "Get Started." (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- Beginner reality check: Level 2 is an intraday / order-book tool. For a beginner placing an occasional options spread or buying shares to hold, Level 1 real-time (free) plus real-time OPRA is the data that changes decisions; TotalView depth usually does not.

### Other data subscriptions Webull sells (official table)

All from the same official market-data table unless marked otherwise:

| Package | What it is | Price as published |
|---|---|---|
| National Best Bid and Offer (NBBO) — streaming | Real-time transaction and best bid/offer from 16 US exchanges + FINRA TRF, all US stocks/ETFs | Basic Plan, non-professional: **$9.99/month**; professional: **$131.99/month** |
| NBBO — per-query snapshot | Most recent NBBO, shown as a snapshot (e.g. on the order-confirmation page), not a continuous stream | **Free** |
| Overnight Consolidated Level 2 | Real-time 50 best bid & ask quotes for overnight trading | **$4.99/month** |
| OTC Market Level 1 | Real-time quotes for OTCQX / OTCQB / Pink stocks and ETFs; non-professional users only | **$2.99/month** |
| HKEx Level 2 | Hong Kong stocks/ETFs/indices, best 10 bid & offer | **$60.99/month or $599.99/year** |
| CME Group Futures Level 1 / Level 2 | Futures data (Level 1: best bid/offer + tick trades; Level 2: 10 sets of quotes for futures, 3 for options on futures); futures accounts only | "Subscription fee is dependent upon subscriber designation" — no fixed dollar figure on the page opened: **UNKNOWN (exact price)** |
| Sage Tracker | Institutional-holdings tracker (9,000+ institutions), mobile app; not a quote feed | **$2.99/month or $29.99/year, with a free 30-day trial** |
| Cboe Global Indices Feed (CGIF) | Real-time index values, 1,600+ products; claim in app (Menu → Market Quotes → CGIF Index → Claim) or via Webull's Cboe landing page | No price stated on the page opened — presented as a claim, not a purchase: paid-or-free status beyond that is **UNKNOWN** |

(Source for the whole table: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)

Notes on that table:

- The free NBBO item carries Webull's own footnote: it is "a snapshot of the NBBO on the order confirmation page, rather than a continuous live stream. Please note that prices may change between when the snapshot is displayed and when your order executes." Do not confuse the free snapshot with the $9.99/month streaming NBBO. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- Webull's own homepage comparison table (surfaced in search, not opened as a full page for this section — **Secondary**) summarises the Standard-vs-Premium data split as: Level 2 "$2.99/mo" standard vs "$0/mo" Premium, and OPRA "$2.99/mo" standard vs "$0/mo" Premium. That matches the standalone prices above plus the Premium bundle reported by secondary sources. (Source [Secondary]: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25) *(Checker upgrade, 2026-11-25: this page was opened in full during independent verification; the comparison table matches the figures above.)*

### Where real-time status is shown in the app

- **Documented anchor points:** (1) the **OPRA Real-Time Data lightning-bolt icon** on the desktop options chain — hovering it is the documented path to the OPRA questionnaire/status; (2) the **"N" icon** in the desktop Level 2 (Nasdaq TotalView) section for Nasdaq data status; (3) on mobile, the **"Get Started"** prompts in the options chain (OPRA) and under the chart's Order Book (Level 2) appear when advanced quotes are not yet activated; (4) **Menu → Market Quotes** is the documented mobile path for CGIF index status/claiming. (Source: "What sorts of market data can I use for free with Webull?", https://www.webull.com/help/faq/126-What-market-data-can-I-use-for-free-with-Webull, accessed 2026-11-25)
- **UNKNOWN:** a single, documented "you are currently delayed / real-time" badge location that applies across the whole mobile app (quote header, watchlist, etc.) was not described on the official pages opened. If a quote looks static during market hours, the documented checks are the two icons/prompts above and Menu → Market Quotes — beyond that, this knowledge base does not assert a location it has not verified.

### Paper trading quotes

- **Options paper trading uses the same quotes as your real account — including the delay.** Webull, verbatim in substance: "The quotes in paper trading are the same as the real market quotes. You will be offered the same real-time quote if you have subscribed to the OPRA quotes on your real account, or you will see the quotes with 15 mins delay." So paper trading does **not** cure a missing OPRA subscription; it inherits it. (Source: "Options Paper Trading", https://www.webull.com/learn/vhM3dT/CS5sgv, accessed 2026-11-25)
- **Sandbox / API environment (for completeness):** Webull's developer documentation states the sandbox provides **15-minute delayed data by default** for market data that requires a paid subscription, and is upgraded to real-time only if the corresponding production subscription is active. That is the API sandbox, a different surface from in-app paperTrade — do not merge the two statements. (Source [Secondary — official developer docs, different product surface]: "Market Data API FAQ", https://developer.webull.com/apis/docs/market-data-api/faq/, accessed 2026-11-25)
- **UNKNOWN:** whether in-app paper trading for **stocks** shows any delay for a user with no paid subscriptions was not stated on the official pages opened for this section (stock Level 1 is real-time free for real accounts, and the paper-trading page only addresses the OPRA case). Secondary reviews claim paperTrade stocks/Level 2 are real-time, but that is not official-confirmed here.

---

## Fees

> Fee numbers below are quoted exactly as published on a page actually opened, where an official page was opened. The main official pricing page (https://www.webull.com/pricing) renders several of its tables by script; the text read for this section contained the regulatory-fee, OTC, transfer, and other-order-type tables quoted below, but **not** an options per-contract regulatory table. Where a per-contract options figure therefore comes from secondary sources that cite Webull's schedule, it is labelled **Secondary** every time. Do not treat a Secondary figure as if Webull's page had been read directly.

### Commissions — stocks, ETFs, options

- **Stocks and ETFs (US-listed): $0 commission.** "Webull does not charge commissions for trading stocks, ETFs and options listed on U.S. exchanges." (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- **Equity / ETF options: $0 commission and $0 Webull per-contract fee** — same sentence as above; the $0-contract-fee characterisation is corroborated by secondary sources citing the schedule. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25) (Source [Secondary]: "Webull Brokerage Fees and Trading Commissions (2026)", https://www.brokerage-review.com/online-brokers/fees/webull.aspx, accessed 2026-11-25)
- **Certain index options: $0.50 per contract (Webull's own fee).** "Webull does charge a $0.50 per contract fee for certain index option trades." Index options may also carry an exchange proprietary fee on top — secondary sources give, for example, SPX exchange fees around $0.57–$0.66 per contract; the exact fee depends on the index product and premium. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25) (Source [Secondary]: "Webull Review 2026", https://hearsmart.org/review/webull, accessed 2026-11-25) **⚠ Official-source conflict (checker-flagged 2026-11-25):** Webull's options-trading page states a **$0.55** per-contract fee for index options (Source: "Options Trading Strategies for Webull Investors", https://www.webull.com/options-trading, accessed 2026-11-25). The Pricing page and the options product page say $0.50. Webull disagrees with itself — check the in-app fee schedule before trading index options.
- **Oversized options orders:** orders of **500 contracts or more cost $0.10 per contract** (algo / "Not Held" route reported at $0.04 per contract in secondary sources; index options excepted). Irrelevant at beginner size, but it is part of the schedule. (Source [Secondary]: "Webull Brokerage Fees and Trading Commissions (2026)", https://www.brokerage-review.com/online-brokers/fees/webull.aspx, accessed 2026-11-25)
- **Other order types (official):** Equity Algo Order Types **$0.0050 per share**; Direct Routing **$0.0040 per share (minimum of $0.01 per order)**. A normal market/limit order placed in the app is not these order types. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- **Broker-assisted trades:** **UNKNOWN** from official pages opened here (secondary sources report $19.95 for stocks/ETFs and $19.95 + $0.50/contract for options — do not rely on this without checking the current schedule). (Source [Secondary]: "Webull vs Firstrade on US shares, options and margin", https://thetradersspread.com/brokers/webull-vs-firstrade-equity-options-margin, accessed 2026-11-25)

### Regulatory and exchange fees passed through (official pricing page)

Webull's framing, quoted in substance: fees "are also applied by certain regulatory agencies, some of which are passed from the broker dealer to clients as a pass through transaction. Webull does not profit from these fees." (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)

The regulatory table **as rendered on the official page opened**:

| Fee (as labelled on the page) | Rate as published | Applies | Charged by |
|---|---|---|---|
| Regulatory Fee | **$0 * Total Trade Volume** | Sells only | FINRA |
| SEC Fee | **$0.0000206 * Total Trade Volume** | Sells only | SEC |
| Consolidated Audit Trail (CAT) Fee | **$0.000003 * Total Trade Volume** | Buys & sells | Webull (pass-through, then paid to regulator) |

Plus two notes on the same page: the **FINRA Trading Activity Fee (TAF)** "will be assessed at a rate consistent with Section 1 of Schedule A of FINRA's By-Laws… Current rates are: **$0 per share** for each sale of a covered equity security, with a maximum charge of **$0 per trade**," with an exemption if the trade price is below the TAF threshold; and **CAT Regulatory Fees** are described as a mandatory SEC fee based on transaction volume applying to all trading activity through Webull US. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)

Worked intuition for the stock/ETF fees: the SEC fee is $0.0000206 × sale value — about **$0.21 on a $10,000 sale**, and about **$0.02 on a $1,000 sale** — and it is sells-only. The CAT fee at $0.000003 × trade volume is smaller still. For a small stock/ETF account these round to pennies; they are not the $0.12 on an options ticket (see below).

**Options-specific pass-throughs — the honest gap:** the official pricing page as read did **not** display a per-contract table for the Options Regulatory Fee (ORF), the OCC clearing fee, or an options CAT fee. Secondary sources that say they read Webull's current schedule report, consistently in November 2026 roundups:

- **Options Regulatory Fee (ORF): $0.02 per contract** (charged by the options exchanges; assessed via the clearing firm Apex since 1 July 2026 in some accounts, with Webull reportedly saying it is no longer a pass-through — the classification wording varies by source). (Source [Secondary]: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25) (Source [Secondary]: "Robinhood vs Webull in 2026: Fees, Margin and IRA Match", https://coincamps.ai/article/s10782, accessed 2026-11-25)
- **OCC clearing fee: $0.025 per contract.** (Source [Secondary]: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25)
- Combined, those two are **$0.045 per contract** — the figure two independent secondary roundups state in exactly that combined form ("$0.02 plus $0.025, or $0.045 per contract"). (Source [Secondary]: "Robinhood vs Webull in 2026: Fees, Margin and IRA Match", https://coincamps.ai/article/s10782, accessed 2026-11-25)
- Older / other secondary transcriptions of Webull's schedule differ — e.g. ORF **$0.02295** or **$0.02815** per contract, clearing **$0.02** per contract, FINRA TAF on options sells **$0.00279 per contract (minimum $0.01)**, and an options CAT fee of **$0.0046 per contract**. These older figures are recorded here only because they matter to the $0.12 reconciliation below; rates change, and the spread between transcriptions is itself a finding. (Source [Secondary]: "Webull Fees for Transfer, Options/Futures/Stocks Trading in 2026", https://topratedfirms.com/account-charges/hidden/webull-hidden-fees.aspx, accessed 2026-11-25) (Source [Secondary]: "Webull vs. E*TRADE", https://www.optionstrading.org/blog/webull-vs-etrade/, accessed 2026-11-25) (Source [Secondary]: "Webull Fees Explained", https://investingsimple.com/webull-fees/, accessed 2026-11-25)
- **Exchange fees:** options exchange fees vary by exchange / routing and are **not a single fixed published rate** — this is the variable component in any options ticket estimate. **UNKNOWN (exact rate for a given trade)** by design; the ticket estimate is the only place it is priced for a specific order.

### **Worked example — the $0.12 "Estimated Transaction Fee" on a 2-leg debit spread**

**The ticket:** a 2-leg debit spread, 1 contract on each leg = **2 contracts total**, showing **"Estimated Transaction Fee $0.12."** That is **$0.06 per contract**. A debit spread to open consists of one **buy** leg and one **sell** leg (buy the nearer strike, sell the farther strike), so sell-only fees (SEC, FINRA TAF) can apply to at most one of the two legs, and on a small premium they are tiny.

**Step 1 — what is NOT in the $0.12:**

- Webull commission: $0 × 2 = **$0.00**. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- Webull per-contract fee (equity/ETF options): $0 — this was not an index-options trade, so the $0.50 index fee does not apply. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- SEC fee: $0.0000206 × sell-leg premium value. Even on a $300 sell-leg premium that is $0.006 — under a cent before any rounding/minimum. It cannot build $0.12. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- Stock-style CAT fee ($0.000003 × volume) and FINRA regulatory fee ($0 × volume) as printed for equities: effectively **$0.00** at this size. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)

**Step 2 — the documented per-contract options fees, and the math:**

Using the current-schedule figures reported by secondary sources citing Webull (ORF $0.02 + OCC $0.025):

```
Per contract:  $0.020 (ORF) + $0.025 (OCC) = $0.045
2 contracts:   $0.045 × 2 = $0.09
Ticket showed: $0.12
Shortfall:     $0.12 − $0.09 = $0.03  ($0.015 per contract unexplained)
```

Using the older transcribed schedule (ORF $0.02815 + clearing $0.02 = $0.04815/contract):

```
2 contracts:   $0.04815 × 2 = $0.0963 ≈ $0.10 — still not $0.12.
Add sell-leg TAF $0.00279 (stated minimum $0.01) and an options CAT fee
of $0.0046 × 2 = $0.0092:  total ≈ $0.0963 + $0.01 + $0.0092 ≈ $0.1155,
which rounds toward $0.12 but does not equal it cleanly, and mixes
rates from different schedule vintages — not a valid reconciliation.
```

**Step 3 — verdict (explicit, as required):**

**The $0.12 does NOT reconcile exactly from the published rates available.** No combination of the fixed per-contract rates documented above sums to exactly $0.06 per contract / $0.12 total without adding at least one of: (a) a variable **exchange fee** (real, but not fixed in the published schedule, so it cannot be verified to the cent from the schedule alone), (b) **minimums and round-ups** applied per fee component / per leg (e.g. a stated $0.01 minimum on the sell-leg TAF), or (c) an options CAT component at a rate not displayed on the official pricing page as read.

**Closest documented explanation:** the fixed, documented core is **$0.045/contract → $0.09 for 2 contracts** (ORF $0.02 + OCC $0.025, Secondary-sourced from Webull's schedule). The remaining **~$0.03** is most plausibly the variable exchange fee(s) plus sell-leg TAF/minimum and CAT amounts that Webull's ticket estimator includes but its public pricing page (as read) does not itemise at a fixed rate. This is consistent with secondary observation that Webull options pass-throughs **average about $0.06 per contract on actual statements** — exactly the $0.12 ÷ 2 figure — i.e. $0.06/contract is a realistic all-in average, not a sum of two fixed published rates. (Source [Secondary]: "Webull Review 2026: Options Fees, Platform, and Verdict", https://www.optionstrading.org/reviews/webull/, accessed 2026-11-25)

**Practical rule for the account holder:** budget **~$0.06 per contract per side** for Webull equity/ETF options pass-throughs (so ~$0.12 to open a 1×1 spread, and a similar amount again to close it), treat the ticket's "Estimated Transaction Fee" as the authoritative number for that specific order, and check the executed fee in the order details / confirmation after the fill — the estimate is the only place the exchange-fee component is priced.

### Options assignment / exercise fees

- **Official pages opened for this section do not state an assignment or exercise fee** — so on official sourcing alone this is **UNKNOWN**.
- Secondary sources consistently report **$0 for options exercise and assignment** at Webull, including a brokerage comparison stating there is "no assignment or exercise fee" alongside the $0 contract fee, and a fees roundup repeating the $0 figure. If avoiding assignment/exercise charges matters to a strategy, confirm on the current in-app fee schedule before relying on the $0. (Source [Secondary]: "Brokers With The Lowest Options Trading Commissions (2026)", https://www.brokerage-review.com/online-brokers/lowest-options-fees-brokerage.aspx, accessed 2026-11-25) (Source [Secondary]: "Webull Review 2026", https://optionstrading.org/reviews/webull/, accessed 2026-11-25)
- Note the separate, non-fee deadline: exercise / do-not-exercise instructions run through the in-app Help Center or a broker by 4:30 PM ET on expiration day — a process fact, not a fee. (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25)

### Margin interest (pointer only)

Margin interest rates exist and are tiered by membership (Standard vs Premium) and balance; the full tier table is covered by the margin section of this knowledge base. One line, secondary-sourced (the official margin page could not be opened in this run): Standard is reported as a flat **8.74%** at all balances, Premium as tiered **5.45% down to 4.15%**, with rates stated "as of October 16, 2026" and subject to change, and a $2,000 minimum equity to qualify for margin. (Source [Secondary]: "Webull Margin Trading", https://www.webull.com:443/trading-investing/margin — figures as surfaced in search results, page open failed in this run, accessed 2026-11-25)

### Transfers (ACATS / stock transfers)

- **Transfer to Webull: $0.00** (the other broker may charge its own fee — "Please contact the contra Broker for details"). (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- **Transfer from Webull: $75 per Outgoing Stock Transfer**, charged by Apex (the clearing firm). Secondary sources describe this as applying to full or partial outgoing transfers — on a small account, $75 is the single largest routine fee in this whole section, and it is the cost of leaving. (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)

### Wires, ACH, debit card, and paper / service fees

Official (wire page opened):

- **Outgoing domestic wire: $25. Outgoing international wire: $45. Returned outgoing wire: $30 per transaction.** Additional bank/intermediary charges may also apply. (Source: "Why can't I initiate a wire withdrawal?", https://www.webull.com/help/faq/284-Wire-withdrawals, accessed 2026-11-25)
- **Debit card withdrawals: 1.75% of the transfer amount** (official help search result; the underlying FAQ page was surfaced in search, not opened in full — treat as official-surfaced, verify in app before use). (Source: "Webull Help — withdrawal search", https://www.webull.com/help/search/?query=withdrawal&hl=en, accessed 2026-11-25)

Secondary (consistent across multiple roundups citing Webull's schedule; the full account-services table was not on an official page opened here):

- **ACH deposit and withdrawal: $0.** Incoming wires: **$8 domestic / $12.50 international**. Returned/reversed ACH: **$5**. (Source [Secondary]: "Webull Brokerage Fees and Trading Commissions (2026)", https://www.brokerage-review.com/online-brokers/fees/webull.aspx, accessed 2026-11-25) (Source [Secondary]: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25)
- **Paper statement: $5; paper confirmation: $2; paper prospectus: $2.50** — relevant only if documents cannot be / are not delivered electronically. (Source [Secondary]: "Webull Brokerage Fees and Trading Commissions (2026)", https://www.brokerage-review.com/online-brokers/fees/webull.aspx, accessed 2026-11-25)
- **Outgoing check: $5, or $25 by overnight delivery** (IRA checks also reported at $25); check cancellation/reissue reported at $25. **Secondary** — verify before requesting a check. (Source [Secondary]: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25)
- Practical rule for a small account: use **ACH (free)** for money in and out; wires ($25/$45) and debit-card withdrawals (1.75%) are convenience fees you never need to pay for routine funding.

### OTC securities fees (official — only if you trade OTC / penny stocks)

- Low-priced securities (transactions over 100,000 shares priced under $1.00/share): **$0.0002 per share (maximum 5% charge of principal value)**.
- F-stocks (foreign settlement): **buys $5.00 per trade; sells $0.05 per trade**.
- NSCC illiquidity charge pass-through: possible additional fees/interest; minimum overnight interest rate 15%, fee $250, as published.
- OTC CAT fee as printed in that table: **$0.00000003 * Total Trade Volume**.

(Source for all four: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)

### IRA fees

- **Official pages opened state no IRA annual, maintenance, or termination fee** — and one official IRA help page states, in the trustee-to-trustee transfer context, "Webull does not charge any transfer fees, but your current provider may" (that sentence is about transfers **in**; the $75 outgoing stock transfer fee above is the documented outgoing cost and should be assumed to apply on the way out unless the current schedule says otherwise for IRAs). (Source: "Supported Contribution Types", https://www.webull.com:443/help/faq/481-Supported-Contribution-Types, accessed 2026-11-25) (Source: "Webull Pricing — Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25)
- Secondary comparisons report **IRA annual fee $0 and IRA termination fee $0** for Webull. Labelled Secondary; the absence of a fee on the official pricing page is consistent with, but not proof of, $0. (Source [Secondary]: "Webull vs Fidelity: Trading Fees Compared (2026)", https://topratedfirms.com/comparison/webull-vs-fidelity.aspx, accessed 2026-11-25)
- **UNKNOWN:** any IRA-specific closing fee distinct from the $75 outgoing transfer fee, on official sourcing.

### Minimums and inactivity fees

- **Minimum deposit: $0** — secondary-sourced in this run (multiple reviewers report "$0 minimum deposit" / "no deposit minimums"); the official pricing page as read does not print a minimum-deposit line. The **margin** minimum is separate: $2,000 equity to qualify (see margin pointer above). (Source [Secondary]: "Webull Review 2026: Verdict, Price and Score", https://hearsmart.org/review/webull, accessed 2026-11-25)
- **Inactivity fee: none found.** No inactivity or account-maintenance fee appears on the official pricing page as read, and secondary reviewers consistently report **no inactivity fee**. One secondary review flags a conflicting mention in Webull's terms (a possible $5/month fee for accounts inactive 12+ months with balance ≤ $1,000, said to be dated August 1, 2026) that appears nowhere else on the site and that the reviewer treats as not currently charged — this conflict is **unresolved / UNKNOWN** and is recorded here precisely so it is checked in the app/terms before anyone relies on "no inactivity fee" for a dormant small account. (Source [Secondary]: "Webull Review: Desktop Charting For $0", https://s43503.pcdn.co/reviews/webull/, accessed 2026-11-25) (Source [Secondary]: "Webull Fees 2026: Complete Breakdown", https://brokerchooser.com/broker-reviews/webull-review/webull-fees, accessed 2026-11-25)
- **Webull Premium is optional** ($3.99/month or $40/year, Secondary) — it is a subscription for data/rates/match benefits, not an account fee, and a Standard account costs $0 to hold on the sources above. (Source [Secondary]: "Webull Review 2026", https://www.stockbrokers.com/review/webull, accessed 2026-11-25)

---

## UNKNOWNs — quotes & fees (collected)

1. Exact options delay wording for a **live** (non-paper) US account on an official US page — 15 minutes is official for paper trading and stated by Webull HK for live; the US live-account statement was not on a US page opened.
2. Professional-subscriber definition/test for market-data pricing.
3. CME futures Level 1 / Level 2 exact dollar subscription prices (page says designation-dependent).
4. Whether CGIF index data is free beyond the claim flow, or has any paid tier.
5. A single documented whole-app "delayed vs real-time" badge location on mobile.
6. Whether paper-trading **stock** quotes are ever delayed for an unsubscribed user (official pages opened address only the OPRA case).
7. Options ORF / OCC / options-CAT per-contract rates **as printed on an official page** — the official pricing page's options table did not render in the text read; all per-contract figures here are Secondary transcriptions of the schedule, and transcriptions disagree across vintages ($0.02 / $0.02295 / $0.02815 for ORF alone).
8. The variable exchange-fee component of any specific options order (priced only on the ticket estimate, by design).
9. Assignment / exercise fee on official sourcing (Secondary says $0).
10. Broker-assisted trade fees on official sourcing (Secondary says $19.95, +$0.50/contract for options).
11. Full official account-services table (incoming wire, returned ACH, paper, check fees) — figures here are Secondary, mutually consistent across sources.
12. Any IRA-specific closing fee distinct from the $75 outgoing transfer fee.
13. The reported terms-level $5/month dormant-account fee (≤$1,000, 12+ months inactive) — conflicts with "no inactivity fee" elsewhere; unresolved.
14. Official minimum-deposit statement (Secondary says $0).

## Sources actually opened — quotes & fees

Official: Webull market-data FAQ (help/faq/126); Webull Pricing (webull.com/pricing); Webull Options Paper Trading (learn page); Webull wire-withdrawals FAQ (help/faq/284). Official pages surfaced via search but not opened in full in this run (labelled as such in text): margin page, IRA contribution-types page, withdrawal help search. All other sources are labelled [Secondary] at the point of use.
## Exercise & assignment

### The basics: what exercise and assignment mean

- Equity options — options on individual stocks and ETFs — are American-style and can be exercised at any time on or before expiration, while index options are European-style and can only be exercised on the expiration date (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Exercise is the long holder using the right in the contract; assignment is the matching obligation imposed on a short (written) option holder (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Delivery is how an assignment settles: a writer assigned on a short equity call must deliver the stock and receives cash in return, and a writer assigned on a short equity put pays cash and receives the stock (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- One standard equity option contract controls 100 shares, so exercising one $1-strike call requires $100 of buying power and delivers 100 shares (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).

### Automatic exercise at expiration — the $0.01 rule

- If you hold an expiring long option through expiration day that is $0.01 or more in-the-money, the OCC will automatically exercise it, using the official closing price to decide (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- For a call, "in-the-money by $0.01" means the official close is $0.01 above the strike; for a put, it means the close is $0.01 or below the strike (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Automatic exercise results in your account buying (call) or selling (put) the deliverable at the strike price (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- This is the OCC's standard "exercise-by-exception" procedure: expiring options $0.01 or more in-the-money are exercised automatically unless the holder files a contrary instruction — a regulatory/secondary description consistent with Webull's published $0.01 threshold (Source: "Options Exercise and Assignment: How Expiration Works", https://pmcountdown.com/learn/options/exercise-assignment-and-expiration, accessed 2026-11-25) [regulatory/secondary].
- Webull conditions automatic exercise on capacity: in-the-money options are automatically exercised if $0.01 or more ITM on expiration day *if you have sufficient funds or shares* (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Out-of-the-money options expire worthless and are removed from the account (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).

### Do-Not-Exercise (DNE) — opting out of auto-exercise

- If you do not want an expiring long option auto-exercised, you submit a Do-Not-Exercise instruction via the app / in-app Help Center or by speaking with a broker (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- **Deadline conflict — read carefully.** The newer Help Center FAQ says the DNE deadline is 4:30 PM EST on expiration day (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- The long-form Webull policy document says you have "up until 4:00 PM or market close" to submit a Do-Not-Exercise instruction (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- Practical rule for the account holder: treat **4:00 PM ET on expiration day** as your real deadline. The 30 minutes between the two published times is not worth an unwanted 100-share position.
- In the app, the DNE control is a toggle on the position: Account → select the contract under My Positions → More Actions (three dots) → "Do Not Exercise (DNE) at Expiration" on mobile, or "Auto-Exercise at Expiration" under More Actions in the Positions widget on desktop (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- With DNE enabled, the contract will not be automatically exercised at expiration regardless of whether it finishes ITM, ATM, or OTM — but it may *still be auto-liquidated* on expiration day (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- You can also affirmatively exercise an ATM or OTM option on expiration day — it will not happen automatically — by submitting an exercise instruction via the in-app Help Center or a broker by 4:30 PM EST on expiration day, or by market close on half days, per the Help FAQ (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- The policy document gives the tighter 4:00 PM / market-close time for that same expiration-day exercise instruction (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).

### Early exercise of a long option (before expiration)

- To exercise early in the mobile app: Account → Assets tab → select the contract under My Positions → More Actions (three vertical dots) → Exercise (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- You can also submit the request through the in-app Help Center, stating the contract, the quantity, and an action statement such as "I would like to exercise the following options…" (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- The in-app exercise feature is only for single-leg options; for an option that is part of a complex/multi-leg strategy, submit verbal or written instructions by phone or via the in-app Help Center (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Early-exercise deadline: requests must be submitted by 4:30 PM EST, or 30 minutes after market close on half days (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Requests received after 4:30 PM EST are reviewed on a best-efforts basis, and requests made after 5:30 PM EST (or 1.5 hours after market close) are rejected and must be resubmitted the next trading day (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- On expiration day itself, exercise instructions are accepted only until 4:00 PM EST or market close — earlier than the normal early-exercise cutoff (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- All early exercise requests are processed overnight, and positions and balances update on the following business day (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Once an exercise instruction is submitted, the option is frozen until Webull submits it to the OCC (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- If Webull cannot process a request, you receive an exercise cancellation and may resubmit the next trading day (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Capacity requirement for a call: you must maintain buying power equal to $100 × strike price — *cash buying power in a cash account*, overnight buying power in a margin account — until the end of the trading day (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Capacity requirement for a put: you must hold 100 shares of the underlying until the end of the trading day (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Exercising a put in order to create a short sale is a Help Center request assessed on symbol and account conditions, and is available only to margin accounts with sufficient buying power — it is not available in the account holder's cash account (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- The buying-power / shares requirement must be maintained throughout the trading day until 8:00 PM ET on the day the exercise request is submitted (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Normally the option must be in-the-money to exercise early; exercising an OTM option requires contacting Webull via the Help Center, where the request is evaluated case-by-case (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- Older-document note: the Webull Financial Options Agreement states pre-expiration exercise requests must be given at least one business day before expiration, no later than 30 minutes after market close, with later requests handled best-efforts only — this conflicts with the current Help FAQs' same-day 4:30 PM process and appears to be superseded boilerplate, but it is still the signed agreement language (Source: "WEBULL FINANCIAL OPTIONS AGREEMENT", https://pic.webull.com/PDFs/WEBULL_FINANCIAL_OPTIONS_AGREEMENT.pdf, accessed 2026-11-25).

### Exercise and assignment fees

- Webull charges $0 commissions for trading stocks, ETFs, and options listed on US exchanges, and a $0.50 per-contract fee only for certain index option trades; regulatory/exchange pass-through fees still apply (Source: "Webull Pricing - Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25). ⚠ One Webull page (the options-trading page) states **$0.55** for index options instead — an official-source conflict; see the flag in the Fees section.
- Webull's options product page states stock & ETF options trade for $0 contract fees and $0 commissions, with a $0.10 per-contract fee on non-index option orders above 500 contracts (Source: "Options Trading on Webull's Powerful, Commission-Free Platform", https://www.webull.com/trading-investing/options, accessed 2026-11-25).
- **Exercise/assignment fee — partially UNKNOWN from official pages.** Webull's official Pricing page does not list a separate options exercise fee or assignment fee line item (Source: "Webull Pricing - Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25).
- Independent reviewers who track Webull's fee schedule report both the options exercise fee and the options assignment fee as $0.00 (Source: "Webull Review 2026: Pros & Cons", https://www.stockbrokers.com/review/webull, accessed 2026-11-25) [secondary].
- Treat "$0 exercise / $0 assignment" as **reported by secondary sources, not explicitly confirmed on Webull's own pricing page** as of this access date. If a fee ever matters to a decision, confirm in-app before exercising.

### How assignment is allocated — and when you find out

- When a contract is exercised, the OCC randomly selects a clearing firm holding open short positions in that series; that clearing firm then allocates the assignment to specific client accounts using its own method — typically random selection, FIFO, or pro-rata (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- You are therefore not assigned directly by the OCC; assignment reaches you through your broker/clearing firm, which makes the outcome unpredictable at the individual-account level (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- The Options Agreement specifies that Apex Clearing uses a random method of allocation for assignments received from the OCC, allocated among all customers' short positions in that series, including positions established on the day of assignment (Source: "WEBULL FINANCIAL OPTIONS AGREEMENT", https://pic.webull.com/PDFs/WEBULL_FINANCIAL_OPTIONS_AGREEMENT.pdf, accessed 2026-11-25).
- All American-style short positions are liable for assignment at any time from when they are written until they expire (Source: "WEBULL FINANCIAL OPTIONS AGREEMENT", https://pic.webull.com/PDFs/WEBULL_FINANCIAL_OPTIONS_AGREEMENT.pdf, accessed 2026-11-25).
- **Notification timing — mostly UNKNOWN on Webull's Help pages.** No current Webull Help FAQ states a specific time or channel (push, email, in-app message) by which an assigned writer is notified (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- The signed Options Agreement is blunter: "I understand that I may not receive actual notice of exercise until the week following exercise" (Source: "WEBULL FINANCIAL OPTIONS AGREEMENT", https://pic.webull.com/PDFs/WEBULL_FINANCIAL_OPTIONS_AGREEMENT.pdf, accessed 2026-11-25).
- Regulatory/secondary mechanics: the OCC processes exercise notices overnight after the close, and writers generally discover an assignment in their account the next business morning, with the resulting stock transaction settling T+1 (Source: "Option Assignment: Timing, Selection, and Dividend Risk", https://fedlaws.org/option-assignment-timing-selection-and-dividend-risk/, accessed 2026-11-25) [regulatory/secondary].
- Beginner translation: never assume you "got away with it" on Friday night. Check the account on the next business morning before trading the underlying.

### Early assignment of short options

- A short option can be assigned at any time before expiration because the long holder of an American-style option may exercise early; the writer has no control over timing (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Your short option can be assigned even if it is out-of-the-money or at-the-money — for example because of extended-hours price movement or to claim a dividend (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Being out-of-the-money is "by no means an assurance that you will NOT be assigned" (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- Conversely, an in-the-money short option is *not* guaranteed to be assigned: the long holder may file a DNE, or extended-session movement may make exercise uneconomical (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- The only way to be certain you will not be assigned is to close the short position before market close (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- For the account holder's Level 2 cash account, the practical short positions are covered calls (assignment = your 100 shares are sold at the strike) and cash-secured puts (assignment = you buy 100 shares at the strike with the cash set aside). Assignment itself is not a penalty — failing to have the shares or cash ready is the problem.

### Dividend-related early assignment risk on short calls

- The risk of early assignment rises when the underlying announces an ex-dividend date, because a long call holder may exercise early specifically to own the stock before the ex-date and collect the dividend (Source: "Webull - Policy", https://www.webull.com/policy?id=RHGQ1PH0M5049HQQPO0F2CBSN9_2.0, accessed 2026-11-25).
- This can happen whether the short call is in-the-money or not, per Webull's dividend-risk policy (Source: "Webull - Policy", https://www.webull.com/policy?id=RHGQ1PH0M5049HQQPO0F2CBSN9_2.0, accessed 2026-11-25).
- If assignment leaves the writer short the stock through the ex-dividend date, the writer owes the dividend on the payable date (Source: "Webull - Policy", https://www.webull.com/policy?id=RHGQ1PH0M5049HQQPO0F2CBSN9_2.0, accessed 2026-11-25).
- Webull's worked example: short 1 ABC $130 call (with a long $135 call) into a 3/3 ex-date with a $0.50 dividend puts the writer at risk of assignment on 3/2, the day before the ex-date; being short 100 shares on the ex-date creates a $50 dividend obligation (100 × $0.50) on top of breaking the spread (Source: "Webull - Policy", https://www.webull.com/policy?id=RHGQ1PH0M5049HQQPO0F2CBSN9_2.0, accessed 2026-11-25).
- The classic high-risk profile, from Webull's education material: an in-the-money call whose remaining time value is less than the dividend has a high likelihood of early assignment, generally on the day before the ex-dividend date (Source: "Investors Education Short Straddle - Webull", https://www.webull.com/learn/39T2WJ/HRwsEk/Short-Straddle, accessed 2026-11-25).
- Webull's stated avoidance method: close out the short option the day before the ex-date (Source: "Webull - Policy", https://www.webull.com/policy?id=RHGQ1PH0M5049HQQPO0F2CBSN9_2.0, accessed 2026-11-25).
- Not all dividends are announced with forewarning — some securities announce on the ex-date itself (Source: "Webull - Policy", https://www.webull.com/policy?id=RHGQ1PH0M5049HQQPO0F2CBSN9_2.0, accessed 2026-11-25).
- Covered-call note for the account holder: if your 100 shares are called away the day before the ex-date, *you* do not receive that dividend — the exercising holder who takes the shares before the ex-date does. Check ex-dates before leaving a covered call open into them.

### Expiration handling: cash account vs margin account

**The shared rule**

- It is the customer's responsibility to review expiring positions and ensure the account has sufficient equity to support an exercise or assignment; the resulting position may incur margin charges, hard-to-borrow fees, and market risk (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- If an exercise or assignment produces a Reg T or Money Due Call, you can avoid restrictions/penalties by covering the call on the day following expiration (T+1) (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).

**Cash account (the account holder's account)**

- In a cash account, exercising a call requires *cash* buying power equal to strike × 100 per contract, held until 8:00 PM ET on the exercise day; there is no borrowing to cover a shortfall (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- If a long ITM/ATM/near-the-money option cannot be supported by the account's equity, it may be automatically liquidated before the trading day ends rather than exercised (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- A cash-secured put that is assigned simply spends the reserved cash on 100 shares; a covered call that is assigned simply sells the 100 shares already held. Both are designed for a cash account. Any short option *without* the cash or shares behind it does not belong in this account type — and Level 2 does not permit uncovered writing.
- **UNKNOWN — cash-account-specific expiration playbook:** Webull does not publish a separate cash-account-only expiration procedure distinct from the general auto-liquidation / DNE / exercise discretion described in this section. The general policy is written to cover both account types, with the buying-power definition (cash vs overnight) as the documented difference.

**Margin account (for contrast)**

- In a margin account, exercising a call requires *overnight* buying power equal to strike × 100 per contract (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- An exercise or assignment in a margin account can create a margin debit and ongoing margin/hard-to-borrow charges on the resulting stock position — costs that cannot arise the same way in a cash account (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- A put exercised to establish a short sale is margin-only (see Early exercise above) (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).

### Webull's risk-management liquidation of expiring options — deadlines that matter

This is the section beginners get hurt by. Webull does not promise to save you, but it reserves the right to intervene, and its published expectation is that *you* act first.

- Webull expects every customer to close any OTM, ITM, or ATM option position that may pose a risk to the account or to Webull **at least 35 minutes prior to market close** on expiration day (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- If you fail to do so, you may be subject to auto-liquidation, a do-not-exercise, an exercise, or an assignment, depending on whether there is sufficient equity to support the underlying position (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- Webull is under no obligation to take any of those actions; position management remains the customer's responsibility (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- Webull Financial LLC reserves the right to close out options that pose a risk if exercised or assigned (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- More broadly, if exercise/assignment of open positions poses a risk to the account or to Webull, Webull may exercise offsetting positions, liquidate open positions, or open equity positions to fulfill assignment obligations (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- "Shortly before the end of trading on the expiration date, any In-the-Money options that lack sufficient equity for exercise will be automatically liquidated" (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).
- **No exact auto-liquidation clock time is published for US accounts — UNKNOWN.** Webull US documents say "shortly before the end of trading" and set the 35-minute customer expectation, but do not state "liquidation begins at 3:25 PM" or any equivalent fixed start time for US accounts. Do not rely on a last-hour rescue at a specific minute.
- Opening-position cutoffs on expiration day (current Help FAQ): single-leg options cannot be opened after 3:40 PM ET, and multi-leg strategies cannot be opened after 3:00 PM ET; orders beyond those times are automatically rejected or canceled (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Opening-position cutoffs (policy document, older wording): Webull does not offer opening of same-day expiring options at 1 hour prior to market close, and cancels opening orders for same-day expiring options 2 hours prior to market close (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- Failure to actively monitor positions into expiration may result in auto-liquidation, DNE instructions, exercise, or assignment, depending on account equity/margin (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).

**Beginner expiration-day checklist (synthesis of the rules above)**

1. By early afternoon on expiration day, decide for every expiring contract: close it, let it exercise (and confirm the cash/shares are present), or set DNE.
2. Treat 3:25 PM ET (35 minutes before a 4:00 PM close) as your personal hard deadline to have risky positions closed — that is Webull's published expectation.
3. Treat 4:00 PM ET as the last safe moment for DNE/exercise instructions, even though one Webull page says 4:30 PM.
4. Never hold a long ITM option into the close in a cash account unless the full strike × 100 cash is sitting in the account. "Webull will probably sell it for me" is not a plan — Webull explicitly says it has no obligation to act.

### Pin risk — when the stock closes at (or near) the strike

- Webull's official spread example defines the core danger: in a 10-lot short vertical call spread ($100 / $110 strikes, $10 width, $10,000 initial margin), if XYZ closes at $105 — between the strikes — the $100 call is ITM and the $110 call expires worthless, shifting risk from the defined $10,000 to a potential $100,000 assignment exposure; Webull names this "pin-risk" — the underlying pinning between the strikes (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- Webull's second scenario shows the after-hours trap: XYZ closes at $99 (both legs OTM), then rises to $103 in extended trading; the $100 call may still be assigned — in the example, 8 of 10 contracts assigned on Monday means buying 800 shares at $100, and a further rise to $115 produces a $12,000 loss, exceeding the spread's $10,000 theoretical max loss, before any hard-to-borrow fees (Source: "Option Expiration, Exercise, Assignment, and Potential Risks", https://www.webull.com/help/faq/10614-Option-Expiration-Exercise-Assignment-and-the-Potential-Risks, accessed 2026-11-25).
- The uncertainty is the point: in that after-hours scenario the short $100 call is "likely to be assigned but we do not know for sure, and we do not know exactly how many of the 10 contracts will be assigned" (Source: "Option Expiration, Exercise, Assignment, and the Potential Risks", https://www.webull.com/policy?id=MJHUU4KFSOP32F8IJOQNC0NOEB_2.2, accessed 2026-11-25).
- Regulatory/secondary note: the OCC lapses (does not auto-exercise) an option whose underlying closes exactly on the strike ("pinned"); the danger zone is the few cents around the strike plus after-hours movement, where holders can still file contrary instructions (Source: "Understanding Special Exercises and Pin Risk", https://www.interactivebrokers.com/campus/traders-insight/securities/options/understanding-special-exercises-and-pin-risk/?query=special+exercise, accessed 2026-11-25) [regulatory/secondary].
- **UNKNOWN — single-leg pin guidance:** Webull publishes pin-risk guidance only in the spread context above. It publishes no separate official pin-risk playbook for a single long or short option closing exactly at its strike. The safe beginner rule — close or set DNE well before the close when price is hovering at the strike — is a synthesis, not a quoted Webull instruction.
- the account holder's Level 2 cash account cannot hold spreads (spreads require a higher level / margin), so pin risk matters to him mainly in its simple form: a covered call or cash-secured put whose strike the stock is sitting on at the Friday close, where a few cents — or an after-hours move — decides whether 100 shares change hands over the weekend.

---
## Deposits, withdrawals & settlement

### ACH deposits — timelines and limits

- ACH deposits typically take 3–4 business days to process, though funds may be available sooner for trading via Instant Buying Power (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- If you deposit before 4:00 PM EST, the deposit settles at around 9:30 AM on the fourth business day after the deposit; if you deposit after 4:00 PM EST or on a weekend, it settles at around 9:30 AM on the fifth business day (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Webull's worked example: a Monday 3:00 PM deposit arrives Thursday 9:30 AM; a Monday 4:10 PM deposit arrives Friday 9:30 AM (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- The daily limit for ACH deposits is $200,000 (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- All deposits to Webull must be in US dollars; Webull does not accept other currencies for deposits (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Only one bank account can be linked per Webull account, and new bank accounts must be verified before transfers can be initiated (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Deposit status and estimated settlement date are tracked in the mobile app under Transfers → Recent Activity (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- **New-account deposit limit — UNKNOWN.** Webull publishes the general $200,000 daily ACH deposit limit, but no separate, lower deposit limit for newly opened accounts was found on its official pages. The only new-account-specific number Webull publishes in this area is the Instant Buying Power cap below.
- ACH transfers themselves are free; a reversed ACH transfer incurs a $5 fee charged by the clearing firm (Source: "Investors Education How to Deposit via ACH - Webull", https://www.webull.com/learn/courseware/JuPbwr/How-to-Deposit-via-ACH, accessed 2026-11-25).

### Instant Buying Power (provisional credit on pending ACH deposits)

- Instant Buying Power gives immediate access to funds deposited via ACH, enabling trading in stocks and ETFs before the deposit fully settles (Source: "Instant Buying Power", https://www.webull.com/help/faq/1020-Instant-Buying-Power, accessed 2026-11-25).
- Webull's deposit FAQ adds that Instant Buying Power can be used for stock, ETF, *and options* trading for eligible accounts (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Newly funded accounts typically receive up to $1,000 in Instant Buying Power; as deposits settle, the limit may increase based on net account value (Source: "Instant Buying Power", https://www.webull.com/help/faq/1020-Instant-Buying-Power, accessed 2026-11-25).
- The amount depends on account type, cash balance, incoming funds, positions' market value, personal credit, and transaction history — there is no published formula (Source: "Instant Buying Power", https://www.webull.com/help/faq/1020-Instant-Buying-Power, accessed 2026-11-25).
- Crediting timeline by initiation time (EST): 12:00 AM–9:29 AM → around 9:30 AM the same day; 9:30 AM–3:59 PM → typically within 15 minutes; 4:00 PM–11:59 PM → around 9:30 AM the following day; weekend deposits process on the next business day (Source: "Instant Buying Power", https://www.webull.com/help/faq/1020-Instant-Buying-Power, accessed 2026-11-25).
- Trading with Instant Buying Power incurs no fees or interest charges from Webull, though exchange/regulatory fees may apply (Source: "Instant Buying Power", https://www.webull.com/help/faq/1020-Instant-Buying-Power, accessed 2026-11-25).
- An ACH transfer from certain institutions may not qualify for Instant Buying Power due to higher reversal risk; linking an alternative bank or depositing by wire are Webull's suggested workarounds (Source: "Instant Buying Power", https://www.webull.com/help/faq/1020-Instant-Buying-Power, accessed 2026-11-25).
- Instant Buying Power is not credited until any open margin call in the account is met (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Instant Buying Power will not be granted if the account has had multiple deposit reversals (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Instant Buying Power will not be available to open positions in highly volatile stocks or leveraged ETFs, with volatility determined by Webull's internal risk policies (volume, price, market cap, sector, recent IPOs, hard-to-borrow status, one-day price moves, firm holdings) (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Proceeds from selling securities bought with Instant Buying Power replenish buying power intraday — unless those funds were already used in a day trade before reuse, in which case they do not restore buying power, and standard Good Faith Violation rules apply (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).

### ACH reversals and free riding on deposits

- An ACH deposit takes up to 4 business days to settle; if it is reversed before settlement, a $5 fee per reversal is charged and cannot be reversed (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- A reversal can also negatively affect your credit standing with Webull, potentially leading to account closure in severe cases (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Common reversal causes: insufficient funds in the bank account, duplicate transactions, bank rejection, and self-initiated recall (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- **Free riding (Webull's deposit sense):** using Instant Buying Power from an ACH deposit to buy and sell a position before the deposit fully settles, where the deposit is later reversed, results in trading restrictions; removing them requires depositing the full reversed amount and waiting for that deposit to settle, then contacting support (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- A pending ACH deposit can be cancelled in the mobile app only if the clearing firm has not processed it yet; cancellations are handled on a best-efforts basis (Source: "How do I make my first deposit via ACH. My account already has stocks.", https://www.webull.com/help/faq/269, accessed 2026-11-25).
- Do not confuse this deposit-related "free riding" with the Regulation T free-riding violation in the GFV section below — Webull uses related language for two different failures (unpaid-for trades vs reversed deposits). Both end in restrictions.

### Withdrawals — timelines, holds, limits, fees

- Even after an ACH deposit clears, the funds are subject to a standard withdrawal holding period and become available on the fifth business day following the deposit (Source: "How to withdraw funds via ACH?", https://www.webull.com/help/faq/287-ACH-Withdrawals, accessed 2026-11-25).
- Webull's withdrawal-availability chart states the same rule as a holding period: ACH = 5 business days (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Full holding-period table from that chart: Rollover Check 10 business days; ACH 5; ACH (Futures) 4; Direct Deposit 5; Debit Card 2; Wire 1 (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- ACH deposits initiated at or after 4:00 PM ET, or on non-business days, are processed the next business day, extending withdrawal availability by one business day; market closures and bank holidays also add a day (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- ACH withdrawals typically take 2–3 business days to process and appear in your bank account (Source: "How to withdraw funds via ACH?", https://www.webull.com/help/faq/287-ACH-Withdrawals, accessed 2026-11-25).
- The daily limit for ACH withdrawals is $100,000, with a 4:00 PM ET daily cutoff; if pending withdrawals have reached the limit, a new withdrawal can be attempted after the current one processes, usually in 1–2 business days (Source: "How to withdraw funds via ACH?", https://www.webull.com/help/faq/287-ACH-Withdrawals, accessed 2026-11-25).
- ACH deposits and withdrawals are free ($0) for US clients (Source: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25) [secondary summary of Webull's pricing pages].
- Webull's Pricing page confirms the transfer-fee context around withdrawals by wire: incoming domestic wire $8 / international $12.50 and outgoing domestic wire $25 / international $45 are the standard published wire figures summarized from Webull's own pages (Source: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25) [secondary summary of Webull's pricing pages].
- Debit-card withdrawals carry a 1.75% fee on the amount, per the same summary of Webull's US pricing (Source: "Webull fees: US, UK and Europe pricing explained", https://investingintheweb.com/brokers/webull-fees/, accessed 2026-11-25) [secondary summary of Webull's pricing pages].
- **Conflicting hold figure — crypto-account context only:** Webull's Bank and Internal Transfer FAQ states ACH deposits require 6 full business days before becoming eligible for withdrawal, withdrawable on the 7th business day — but that page governs funding a *crypto* account via the brokerage account, not ordinary brokerage withdrawals (Source: "Bank and Internal Transfer", https://www.webull.com/help/faq/11085-Fund-Transfer, accessed 2026-11-25).
- For the account holder's brokerage cash account, use the brokerage rule: **5 business days** before deposited ACH funds can leave, then **2–3 business days** for the ACH withdrawal itself to land. Deposit-to-bank round trip is therefore roughly 7–8 business days in the worst normal case.
- Assets transferred into Webull via ACATS are subject to a withdrawal hold of up to 30 days, starting the day after the transfer settles (Source: "How to withdraw funds via ACH?", https://www.webull.com/help/faq/287-ACH-Withdrawals, accessed 2026-11-25).
- Other documented reasons the withdrawable balance can be lower than expected: unsettled sale proceeds, pending orders/frozen funds (including IPO/secondary purchases), early-exercise amounts held back, required margin maintenance, and platform rewards needing 1–2 business days after credit (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Early exercise interaction: an early exercise request on a call reduces the available-to-withdraw balance by the exercise amount — e.g., one $5-strike call reduces it by $500 (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Dividend proceeds credited to the account become available for withdrawal on the next business day (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Funds from an internal transfer from another Webull account become withdrawable on the next business day after the transfer (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).

### Trade settlement — T+1 for stocks and options

- Both stock and option trades settle the following business day — i.e., T+1 (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Funds from sales are unavailable for withdrawal until they have fully settled (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Webull Canada's help states the same cycle explicitly: stock, ETF, and options trades take 1 business day to settle under the Trade Date + 1 (T+1) rule adopted since May 2024 (Source: "When Does My Trade Settle?", https://www.webull.ca/help/faq/633-When-Does-My-Trade-Settle, accessed 2026-11-25).
- Regulatory background: the US standard settlement cycle moved to T+1 on May 28, 2024, aligning stocks/ETFs with options and government securities, which already settled next-day (Source: "Understanding Settlement Cycles: What Does T+1 Mean for You?", https://www.nasdaq.com/articles/understanding-settlement-cycles%3A-what-does-t1-mean-for-you-0, accessed 2026-11-25) [regulatory/secondary].
- Money-market fund redemptions settle faster for withdrawal purposes: withdrawable the next business day if redeemed before 1:00 PM ET, or in two business days if redeemed after 1:00 PM ET; mutual fund redemptions use a 4:00 PM ET cutoff on the same pattern (Source: "Understanding Withdrawal Availability", https://www.webull.com/help/faq/11050, accessed 2026-11-25).
- Options exercise/assignment settlement follows the same next-business-day rhythm: exercise requests process overnight and positions/balances update the following business day (see Exercise section) (Source: "Exercising an Option Contract", https://www.webull.com/help/faq/659-Exercising-an-Option-Contract, accessed 2026-11-25).

### Unsettled funds and Good Faith Violations (cash accounts)

This is the cash-account rule that matters most for an active beginner. Margin accounts do not get GFVs; cash accounts do.

- Definition: a Good Faith Violation occurs when a stock is bought using unsettled funds and then sold before the original funds have settled (Source: "Margin Calls in a Cash Account", https://www.webull.com/help/faq/10775-Margin-Calls-in-a-Cash-Account, accessed 2026-11-25).
- Webull Learn states the same rule more generally: a GFV occurs when a cash account opens a position with unsettled funds and liquidates it before the settlement date (Source: "Trading Rules Every Investor Should Know", https://www.webullapp.com/learn/LVRAOc/yxZFqZ/Trading-Rules-Every-Investor-Should-Know, accessed 2026-11-25).
- You *may* buy with unsettled funds in a cash account — the violation is selling that new position before the funds that paid for it have settled (T+1 under the current cycle) (Source: "Trading Rules Every Investor Should Know", https://www.webullapp.com/learn/LVRAOc/yxZFqZ/Trading-Rules-Every-Investor-Should-Know, accessed 2026-11-25).
- Worked pattern (Webull's own blog example, amounts updated to T+1 timing): with $180 settled, buy XYZ for $180, sell it for $200 an hour later, then use the $200 unsettled proceeds to buy ABC — selling ABC before the XYZ proceeds settle is the GFV (Source: "Cash versus Margin: Pros and Cons", https://www.webull.com/blog/39-Cash-versus-Margin-Pros-and-Cons, accessed 2026-11-25).
- **After 3 violations:** the account is restricted to using settled funds only for 90 days, beginning the day after the 3rd GFV is issued; after the 90 days you may resume trading with unsettled funds, but each violation remains on the account for one year from its date (Source: "Margin Calls in a Cash Account", https://www.webull.com/help/faq/10775-Margin-Calls-in-a-Cash-Account, accessed 2026-11-25).
- **After 4 violations:** the account is restricted to liquidate-only for 90 days, lifted automatically 90 days after the most recent GFV was issued (Source: "Margin Calls in a Cash Account", https://www.webull.com/help/faq/10775-Margin-Calls-in-a-Cash-Account, accessed 2026-11-25).
- **After 5 violations — conflict in Webull's own material:** the current Help FAQ on cash-account calls stops at 4 violations and does not state a 5-violation consequence (Source: "Margin Calls in a Cash Account", https://www.webull.com/help/faq/10775-Margin-Calls-in-a-Cash-Account, accessed 2026-11-25).
- Webull Learn states that after 5 violations the account will be closed (Source: "Trading Rules Every Investor Should Know", https://www.webullapp.com/learn/LVRAOc/yxZFqZ/Trading-Rules-Every-Investor-Should-Know, accessed 2026-11-25).
- GFVs cannot be resolved or lifted by depositing funds or liquidating positions; each violation expires automatically — the Help FAQ says a year and one day after its due date, Learn says at the beginning of the 13th month from its trade day (Source: "Margin Calls in a Cash Account", https://www.webull.com/help/faq/10775-Margin-Calls-in-a-Cash-Account, accessed 2026-11-25).
- Cash accounts allow unlimited day trades *using settled funds*; using unsettled funds is what triggers GFV risk — the pattern-day-trader rule does not apply to cash accounts (Source: "Day Trading Rules", https://www.webull.com/help/faq/10954-Day-Trading-Rules, accessed 2026-11-25).
- Regulatory framing [regulatory/secondary]: a GFV is a broker-policy enforcement built on Regulation T's "good faith" payment language, while true free-riding — buying and selling without ever paying in full — triggers Regulation T's own 90-day freeze requiring full payment on trade date (Source: "Cash Account Violations: Good Faith, Free-Riding and Liquidation", https://finabase.io/learn/trading/cash-account-violations, accessed 2026-11-25) [regulatory/secondary].
- Related cash-account calls Webull documents on the same page: a Money Due (MD) Call (buying power exceeded, curable only by depositing at least the call amount), a Required Maintenance (RM) Call (negative cash balance from fees/charges, curable by deposit or liquidation; accounts with a negative cash balance may be liquidated at any time), and an S1 Call (a short position appearing in a cash account, requiring immediate review with the brokerage) (Source: "Margin Calls in a Cash Account", https://www.webull.com/help/faq/10775-Margin-Calls-in-a-Cash-Account, accessed 2026-11-25).
- **How to stay clean (synthesis):** in a cash account, only sell a position the same day if it was bought with money that was already settled that morning. Sale proceeds and Instant Buying Power are spendable immediately but not *re-sellable* until they settle the next business day.

### ACATS transfers — in and out

**Transferring OUT of Webull**

- An outgoing transfer is initiated through the *receiving* broker, not through Webull (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Outgoing fee: $75, deducted from the account's cash balance, for both full and partial outgoing transfers — charged by Apex Clearing (Webull) per transfer (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Webull's Pricing page states the same fee as "$75 per Outgoing Stock Transfer" charged by Apex (Source: "Webull Pricing - Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25).
- Outgoing transfers typically take around 3–5 business days via ACATS, as an estimate that varies with both institutions' processing (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Nontransferable assets on the way out: fractional shares, Treasury bonds, and money market funds cannot be transferred and will be liquidated once an account transfer is initiated (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Options contracts that expire within two weeks cannot be transferred out (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- All transactions, including trades and deposits, must be settled before an ACATS transfer can complete (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Recent deposits may be subject to a holding period of up to 30 days, starting from the day the deposit settled, which can delay an outgoing transfer (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Accounts with a margin (debit) balance can only complete a full transfer out; a partial transfer with a debit balance will be rejected (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- The receiving broker needs your account number with the prefix "WEB" (e.g., statement number 5JZ12345 is provided as WEB5JZ12345) and Webull's DTC number, 0158 (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Cost basis information is provided to the new institution within 10–15 business days; if it has not arrived after that, Webull will re-send it on request (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- In a partial transfer out, which tax lots move is determined by the account's active tax lot method — FIFO sends the oldest eligible lots first, LIFO the most recent (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).

**Transferring INTO Webull**

- You can transfer cash, stocks, and other supported assets into Webull via ACATS, as either a full transfer (everything) or a partial transfer (selected assets); only one transfer request can be in progress at a time (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- Incoming fee charged by Webull/Apex: $0; the delivering broker typically charges approximately $75 (confirm with that broker) (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- Webull's Pricing page likewise lists "Transfer to Webull: $0.00" via Apex, with the contra broker's charges separate (Source: "Webull Pricing - Clear & Transparent, Confident Trading", https://www.webull.com/pricing, accessed 2026-11-25).
- Transferable into Webull: US exchange-listed stocks, ETFs, ADRs, eligible options contracts, US Treasury bonds, corporate bonds, and OTC stocks tradeable on Webull — all must be tradeable on Webull, denominated in USD, with a minimum value of $100 (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- Incoming options contracts must not expire within the next 15 days to be eligible for transfer (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- Fractional shares will be automatically liquidated during an incoming transfer (i.e., they arrive as cash, not as fractions) (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- Unsupported for incoming transfer: cryptocurrencies, open-ended mutual funds, warrants and rights, and OTC stocks not tradeable on Webull; bonds maturing within 2 weeks of submission are generally rejected (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- Supported account types for ACATS into Webull: Individual Cash, Individual Margin, Traditional IRA, Rollover IRA, Roth IRA, and Joint (Cash or Margin) (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- A transfer of a margin account with an outstanding loan/debit into a Webull cash account will be rejected, because cash accounts cannot accept margin debt (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- **Incoming timeline — partially UNKNOWN:** Webull's Transfer Basics FAQ does not state a business-day estimate for incoming ACATS completion. Secondary trackers citing Webull put incoming transfers at roughly 3–5 business days, consistent with the outgoing estimate, but treat the exact incoming window as **UNKNOWN from Webull's own Transfer Basics page** as of this access.
- Incoming assets are subject to the up-to-30-day withdrawal hold noted in the Withdrawals section (Source: "How to withdraw funds via ACH?", https://www.webull.com/help/faq/287-ACH-Withdrawals, accessed 2026-11-25).

---
## Fractional shares

> **Read this section with care:** Webull's fractional-share rules are the most internally inconsistent topic in this file. The current Help Center FAQ (FAQ 10959) describes a modern product — $1 minimum, Market *and* Limit orders, extended-hours trading, stock-lending eligibility. An older Learn page and the still-linked legal Fractional Shares Addendum describe the original product — $5 minimum in the Addendum, Market orders only, regular hours only, no lending. Where they conflict, this file leads with the current Help FAQ for *how trading works today* and with the legal documents for *what rights fractions carry*, and flags every conflict explicitly.

### What fractional shares are on Webull

- Fractional shares let you buy a portion of a share rather than a whole share, investing in high-priced stocks with as little as $1; Webull offers fractional trading for select stocks and ETFs (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Fractional trading is available for select US stocks and ETFs; eligible securities are marked with a green diamond icon on the stock quote page (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Webull's Learn overview phrases eligibility more broadly — fractional shares for "most Stocks and ETFs that are available on our platform" — but the operative test is the same green-diamond marker on the individual security (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- Webull reserves the right to limit which stocks are available for fractional trading at any time (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- Quantities are calculated up to 5 decimal places when you invest by dollar amount (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- The Addendum states the rounding rule legally: fractional holdings are rounded to the fifth decimal place, fractional values to the nearest cent, and dividends to the nearest cent, which may affect crediting for dividends and splits (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).

### Minimums

- Current Help FAQ — buy minimum: $1 *and* more than 0.00001 shares (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Current Help FAQ — sell minimum: $0.01 *and* more than 0.00001 shares (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- The older Learn page agrees on the current minimums: $1 minimum buy (or 0.00001 shares) and $0.01 minimum sell with quantity greater than 0.00001 shares (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- **Conflict:** the legal Fractional Shares Addendum still states Webull "will not accept fractional share purchases with a value of less than $5.00" (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- Practical reading: the $1 Help Center minimum is the operative trading minimum today; the $5 Addendum figure is stale legal text that Webull has not updated. Do not plan around $5 — but know the signed addendum says it.

### How to place a fractional order, and order types

- Mobile app flow: select a fractional-eligible security → Trade → Order Type: Market/Limit → Amount in: Share/USD → enter quantity or dollar amount → review and confirm (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Desktop flow: search the stock → in the Trade widget click the $ icon next to the Quantity field → enter the dollar amount → review and confirm; WebTrade uses the Classic Trade widget's Share/$ toggle the same way (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Fractional trading is not supported on the Webull Tablet / Advanced Trading (HD) app, though the standard mobile app works on a tablet (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Current Help FAQ — order types: fractional trading supports Market and Limit orders (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- During regular market hours, Market or Limit orders can be placed using either a share amount or a dollar amount (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- In pre-market and post-market hours, only Limit orders are supported, and orders must be entered using a share amount (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- The Learn page states the amount-input rule slightly differently: Limit orders must be submitted using share amounts; Market orders can use dollar or share amounts (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- **Conflict — Market-only legacy rule:** the Fractional Shares Addendum states Webull "only accepts market orders for fractional shares and does not permit limit orders for fractional shares" (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- The January 2025 Fractional Share Trading disclosure likewise reflects the older design in its risk language, and the oldest Learn explainer states plainly "Currently, we only support market orders for fractional share trading" (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- Practical reading: Limit orders for fractions exist in the current product per the Help FAQ; the Market-only statements are legacy documents. Verify the order types offered on the live order ticket for your security before assuming a Limit fractional order is available.
- Fractional share orders cannot be modified once submitted; a still-pending order can be cancelled and resubmitted as a new order (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Short selling is not supported for fractional shares (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).

### Trading hours

- Current Help FAQ: fractional share trading is available during pre-market, regular market, and post-market hours, from 7:00 AM to 7:30 PM ET (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- **Conflict:** the Learn page states fractional trading is only available during regular market hours (9:30 AM–4:00 PM EST), and the Addendum states fractional orders may only be placed during market hours (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- Practical reading: extended-hours fractional trading (Limit, share-amount only) is the current Help-documented behavior; the regular-hours-only statements are legacy. Fractional trading is not documented as available in the overnight session — treat overnight fractional trading as **UNKNOWN / not offered** on current documentation.

### How fractional orders execute

- Per the Addendum, for an order containing fractional shares, the fractional component is executed by Webull's clearing firm, Apex Clearing Corporation, at the price Apex receives in the market; any whole-share component is executed in the market under best-execution principles, and the fractional share is then allocated to your account (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- The actual executed dollar amount of a fractional order may be higher or lower than the amount requested (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- Sale proceeds for whole or fractional shares are paid less any regulatory trading fees, rounded to the nearest $0.01 (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- **Batched windows — UNKNOWN as a current mechanism.** No current Webull Help page describes fractional orders being held and executed in batched windows (e.g., a few set times per day). The documented mechanism is execution through Apex at the market price Apex receives during the session in which fractional trading is offered. Whether any internal netting/batching occurs behind that description is **UNKNOWN** — Webull does not publish it.
- Fractional trading is subject to the same day-trading standards as whole-share trading (relevant to margin accounts under day-trading rules; the account holder's cash account is governed by the GFV rules instead) (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).

### Dividends on fractional shares

- If you hold a position that includes fractional shares and the security pays a cash dividend, you are eligible to receive a dividend payment for the fractional shares held (Source: "Investors Education Corporate Actions - Webull", https://www.webull.com/learn/courseware/0xKhCf/Corporate-Actions, accessed 2026-11-25).
- Dividends on fractions are proportionate to the fraction owned — the disclosure's example: owning 0.5 shares with a $1-per-share dividend pays $0.50 (Source: "Webull Financial LLC Disclosure – Risks and Information Related to Fractional Share Trading", https://u1sweb.webullfinance.com/agreement/dd044785885944adb969b656268b9545.pdf, accessed 2026-11-25).
- Dividends are rounded to the nearest cent, which can mean a very small fractional dividend rounds to $0.00 in practice (rounding rule) (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- In some cases a fractional dividend amount may be too small to automatically reinvest (Source: "Webull Financial LLC Disclosure – Risks and Information Related to Fractional Share Trading", https://u1sweb.webullfinance.com/agreement/dd044785885944adb969b656268b9545.pdf, accessed 2026-11-25).
- Fractional shares are generally treated in the same proportion as full shares for corporate actions such as stock splits, reverse splits, mergers, and spin-offs (Source: "Webull Financial LLC Disclosure – Risks and Information Related to Fractional Share Trading", https://u1sweb.webullfinance.com/agreement/dd044785885944adb969b656268b9545.pdf, accessed 2026-11-25).
- A stock split can itself create fractional shares, including on a symbol not enabled for fractional trading; liquidating such a split-created fraction may require contacting support (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).

### Voting rights — three Webull documents, three answers

- Corporate Actions education page: "for shareholder rights only whole shares would be eligible for proxy voting and the fractional piece of the position will not have any voting ability" (Source: "Investors Education Corporate Actions - Webull", https://www.webull.com/learn/courseware/0xKhCf/Corporate-Actions, accessed 2026-11-25).
- January 2025 disclosure: "Fractional shares typically do not carry voting rights… We will not aggregate client fractional shares for purposes of proxy voting" (Source: "Webull Financial LLC Disclosure – Risks and Information Related to Fractional Share Trading", https://u1sweb.webullfinance.com/agreement/dd044785885944adb969b656268b9545.pdf, accessed 2026-11-25).
- Fractional Shares Addendum: "Webull Financial will aggregate any proxy votes for fractional shares of Webull Financial customers. I understand that, while Webull Financial will report proxy votes, the issuer or issuer's designated vote tabulator may not fully count such votes" (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- Practical reading for the account holder: **do not count on voting with fractions.** If you own whole shares plus a fraction, the whole shares vote normally. Whether a fraction-only position's vote is aggregated and reported (Addendum) or not counted at all (education page and 2025 disclosure) is **unresolved in Webull's own documents — UNKNOWN which statement governs today.**

### Stock lending of fractional shares — another direct conflict

- Current Help FAQ: "Yes. Webull's stock lending program allows clients to lend out eligible fractional shares in addition to whole shares" (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- Older Learn page: "Fractional shares are not eligible for the Stock Lending Income Program" (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- Practical reading: the Help FAQ is the newer statement and likely reflects a program change, but Webull has left the contradictory Learn statement live. Treat fractional lending eligibility as **documented both ways — verify in the app's lending enrollment screen** before relying on lending income from fractions.

### Transferability — the one rule every document agrees on

- Fractional shares cannot be transferred to another broker in kind (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- On a full outgoing transfer, fractional shares are liquidated before the transfer, and the cash proceeds are sent as a residual transfer to the new brokerage (Source: "Trading Fractional Shares", https://www.webull.com/help/faq/10959-what-are-fractional-shares-and-how-can-i-trade-them-on-webull, accessed 2026-11-25).
- The outgoing-transfer FAQ lists fractional shares (with Treasury bonds and money market funds) as nontransferable assets that will be liquidated once an account transfer is initiated (Source: "Initiating Your Transfer", https://www.webull.com/help/faq/10958-Initiating-Your-Transfer, accessed 2026-11-25).
- Fractional shares also cannot be *accepted* via account transfer into Webull, and are automatically liquidated during an incoming transfer (Source: "Transfer Basics - Webull", https://www.webull.com/help/faq/10967, accessed 2026-11-25).
- The Addendum's legal framing: fractional shares are "unrecognized, unmarketable, and illiquid outside the Webull Financial platform," are "not transferrable in-kind," and "may only be liquidated and the proceeds withdrawn or transferred out" (Source: "Webull - Policy", https://www.webull.com/policy?id=1TJ4CTN9N03L7LI4F0N4T6R9O9_1.0, accessed 2026-11-25).
- The 2025 disclosure agrees: fractional shares are generally not transferable to other broker-dealers (Source: "Webull Financial LLC Disclosure – Risks and Information Related to Fractional Share Trading", https://u1sweb.webullfinance.com/agreement/dd044785885944adb969b656268b9545.pdf, accessed 2026-11-25).
- Beginner consequence: a $40 fractional position in an expensive stock is a Webull-only position. Leaving Webull means that fraction is sold (a taxable event, at whatever price liquidation obtains) and only the cash follows you. Whole shares transfer normally.

### Other fractional-share facts

- Fractional trading is not included in paper trading, per the Learn page (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).
- Engaging in fractional share trading poses unique risks and limitations, and fractional positions may be illiquid outside Webull — Webull's own risk framing, repeated across its fractional documents (Source: "What are fractional shares - Webullapp", https://www.webull.com/learn/p52DKF/GiKn5x, accessed 2026-11-25).

---

## UNKNOWNs — exercise, money movement & fractional shares (consolidated)

Webull's official pages, as accessed 2026-11-25, do **not** answer the following. Each is marked UNKNOWN in its section above as well.

1. **Exact US auto-liquidation start time on expiration day.** Documents say "shortly before the end of trading" plus a 35-minutes-prior customer expectation; no fixed clock time is published for US accounts.
2. **Assignment notification time and channel.** No Help FAQ states when or how (push/email/in-app) an assigned writer is notified; the Options Agreement only warns notice may not arrive until the week following exercise.
3. **Exercise/assignment fee on Webull's own pricing page.** No line item exists there; $0/$0 is reported by secondary reviewers only.
4. **Separate cash-account-only expiration procedure.** Only the general policy plus the cash-vs-overnight buying-power definition is documented.
5. **Single-leg pin-risk playbook.** Pin risk is documented only for spreads; no official guidance for a single option closing exactly at its strike.
6. **New-account ACH deposit limit.** Only the general $200,000/day limit and the $1,000 typical new-account Instant Buying Power figure are published.
7. **Incoming ACATS completion timeline on the Transfer Basics page.** That page states fees and eligibility but no business-day estimate.
8. **Fractional-share voting — governing rule.** Aggregation-and-reporting (Addendum) vs no voting ability / no aggregation (education page, 2025 disclosure) is unresolved.
9. **Fractional-share internal execution batching.** Apex execution at the market price Apex receives is documented; any internal netting/batching is not.
10. **Overnight-session fractional trading.** Documented sessions end at 7:30 PM ET; overnight availability is not documented.
11. **Which DNE/exercise deadline governs — 4:00 PM or 4:30 PM ET.** Both are live on webull.com; this file advises acting on 4:00 PM.
12. **Fifth-GFV consequence in the current Help FAQ.** The FAQ stops at 4 violations; account closure at 5 appears only in Webull Learn.

## Surprises — exercise, money movement & fractional shares

- **Webull disagrees with itself on the DNE deadline by 30 minutes** (4:00 PM in the policy document vs 4:30 PM in the Help FAQ) — on the single most time-sensitive instruction in options trading.
- **Fractional shares have two complete, contradictory rulebooks live at once:** $1 vs $5 minimum, Limit orders allowed vs Market-only, extended hours vs regular-hours-only, lending eligible vs lending ineligible, votes aggregated vs votes not counted. The Help FAQ and the legal Addendum cannot both be current.
- **The 35-minute rule is an expectation placed on the customer, not a promise by Webull** — and Webull explicitly reserves the right to do nothing. Beginners commonly assume the broker auto-sells expiring ITM options in the last hour as a guaranteed service; Webull documents it only as a discretionary right.
- **A short option can be assigned while out-of-the-money and can fail to be assigned while in-the-money** — both directions of surprise are documented in the same FAQ.
- **Deposit money is on three different clocks at once:** tradeable via Instant Buying Power within ~15 minutes, settled in 3–4 business days, and withdrawable only on the 5th business day — and a fourth clock (6 full days / 7th day) appears in the crypto-funding FAQ for the same ACH deposit route.
- **GFV consequences escalate past the familiar "90-day restriction":** the 4th violation brings 90 days of liquidate-only, and Webull Learn adds account closure at the 5th — a consequence the current Help FAQ never mentions.

---

*Compiled 2026-11-25 from webull.com Help Center, policy, Learn, and legal documents, with OCC/FINRA/SEC mechanics labeled [regulatory/secondary] where Webull's own pages were silent. This file is a knowledge base, not investment advice. Verify any deadline in the live app before acting on it — Webull revises these pages without notice, and, as documented above, its pages do not always agree with each other.*
## Cash management & APY

**What it is.** Cash Management is a feature that lets eligible clients earn daily interest on uninvested (idle) cash in their brokerage accounts; the cash is swept to program banks. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25)

**Who is eligible.** Cash Management is available for Cash, IRA, Joint, and Entity accounts; it is **not** supported for Margin accounts. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25) The enhanced (Premium) APY benefit is narrower: it applies only to Cash accounts — Margin accounts are not eligible for APY Cash Management at all, and the Premium cash page footnotes the high-yield offer as "Individual and Joint Cash Accounts only." (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25) (Source: "Access Webull Cash Management to Earn Interest on Your Cash - Webull", https://www.webull.com/trading-investing/cash-management, accessed 2026-11-25)

**The rates — and reconciling the "3.6% APY" vs "Unlock a 5.0% APY" banners.** Both banners are real, and they are **not** two competing base rates:

- **3.6% APY is the current Webull Premium rate** on uninvested cash. Webull's own footnote states: "The advertised 5.0% APY (annual percentage yield) consists of the current 3.60% APY available with Webull Premium plus a promotional 1.4% APY Booster." (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25)
- **5.0% APY is a temporary promotional total, not a standing rate.** It is 3.60% (Premium) + a 1.4% APY Booster. The Booster applies **for 30 days only**, on **up to $10,000** of eligible interest-bearing cash after activation, and the Booster Card must be claimed through My Rewards within 30 calendar days after issuance. (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25)
- **0.5% APY is the Standard (non-Premium) rate** shown in the same page's Premium-vs-Standard comparison table (Cash Management: Premium 3.6% APY, Standard 0.5% APY, each shown with "+ 1.4% APY" for the booster promotion). (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25)
- **IRA cash earns 0.10% APY**, and IRAs are not eligible for the enhanced Premium APY regardless of subscription status. (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25)

**All of these rates are variable.** Webull states the APY "is variable and may change over time," that subscribers receive a higher rate (excluding IRAs) and non-subscribers a lower rate, and that the Premium APY specifically "is variable and subject to change." (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25) (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25) Note that Webull's main Cash Management help page does **not** print the numeric APY — it says the current APY "can only be viewed through the mobile app" (Menu → Shortcuts → Cash Mgmt). The numbers above come from Webull's published Premium promotion page opened the same day. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25)

**Is a subscription required for the headline rate?** Yes — the 3.6% APY requires a Webull Premium subscription (see the Premium section below). The APY adjustment takes effect on the next business day after the subscription is activated, and there is **no maximum cash balance** for the extra APY — it applies to the entire eligible cash balance while subscribed. (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25)

**Fees and minimums.** Webull charges no fees for participating in Cash Management, and there are no minimum balance requirements. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25)

**How interest accrues and pays.** Interest is calculated on your **settled cash** (free credit balance), using the formula: daily interest = interest-bearing cash balance × current APY / 365 (366 in leap years). Interest accrues daily and is **paid automatically to your brokerage account on the 15th of each month** (or the prior business day if the 15th is not a business day). Joining does not reduce buying power. Cash held in reserve for cash-secured puts does **not** accrue interest. Funds added before the afternoon sweep (approximately 12:00 PM ET) are included in the same-day sweep. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25) (Source: "Access Webull Cash Management to Earn Interest on Your Cash - Webull", https://www.webull.com/trading-investing/cash-management, accessed 2026-11-25)

**FDIC insurance (pass-through via the bank sweep).** Uninvested cash is swept to program banks, where it becomes eligible for FDIC insurance up to **$250,000 per program bank, $5,000,000 in total**. The $250,000 per-bank limit includes any other deposits you hold at that same bank in the same ownership capacity. If you are **not** enrolled in Cash Management, your cash is protected under SIPC coverage only (see Security section). (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25) (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25)

**Enrollment.** Enrollment and unenrollment must be done in the **mobile app** (Menu → Shortcuts → Cash Mgmt); desktop access is not available for enrolling. Webull also notes it retired the older "reserve interest" product — clients who did not upgrade to the bank sweep product before July 1 were automatically unenrolled and must re-enroll in the app. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25)

**UNKNOWN — Cash management:** Webull's products page indicates non-subscribers may have tiered rates based on whether net account value exceeds $25,000, but the fetched page text redacted those tier numbers ("-- APY"), so the exact sub-tier rate(s) below the published 0.5% Standard figure are **UNKNOWN**. (Source: "Trading & Investing Products - Webull", https://www.webull.com/trading-investing, accessed 2026-11-25)

---

## Webull Premium

**What it is and what it costs.** Webull Premium is Webull's paid subscription tier. The current price is **$3.99 per month or $40 per year** when paid annually; mid-month enrollments are charged pro-rated, and the fee is paid from a Webull account you select. You can cancel anytime and keep Premium features until the end of the billing cycle; after expiry, standard interest rates and regular contract fees apply. (Source: "Subscription and Fees", https://www.webull.com/help/faq/11064-Subscription-and-Fees, accessed 2026-11-25)

**What it unlocks** (from Webull's official Premium comparison and help pages):

- **Higher cash APY:** 3.6% APY on uninvested cash in Individual and Joint Cash accounts, vs 0.5% APY Standard (both variable; IRAs stay at 0.10%). (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25)
- **Market data included:** Nasdaq Level 2 (Nasdaq TotalView) and OPRA real-time options data are $0/month with Premium, vs $2.99/month each on Standard; the data activates almost immediately after subscribing, after completing a non-professional questionnaire. Existing separate data subscriptions are **not** auto-cancelled — you must cancel them yourself to avoid duplicate charges. (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25) (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25)
- **Lower margin rates:** Premium's comparison table shows margin rates "as low as 4.15%" vs 8.74% Standard. (Source: "Make Your Every Dollar Count!", https://www.webull.com/ko-yield/bd, accessed 2026-11-25)
- **IRA Match:** Premium users receive a 3.5% contribution match (ongoing) and a 1% transfer/rollover match (limited-time), vs 1% contribution match and no transfer match for non-subscribers. To keep the match you must maintain Premium for 1 full year and keep the contribution/transfer in the account for a minimum of five years; the transfer/rollover match is capped at $2,500 on up to $250,000 of eligible transfers. (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25)
- **Tiered contract-fee discounts** on Index Options and Futures: first 1,000 contracts $0.50/contract, next 4,000 at $0.40, remaining at $0.30, with the volume count resetting monthly. (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25)
- **Joint accounts:** if one user on a joint account subscribes, the joint account receives the benefits, but the other user's individual accounts do not unless they also subscribe. (Source: "Benefits with Premium", https://www.webull.com/help/faq/11063-Benefits-with-Premium, accessed 2026-11-25)

**Tax note:** the Premium fee paid from an IRA is not considered a distribution and creates no taxable event. (Source: "Subscription and Fees", https://www.webull.com/help/faq/11064-Subscription-and-Fees, accessed 2026-11-25)

---

## App & desktop features

### Options: strategy builder / Discover

- Webull supports trading single options, covered calls, spreads, straddles, and more, on stocks, ETFs, and indices. (Source: "Options Trading Strategies for Webull Investors", https://www.webull.com/options-trading, accessed 2026-11-25)
- **Options Discover** is Webull's simplified options-trading flow — described as streamlining the trading process with "simpler ways to place an options trade" and "a simplified and easy-to-understand process for placing an options trade." For index options, Webull describes Options Discover as offering "ready-to-use templates across 14 strategy types." (Source: "Options Trading Strategies for Webull Investors", https://www.webull.com/options-trading, accessed 2026-11-25) (Source: "Trade Cboe Index Options with Webull - SPX, VIX, XSP", https://www.webull.com/partners/cboe, accessed 2026-11-25)
- The pre-built strategy list published on Webull's options page includes: Covered Calls, Buy-Writes, Cash-Secured Puts, Long Calls & Puts, Long Straddles, Long Strangles, Collars, Protective Puts, Credit Spreads, Debit Spreads, Butterflys, Condors, Iron Butterflys, Iron Condors, and naked calls and puts. (Source: "Options Trading on Webull's Powerful, Commission-Free Platform", https://www.webull.com/trading-investing/options, accessed 2026-11-25)
- Supporting tools on the same pages: Options Screener, configurable options chains with real-time Greeks and implied volatility, an Option Profit-Loss Diagram, Probability Analysis, an Options Calculator, Unusual Options Activity, Option Alerts, rolling options, leg in/leg out, and options paper trading. Equity options carry zero commissions and zero per-contract fees; index options carry a $0.55 per-contract fee on the options-trading page (regulatory/exchange fees may apply). (Source: "Options Trading Strategies for Webull Investors", https://www.webull.com/options-trading, accessed 2026-11-25) (⚠ The Pricing page and the options product page state $0.50 for index options — an official-source conflict; see the flag in the Fees section.)

### Events accounts (prediction / event contracts)

- Webull "Events" are **event contracts — prediction-market contracts** on whether a specific outcome will happen. You take a "Yes" or "No" position; **each contract settles at $1 if the event occurs, or $0 if it doesn't**, the price reflects the market's current expectation, and you can sell before expiration instead of holding to settlement. (Source: "Turn your predictions into trades - Webull", https://www.webull.com/prediction-markets?hl=en, accessed 2026-11-25)
- Tradable categories shown on Webull's prediction-markets page: Sports, Crypto, Financials, Economics, Culture, Climate, and Science & Tech. (Source: "Turn your predictions into trades - Webull", https://www.webull.com/prediction-markets?hl=en, accessed 2026-11-25)
- You need a separate **Events account**: existing Webull users activate it from their profile. (Source: "Turn your predictions into trades - Webull", https://www.webull.com/prediction-markets?hl=en, accessed 2026-11-25)
- **Regulator / entity:** Event contracts are offered through **Webull Futures LLC, a CFTC-registered FCM and NFA member** — i.e., the CFTC (Commodity Futures Trading Commission) regime, not the SEC/SIPC securities regime. Webull states plainly: "Event contract accounts are not protected by SIPC," and that event contract trading is speculative and may not be suitable for all investors. (Source: "Turn your predictions into trades - Webull", https://www.webull.com/prediction-markets?hl=en, accessed 2026-11-25)
- Practical mechanics from Webull's desktop education page: minimum cost is $0.02 per contract; fees are $0.01 charged by the exchange and $0.01 by the firm, on both opening and closing trades; event contracts trade with **limit orders only, Day orders only**; index events generally run 8 AM–4 PM ET and crypto events 8 AM–6 PM ET; on desktop only Index and Crypto events were available at the time of that page. The Events account type is only available to U.S. residents. (Source: "Trading Event Contracts on Webull Desktop", https://www.webull.com/learn/courseware/VR3orx/Trading-Event-Contracts-on-Webull-Desktop?courseId=vZ3jD8&sourcePage=InvestEducationLessonList, accessed 2026-11-25)
- **UNKNOWN — Events:** the official pages reviewed do not name the underlying exchange/venue the contracts clear through, so the venue is **UNKNOWN**.

### Recurring investments

- The recurring investment program automatically invests in a selected stock, ETF, or Wefolio at regular intervals, based solely on your instructions (Webull states this is not investment advice). It is **mobile-app only** and is supported in cash brokerage, margin, IRA, and joint accounts. (Source: "Understanding the Recurring Investment Program", https://www.webull.com/help/faq/10759-Understanding-the-Recurring-Investment-Program, accessed 2026-11-25)
- **Amounts:** Fixed amount — minimum **$1**, maximum $25,000 per setting. Dynamic amount — minimum $2, maximum $125,000 per setting. (Source: "Understanding the Recurring Investment Program", https://www.webull.com/help/faq/10759-Understanding-the-Recurring-Investment-Program, accessed 2026-11-25)
- **Frequencies:** every trading day (fixed only), weekly, every two weeks, or monthly. Orders are placed as **market orders at approximately 1:30 PM ET** on the chosen date (10:30 AM ET on early-close days; next trading day if the date falls on a weekend/holiday). (Source: "Understanding the Recurring Investment Program", https://www.webull.com/help/faq/10759-Understanding-the-Recurring-Investment-Program, accessed 2026-11-25)
- **Limits and funding:** up to 25 ongoing recurring investment settings per account; only one plan can be modified per day. You can fund from your account balance (cash accounts need settled funds/buying power at execution) or via a linked bank account with a recurring deposit (ACH typically takes up to 4 business days to settle). A plan is skipped if funds are insufficient, the security is unavailable, the account is restricted, or the order would cause a margin call. (Source: "Understanding the Recurring Investment Program", https://www.webull.com/help/faq/10759-Understanding-the-Recurring-Investment-Program, accessed 2026-11-25)
- **Dynamic recurring investment** adjusts the amount using a benchmark (e.g., S&P 500, NASDAQ, DJI) versus its 120-, 250-, or 300-day moving average: it invests less when price is above the average and more when below, always within 50%–200% of your set amount. Dynamic is not available for Wefolios or inverse, leveraged, or volatility ETFs. (Source: "Understanding the Recurring Investment Program", https://www.webull.com/help/faq/10759-Understanding-the-Recurring-Investment-Program, accessed 2026-11-25)

### Webull Desktop and WebTrade (web) vs mobile

- **Webull Desktop** is a downloadable app for Mac, Windows, or Linux (free, listed price $0) built around a customizable workspace: drag-and-drop widgets and windows, custom layouts, and "exclusive desktop-only tools." Named desktop features include Order Flow analysis, a charting command center with customizable technical indicators and personalized alerts, the Depth-based Price Ladder, the TurboTrader Panel, keyboard Hotkeys, Chart Trading (ordering from the chart), futures widgets (Performance and TurboTrader Futures), and integrated research tools (real-time news, financial reports, stock screeners). (Source: "Webull Desktop App - Advanced Trading Platform", https://www.webull.com/trading-platforms/desktop-app, accessed 2026-11-25)
- **WebTrade** is the browser platform: "Research, execute, and manage your trades quickly and easily directly in your browser." (Source: "Access Webull Cash Management to Earn Interest on Your Cash - Webull", https://www.webull.com/trading-investing/cash-management, accessed 2026-11-25)
- Webull's desktop page presents a product-availability comparison across Desktop, WebTrade, and Mobile covering Stocks/ETFs, Fractional Shares, Overnight Trading, Margin Trading, Equity Options, Index Options, Complex (multi-leg) Options, OTC Stocks, IPOs, ADRs, and US Treasury Bonds. (Source: "Webull Desktop App - Advanced Trading Platform", https://www.webull.com/trading-platforms/desktop-app, accessed 2026-11-25)
- Some things are **mobile-only** in the opposite direction: Cash Management enrollment and recurring investment setup/management are done in the mobile app. (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25) (Source: "Understanding the Recurring Investment Program", https://www.webull.com/help/faq/10759-Understanding-the-Recurring-Investment-Program, accessed 2026-11-25)
- **UNKNOWN — Platforms:** the per-platform checkmarks in Webull's Desktop/WebTrade/Mobile comparison table did not render as text in the fetched page, so exactly which of the listed products are exclusive to which platform is **UNKNOWN** from the text record.

### Watchlists and alerts

- **Alerts** notify you when market conditions you select are met, delivered by in-app push notification, email, text message, or phone call to the contact details on file. (Source: "Alerts - Webull", https://www.webull.com/help/faq/11116-Alerts, accessed 2026-11-25)
- Alert types documented by Webull: **Price Alerts** (asset trades above/below your price; you choose regular-hours-only vs including extended/overnight hours, and trigger frequency), **Volume Alerts**, **Price Movement Alerts** (sharp intraday moves, new 52-week high/low), **Default Indicator Alerts**, and **Custom Indicator Alerts** (your own conditions, with Quick Order Entry to pre-fill an order when the alert fires). (Source: "Alerts - Webull", https://www.webull.com/help/faq/11116-Alerts, accessed 2026-11-25)
- On mobile, you set an alert from a stock's detail page (alert button at the bottom), and manage all working alerts via Menu → Shortcuts → My Alerts. (Source: "Use Alerts to Keep Up with Price Movements", https://www.webull.com/learn/vpaXLv/PNfnTX/Use-Alerts-to-Keep-Up-with-Price-Movements, accessed 2026-11-25)
- **UNKNOWN — Watchlists:** Webull's education catalog includes watchlist lessons ("How to Manage Your Watchlist," "Create Your Own Watchlist"), but no official page reviewed stated a maximum number of watchlists or symbols per watchlist, so those limits are **UNKNOWN**.

---

## Tax documents

*Webull states it provides required tax documents but does not offer tax advice, and recommends consulting a qualified tax professional.* (Source: "Common Tax Form Questions", https://www.webull.com/help/faq/10993-Common-Tax-Form-Questions, accessed 2026-11-25)

### Which forms Webull issues, and when

All dates below are Webull's published **scheduled/estimated** delivery dates — Webull footnotes them "*Estimated availability date. Actual delivery may vary," and you get an email notification when a document is ready. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)

**Domestic individual accounts:**

- **Consolidated 1099 (1st Run)** — a single consolidated document containing **1099-B, 1099-DIV, 1099-INT, and 1099-MISC** — scheduled **January 31**. A **1st Correction Run** follows in **late February to early March**. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)
- What each part reports: **1099-B** — sales of securities, with proceeds, cost basis, transaction dates, and short- vs long-term gain/loss type. **1099-DIV** — dividends and distributions, including qualified vs nonqualified dividends, capital-gains distributions, spillover dividends, and foreign taxes paid. **1099-INT** — interest income and any federal tax withheld (this is where Cash Management interest is reported; Webull confirms Cash Management interest arrives on an annual tax form). **1099-MISC** — miscellaneous income of at least $600, including royalties, prizes/awards, promotion cash, and the total value of promotional stock received. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25) (Source: "Cash Management Program", https://www.webull.com/help/faq/10832-Cash-Management-Q-A, accessed 2026-11-25)

**IRAs:**

- **1099-R** (distributions from retirement plans) — scheduled **January 31**. It reports total distribution, taxable amount, federal withholding, distribution codes, rollovers, and conversions. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)
- **Form 5498** (IRA contributions) — scheduled **mid to late May**. It reports contributions (regular, rollover, conversions) and the IRA's year-end fair market value. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)

**Other account types:**

- **1042-S** (foreign persons' U.S.-source income subject to withholding) — **March 15**. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)
- **480.6A** (Puerto Rico taxpayers) — **February 28**. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)
- **1099-DA** (crypto accounts — digital asset sales/dispositions, with proceeds, cost basis, dates, and amounts) — **February 17**. Webull no longer issues separate crypto gain/loss PDFs/CSVs; everything is on the 1099-DA. Crypto forms are issued by Bakkt for residents of New York, Guam, or the Northern Mariana Islands, and by Webull Pay and/or Bakkt elsewhere (you may receive two 1099-DAs). (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25) (Source: "Accessing Tax Documents", https://www.webull.com/help/faq/10991-Accessing-Tax-Documents, accessed 2026-11-25)

**Why you might get two forms:** if you received an account-conversion email, you may receive two separate tax forms — one from Apex Financial and one from Webull Financial — depending on account activity. (Source: "Tax Document Availability", https://www.webull.com/help/faq/10989-Tax-Document-Availability, accessed 2026-11-25)

**Why you might get no form:** you receive a 1099 only if a threshold is met — more than $10 in dividends (1099-DIV) or interest (1099-INT), any sale of stocks/ETFs/options (1099-B), more than $600 in miscellaneous income (1099-MISC), more than $20 in Cash in Lieu payments, or an IRA distribution. No 1099 is issued if you certified as a non-U.S. resident on Form W-8BEN (you may get 1042-S instead), are a Puerto Rico resident (480.6 instead), or hold a C-Corp entity account. (Source: "Common Tax Form Questions", https://www.webull.com/help/faq/10993-Common-Tax-Form-Questions, accessed 2026-11-25)

**Free stock:** promotional stock is reported on 1099-MISC at its fair market price on the day of receipt (only if total miscellaneous income exceeds $600); when you later sell it, the sale is reported on 1099-B with a cost basis equal to the stock's closing price on the day it was awarded. (Source: "Common Tax Form Questions", https://www.webull.com/help/faq/10993-Common-Tax-Form-Questions, accessed 2026-11-25)

### Where to find your documents

- **Mobile app:** Account (bottom center) → select account → **Documents** → under Tax Document, tap the tax year to download the PDF. (Source: "Accessing Tax Documents", https://www.webull.com/help/faq/10991-Accessing-Tax-Documents, accessed 2026-11-25)
- **Desktop app:** Account → in the Account Details widget, click **Tax Documents** → select the form under Securities Tax Documents. (Source: "Accessing Tax Documents", https://www.webull.com/help/faq/10991-Accessing-Tax-Documents, accessed 2026-11-25)
- **Website:** My Account → **E-Documents → Securities Tax Documents** (crypto: E-Documents → Crypto Tax Documents). (Source: "Accessing Tax Documents", https://www.webull.com/help/faq/10991-Accessing-Tax-Documents, accessed 2026-11-25)
- **Closed accounts:** if you no longer have an active login, use **webull.com/edocs** (brokerage/futures/events) or **webullpay.com/edocs** (crypto), verifying identity with personal information including your Social Security number. (Source: "Accessing Tax Documents", https://www.webull.com/help/faq/10991-Accessing-Tax-Documents, accessed 2026-11-25)

### Cost basis and wash sales

- **Cost basis** is the original value/purchase price of an asset used to determine capital gains or losses when sold; each purchase batch has its own basis, and methods such as FIFO, LIFO, or specific identification determine which shares are treated as sold. On Webull's platforms your cost basis displays as an **average cost**; specific tax-lot visibility is not available, though lot-level basis can be confirmed via account statements and tax forms. (Source: "Cost Basis Explained", https://www.webull.com/help/faq/10995-Cost-Basis-Explained, accessed 2026-11-25) (Source: "Cost Basis Corrections", https://www.webull.com/help/faq/990-Cost-Basis-Corrections, accessed 2026-11-25)
- **Non-covered securities:** some sales show no cost basis on the 1099-B — e.g., securities purchased before 2011, for which Webull is not required to track/report basis to the IRS (you report the basis yourself, typically on Form 8949), or transferred-in securities whose basis data did not arrive (you can ask the delivering broker to resend it, usually 10–15 business days). (Source: "Understanding Your Tax Form", https://www.webull.com/help/faq/10996-Understanding-Your-Tax-Form, accessed 2026-11-25)
- **Wash sales:** a wash sale occurs when you sell a security at a loss and buy the same or a substantially similar security within a **61-day window (30 days before or after the sale)**. The loss is disallowed for current deduction; instead it is **added to the cost basis of the replacement shares**, and the replacement shares inherit the original holding period. The proceeds and cost basis totals on your 1099 are reported **adjusted for wash sales**. Wash-sale rules do not apply under a Section 475 mark-to-market election. To check whether you incurred one, Webull directs you to download and review your transaction records, and to consult a licensed tax advisor. (Source: "Understanding Wash Sales", https://www.webull.com/help/faq/10955, accessed 2026-11-25)
- **Corrections happen:** cost basis can change after a 1099 is sent (e.g., due to corporate actions), which leads to a corrected tax form being issued — consistent with the scheduled late-February/early-March correction run above. (Source: "Cost Basis Explained", https://www.webull.com/help/faq/10995-Cost-Basis-Explained, accessed 2026-11-25)

---

## Security & account protection

### Two-factor authentication (2FA) and account security features

- **2FA:** Two-Factor Authentication requires a verification code **sent to your registered phone number** when you log in from a new or unrecognized device, on top of your password. After successful verification, that device becomes a **trusted device** with quicker future logins. (Source: "Two-Factor Authentication (2FA)", https://www.webull.com/help/faq/10513-Two-Factor-Authentication-2FA, accessed 2026-11-25)
- Webull's security page describes the same system slightly differently — the code is "sent to a trusted device" — and lists the account-security toolkit: **2FA** (only authorized devices can access the account), **trusted-device management** (review/monitor all devices; unknown devices are blocked), a separate **trading password** (a unique password for trading, to prevent unauthorized transactions), and **login password plus pattern lock**. Security settings are managed in both the desktop platform and mobile app (mobile: Menu → Settings → Account & Security → Two-Factor Authentication). (Source: "Securing Your Account", https://www.webull.com/help/faq/10949-Securing-Your-Account, accessed 2026-11-25) (Source: "Two-Factor Authentication (2FA)", https://www.webull.com/help/faq/10513-Two-Factor-Authentication-2FA, accessed 2026-11-25)
- **First trade on WebTrade:** placing your first trade on a new device via the web platform requires a one-time authorization — a 4-digit code appears in a pop-up and must be entered in your mobile or desktop app within 10 minutes (Menu → Messages → Safety Reminder → Check Now); if you've never logged into the app, the code is texted to your registered number instead. (Source: "Two-Factor Authentication (2FA)", https://www.webull.com/help/faq/10513-Two-Factor-Authentication-2FA, accessed 2026-11-25)
- **If you suspect a compromise:** Webull advises reviewing/removing unrecognized devices, changing your password immediately to a strong unique one, enabling 2FA, never sharing your verification code, and contacting Webull immediately at +1 (888) 828-0618, via the support email listed on its help site, or via the in-app Support Hub (Menu → Support → Contact Support). (Source: "Avoiding Scams - Webull", https://www.webull.com/help/faq/10946-Avoiding-Scams, accessed 2026-11-25)
- **UNKNOWN — 2FA methods:** the official 2FA and security pages reviewed describe codes sent to the registered phone number / a trusted device only. Whether Webull also offers authenticator-app (TOTP) or email-based codes is **UNKNOWN** from the pages reviewed.

### SIPC membership — what it covers and what it does not

- Webull Financial LLC is a member of the Securities Investor Protection Corporation (SIPC). SIPC protects against the **loss of securities and cash in brokerage accounts if the firm fails financially**, up to **$500,000 per account, including a $250,000 limit for cash**. (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25)
- **Covered** (per Webull's list): stocks, bonds, mutual funds, money market funds, Treasury securities, and certificates of deposit. **Not covered:** commodities, currencies, contracts, futures and options on futures, and investment vehicles not registered with the SEC (e.g., limited partnerships). (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25)
- **SIPC does not protect against declines in market value** — it is custody protection if the broker fails, not insurance against losing money on investments. (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25) SIPC's own site (regulatory) states the same scope: SIPC "only protects the custody function of the broker dealer," does not protect against decline in value, worthless securities, or losses from bad investment advice, and is not the same as FDIC bank-deposit protection. (Source: "What SIPC Protects", https://www.sipc.org/for-investors/what-sipc-protects, accessed 2026-11-25)
- **How coverage applies across accounts:** coverage is determined by registration type — Individual accounts up to $500,000 (cash and margin accounts under the same individual registration are **combined** as one account); Joint accounts: each owner up to $500,000 separately; Entity accounts up to $500,000; and each IRA type (Traditional / Roth / Rollover) receives separate coverage up to $500,000. (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25)
- **Cash not in the sweep:** if you are not enrolled in Cash Management, your cash is protected under SIPC coverage only (the $250,000 cash sublimit above); cash swept into the Cash Management program banks carries FDIC coverage instead (see Cash management section). Event contract accounts are **not** protected by SIPC. (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25) (Source: "Turn your predictions into trades - Webull", https://www.webull.com/prediction-markets?hl=en, accessed 2026-11-25)
- Webull Financial LLC is also registered with the SEC and is a member of FINRA, NYSE, NASDAQ, and Cboe EDGX Exchange. (Source: "Who We Are", https://www.webull.com/help/faq/4-What-is-Webull-Financial-LLC, accessed 2026-11-25)

### Excess (additional) insurance

- Yes — Webull maintains **excess SIPC insurance through Lloyd's of London**, applying to the same investment types as standard SIPC, with an **aggregate limit of $100,000,000**, a **cash sublimit per account of $1,900,000**, and **no per-account limit for securities positions**. (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25)

### Reaching support

- **Fastest route — Support Hub** (while logged in): available on the mobile app, desktop app, WebTrade, and website; Webull recommends it because the team can securely review your account details. Mobile: Menu → Shortcuts → Support → blue "Contact Support" button. Website: More → Help under Resources → "Online Inquiry." (Source: "Who We Are", https://www.webull.com/help/faq/4-What-is-Webull-Financial-LLC, accessed 2026-11-25)
- **Phone:** +1 (888) 828-0618, **Monday through Friday, 8:00 AM – 5:00 PM ET**. **Email:** the support email listed on the Webull help site (write from the address associated with your account if possible). (Source: "Who We Are", https://www.webull.com/help/faq/4-What-is-Webull-Financial-LLC, accessed 2026-11-25)
- **Events/Futures support (separate desk):** phone 888-816-0040, Monday–Friday 8:00 AM–5:00 PM ET; the futures support email listed on the Webull help site; or via the Help Center. (Source: "Event Contract Troubleshooting and Support", https://www.webull.com/help/faq/11177-Event-Contract-Troubleshooting-and-Support, accessed 2026-11-25)
- **SIPC itself:** brochure/information at www.sipc.org or (202) 371-8300. (Source: "SIPC and FDIC Insurance", https://www.webull.com/help/faq/11026-SIPC-and-FDIC-Insurance, accessed 2026-11-25)

---

*Method note: 15 Webull pages were opened in full on 2026-11-25 (Cash Management Q&A, Cash Management product page, Benefits with Premium, Subscription and Fees, SIPC and FDIC Insurance, the Premium promotion page carrying the APY footnote, Tax Document Availability, Accessing Tax Documents, Common Tax Form Questions, Recurring Investment Program, Prediction Markets, Desktop App, Options Trading, Two-Factor Authentication, Securing Your Account). Remaining citations are to official Webull/SIPC pages retrieved the same day whose full text was captured in search results; a browser rate limit (HTTP 429) prevented re-opening those last pages individually, and no claim in this section depends on them for a rate or price.*

---

## Checker note — independent verification (2026-11-25)

This knowledge base was checked by **two independent checkers who did not write the sections they verified**. Each checker re-opened the cited official pages in full and compared the live page text against the draft claims, claim by claim.

**Coverage and verdicts:**

| Scope | Checked | Confirmed | Corrected | Unverifiable |
|---|---|---|---|---|
| Options approval levels + Spreads & multi-leg rules (100% of claims) | 64 | 62 | 1 | 1 |
| Margin mechanics (100% of claims) | 78 | 77 | 1 | 0 |
| Paper trading + Order types/TIF/Hours (100% of claims) | 103 | 95 | 0 | 8 |
| Spot sample: Account types & conversion, Quotes & fees, Exercise/money/fractional, Cash/features/tax/security | 98 | 90 | 0 | 8 |
| **Total** | **343** | **324** | **2** | **17** |

**Corrections applied before shipping (already reflected in the text above):**
1. **Level 4 tradable underlyings** were presented as settled from one page ("S&P 500, indices, and certain index ETFs"). Webull's naked-options education page says S&P 500 stocks only, index/ETF later. The conflict is now flagged inline in the Options approval levels section. (The $10,000 minimum itself is confirmed on three official pages.)
2. **Concentration Maintenance (CM) call trigger** omitted a stated condition. Concentration + a $500,000 debit do not by themselves trigger the call; the account must also be in deficiency under the elevated maintenance requirement. Corrected inline in Margin mechanics.
3. **Index-options contract fee conflict (found by Checker B, fixed across sections):** the Pricing page and options product page say **$0.50**/contract; the options-trading page says **$0.55**/contract. No draft had flagged that Webull disagrees with itself. A ⚠ conflict flag now appears in the Fees section, with cross-references at the other two mentions.
4. **Sourcing upgrades (no numbers changed):** the Webull Premium price ($3.99/mo, $40/yr) and the OPRA free-first-month framing, originally labeled [Secondary] in Quotes & fees, are in fact stated on official pages (Premium FAQ 11064; the options product page) and are now cited as official. The paper-trading simulator-disclaimer claims, originally read via search text after a rate limit, were verified against the full policy page and the caveat removed.

**What could not be verified (17 claims):** almost all are figures the drafts had already labeled [Secondary] or UNKNOWN — secondary-source numbers (e.g., the $1M paper balance, ORF/OCC transcriptions), developer-docs pages, and pages a checker did not re-open. One item stands out: a generic risk sentence attributed to the Options Agreement PDF rests on a search excerpt; the PDF was not opened in full by the draft author or the checker. It is consistent with verified pages but is **not verified as cited** — treat it as unverified. Three account-type claims cited to help FAQs 10950/10954/10849 were not re-opened by the spot checker; one of them (cash-account negative-balance liquidation) is corroborated verbatim on a different official page (FAQ 10775).

**Checker rulings on the known tension points** (all resolved from live page text, and reflected above): credit-spread buying power is **gross width**, not width − credit (width − credit is the max-loss formula — Webull's docs genuinely hold more buying power than the max loss); **all** spreads including debit spreads are margin-only at Level 3 with the $2,000 gate; long straddles/strangles, protective calls, and covered puts are margin-only even at Level 2; the **$25,000 PDT rule is eliminated** effective June 4, 2026 (FINRA Notice 26-10; phase-in ends Oct 20, 2027) — Webull's pdt-info page is current, its Day Trading Rules help article is internally mixed/stale, and whether an individual account has been migrated is UNKNOWN; margin rates confirmed as published (Standard flat 8.74%; Premium 5.45% → 4.15%, as of Oct 16, 2026); GTC lifespan is a real conflict (help page 90 days vs Order Handling Disclosure 60 days — do not rely on a GTC past 60 days); the Do-Not-Exercise deadline is a real conflict (help FAQ 4:30 PM ET vs policy document 4:00 PM ET — act on 4:00 PM); no official paper starting balance exists ("Unlimited virtual funds" only); the $0.12 fee example's "does not reconcile exactly" conclusion is fair — no combination of fixed rates on the official Pricing page sums to $0.12.

Full per-claim checker reports and the six section drafts are preserved in the project's research records.

---

## Appendix — Verified against the app

The seven lessons below were observed live in the app (screenshots and popups). **App behavior witnessed is ground truth for these seven items.** This appendix states, for each one, what the official documentation says and whether the two agree.

**Lesson 1 — The application offered only Level 1 and Level 2; Level 2 was approved instantly and its status page lists covered calls, cash-secured puts, and buying calls/puts.**
Docs: cash accounts can apply for up to Level 2 (help 10980, 8, 351); approval is "typically processed within 1–2 business days, **or even immediately**" (help 10979). **AGREE** — including the instant approval. One refinement: the app's status page is **not the complete Level 2 list**. The docs also place collars and protective puts at Level 2 in a cash account, and four more strategies (protective calls, covered puts, long straddles, long strangles) at Level 2 in a margin account. Do not treat the app status page as the full entitlement list.

**Lesson 2 — Tapping a spread raised: "Options level 3 and 4 strategies are only available in margin accounts."**
Docs: spreads require "a margin account with Level 3 options approval" plus $2,000 start-of-day margin equity (help 10980, 657); every spread family in Strategies Explained repeats "Level 3 in a margin account," debit spreads explicitly (help 10981); IRAs bar spreads outright (help 11011). **AGREE, completely.** The popup was the docs, verbatim in substance.

**Lesson 3 — Paper mode has Cash / Margin / Futures / Events sub-accounts, and the paper spread order was blocked in the paper Cash account ("Debit Spreads strategy is not available in Cash or IRA accounts — log in to an approved margin account") but built fine in the paper Margin account.**
Docs: the paper FAQ confirms paper trading spans stocks, ETFs, options, crypto, futures, and events, and that paper options support all live strategies (help 11069) — but **no official page enumerates the paper sub-accounts**, and no official page states the paper cash/margin split in so many words. The live rule it mirrors (spreads barred in cash accounts) is confirmed. **CONSISTENT, with a documentation gap:** the sub-account structure and the paper-specific spread gate are app-verified, officially undocumented (UNKNOWN as official statements).

**Lesson 4 — A paper options order placed after the close was refused outright: "You cannot place orders at this moment. Available trading hours are: 9:30 a.m.–4:00 p.m. ET" — not queued.**
Docs: paper options hours are 9:30 AM–4:00 PM ET (select index options to 4:15 PM), and "there is no extended market hours trading for options" in paper trading (help 11069; Options Paper Trading learn page). **AGREE** for paper. **The docs add a disagreement with any general version of this lesson:** live options are no longer 9:30–4:00 only — since Oct 22, 2026, eligible symbols trade 7:30–9:25 AM and 4:00–4:15 PM ET, limit-only, mobile/desktop only (help 11127). The refusal rule is a paper rule, not a Webull options rule.

**Lesson 5 — The RBRK 108/118 debit spread ticket showed buying power used of $10,502.12 in the cash-account context and $375.12 in the margin-account context.**
Docs: in margin, a debit spread's requirement is "the premium paid to open the position" (help 657) — $375.12 (debit $375 + $0.12 fee) matches exactly. For the cash figure, **no official spread formula produces $10,502.12**; the closest official formula is the cash-secured-put requirement, strike × 100 × contracts (help 657), which is the treatment the number is consistent with — the short leg priced as if fully cash-secured, with no spread recognition. **AGREE on margin; cash figure UNEXPLAINED by the docs (UNKNOWN)** — and moot, since the trade itself is barred in cash (Lesson 2).

**Lesson 6 — An in-app tooltip said options quotes are delayed unless subscribed to OPRA Real-Time Data.**
Docs: options quotes are delayed 15 minutes without OPRA; OPRA real-time is $2.99/month non-professional and complimentary while you trade options at least once a calendar month (help 126); paper options quotes inherit the live account's subscription status (Options Paper Trading learn page; simulator disclaimer). **AGREE.** Stock Level 1 quotes, by contrast, are real-time free by default — the delay is an options (and index) phenomenon.

**Lesson 7 — The paper Margin account showed an options buying power of $500.**
Docs: **no official page states a paper starting balance or any per-account buying-power allocation** — the product page says only "Unlimited virtual funds." The $1M-per-account figure exists only in secondary sources. The $500 options buying power has no documented explanation. **UNRESOLVED in the docs — both figures are UNKNOWN as official matters.** What is documented: legacy paper accounts can be reset to a user-entered amount; the new system's reset shows no amount field (help 11069). **Postscript:** the $500 was a manual user setting, chosen to mirror a realistic small-account real-money scale. Lesson 7's observed figure is therefore explained; only the absence of official paper-balance documentation remains open.

**Net verdict of the cross-check:** of the seven lessons, five are confirmed by the official documentation outright, one (Lesson 4) is confirmed for paper but materially incomplete for live trading, and two details (the paper sub-account structure in Lesson 3, and the balances in Lesson 7, plus the cash-ticket figure in Lesson 5) are app-observed facts that Webull's public documentation simply does not cover. Where docs and app could have disagreed, they did not: every popup the account holder hit was the documented rule, discoverable in advance — which is the entire reason this file exists.
