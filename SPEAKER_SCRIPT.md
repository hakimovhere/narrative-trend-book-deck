# Speaker script: Narrative Trend Book
Generated from the deck's notes (`src/gen_notes.py`). 17 slides, about 10 min 00 s of speaking. **[click]** = press the arrow key. *(pause)* = stop and look at the jury. The PDF version with slide pictures is `docs/speaker_notes.pdf`; the full study guide is `docs/study_guide.pdf`.

## Charis: the question

Why trend following, why crypto, and our idea of story baskets.

### Slide 1 · Narrative Trend Book (15 s)

Good morning. We are Charis, Shohjahon, Max and Hamid. *(pause)* Today **you are the hedge fund**, and we are your advisors. In ten minutes we answer one question: **should you follow trends in crypto, and if yes, how?**

### Slide 2 · Should a fund follow crypto trends? (35 s)

Here is what you told us. You see crypto rising, but you don't know what a coin is really worth. **That's fine**, because trend following doesn't need it. [point to the card] The idea is simple: **buy what is rising, and sell when it stops rising.** We don't predict anything. We just follow the price. **[click]** You also gave us two open questions: **how many assets** should the fund hold, and **how often** should it trade? We answer both today.

### Slide 3 · Crypto keeps going. Classic markets bounce back. (40 s)

First, we checked whether crypto even trends. Our test asks a simple question: **when a price moves, does the move keep going** over the next weeks, or does it bounce back? [the crypto dots light up] In crypto the answer is yes for **10 of 11 markets**. **[click]** In classic markets like stocks, gold and bonds, it's the opposite: **5 of 6 bounce back**. So crypto is a natural home for trend following.

*If asked:* The test is the Lo–MacKinlay variance ratio at 20 days. Oil is the one classic market that trends; Privacy coins are the one crypto basket that does not. One market alone is rarely significant (Gaming is, z = 2.1); the evidence is the pattern across 17 markets, plus breakout tests.

### Slide 4 · We trade the story, not the single coin (50 s)

Here is our twist. Instead of betting on single coins, we group them by **story**, what the market calls narratives: AI coins, meme coins, gaming coins, and so on. **Nine baskets.** Each basket holds the **10 most-traded coins** of its story, rebuilt every month. When a story gets hot, the whole basket moves, and we ride it. **[click]** Next to the baskets we hold **Bitcoin and Ether**, and **six classic markets**: US stocks, tech stocks, gold, bonds, oil and the euro. Seventeen markets, all bought with cash. *(pause)* **Shohjahon will now show you how the machine decides when to buy and when to sell.**

> Handoff: "Shohjahon will now show you how the machine decides when to buy and when to sell."

*If asked:* Coins come from Binance daily prices and CoinGecko categories, 2017 to 2026. A coin needs $1M daily volume and 30 days of history. Stablecoins and wrapped tokens are removed.

## Shohjahon: the method

The two rules, the daily routine, and the AI helper.

**Your transitions.** Take over from Charis when she says your name: one click to slide 5, then "Thank you, Charis. She showed you *what* we hold; I'll show you *when* we buy and sell. It takes only two rules." Between slides: "Those are the two rules. Now let's follow one basket through one day." / "That's the daily routine. On top of it, we tested one idea with an AI." Hand over to Max with your last line, pause after "make money?", turn to Max, one click to slide 8, then step aside: Max opens with "Here is the answer."

### Slide 5 · Buy the breakout. Sell on the slip. (65 s)

Thank you, Charis. She showed you **what** we hold; I'll show you **when** we buy and sell. It takes only **two rules**. [point at the blue dashed line] The blue line is the **highest price of the last weeks**: here, **$100**. **[click]** Rule one: today the price closes at **$101**. That beats $100, so a trend has started: we **buy**. **[click]** Now the **safety line**. Here a typical day moves the price by **$4**, so the line sits three of those, **$12, below the best price**. The price climbs to **$130**, so the line climbs to 130 minus 12: **$118**. It only moves up, never down. **[click]** Rule two: the price drops to **$117**. That is below $118, so the trend is over: we **sell**. We kept 16%, and we were out **before the big fall**. *(pause)* In reality we run this with 20, 55 and 100 days at once.

*If asked:* Entry is a Donchian breakout; the safety line is an ATR trailing stop, 3 ATR below the best close since entry (at the start 101 − 12 = $89). The ensemble signal is 0, ⅓, ⅔ or 1. Signals at day t's close trade at day t+1.

### Slide 6 · Every day, the same five steps (55 s)

Those are the two rules. Now let's follow one basket through one day: the **AI basket**. After the close, the machine reads the prices of all 17 markets. **[click]** Three judges ask: is it a 20, 55 or 100-day high? Two say yes, so the signal is **two thirds**, and it is still above its safety line. **[click]** Of the baskets that are on, we keep the **3 rising most steadily**. AI is one. **[click]** Size: two thirds, times our 10% risk budget, divided by its 80% volatility: **8.3% of the fund**, about **$830,000**. **[click]** Costs: about 0.3%, so **$2,500**. **[click]** Tomorrow we buy **$83,000 of each of its 10 coins**. Decide today, trade tomorrow: **no peeking**. **[click]** And three safety rules: **no borrowing, no short selling, crypto first**. Then it repeats, every day.

*If asked:* Example numbers are illustrative. Weight = signal × risk budget ÷ 60-day volatility; budgets 10% a year for crypto, 5% for ETFs (an S&P 500 ETF at 16% volatility gets 5 ÷ 16 = 31%). Narratives ranked by 55-day return ÷ 55-day volatility. Cost = fee + half spread + 0.5 × daily vol × √(trade ÷ daily volume), modelled for a $10M fund.

### Slide 7 · Once a month, an AI checks the mood (35 s)

That's the daily routine. On top of it, we tested one idea with an AI. Once a month, a small AI model reads the **economic data** and the **central bank's statement**, and answers: **is it a good time to take risk?** **[click]** Risk-on keeps our positions **as they are**. Neutral **cuts them in half**. Risk-off **steps out**. **[click]** It only knows the world up to 2023, so we judged it **only on 2024 to 2026**. *(pause)* **Does all of this make money? Max will show you.**

> Handoff: "Does all of this make money? Max will show you."

*If asked:* Llama 3.2 3B via Ollama, run locally. Dates are removed from the macro snapshot. It is compared with a simple rule-based baseline. Answers are cached in llm_stance.csv.

#### Your formulas (backup for questions)

- **1. Buy: breakout:** `buy if P(t) > highest close of the previous N days, N = 20, 55, 100`
- **2. ATR (typical daily move):** `ATR(t) = P(t) x typical daily % move over ~20 days`
- **3. Sell: trailing stop:** `sell if P(t) < best close since entry - 3 x ATR(t)`
- **4. Signal: three judges:** `s = (s20 + s55 + s100) / 3, so 0, 1/3, 2/3 or 1`
- **5. Pick the top 3 stories:** `score = 55-day return / (daily vol x sqrt(55)); keep the best 3 baskets with s > 0`
- **6. Position size:** `w = s x budget / yearly vol (60 days); budget 10% crypto, 5% ETF`
- **7. Caps: cash only:** `crypto total <= 100%; ETFs <= 100% - crypto total; all w >= 0`
- **8. Timing: trade tomorrow:** `fund return(t+1) = sum of w(t) x r(t+1) + cash interest - costs`
- **9. Cost per dollar traded:** `cost = fee + spread/2 + 0.5 x daily vol x sqrt(trade / daily volume); spread = 2bp x (volume / $1B)^(-1/2), 1 to 50 bp`
- **10. AI overlay (tested, not in the headline):** `w(crypto, stocks) x 1 / 0.5 / 0 for risk-on / neutral / risk-off`

## Max: the results

What the strategy earned, the blind test, the client's two questions, co-movement and the AI result.

### Slide 8 · $1 became $9.43. In Bitcoin: $4.30. (35 s)

Here is the answer. [point at the chart] One dollar in our strategy in 2018 became **nine dollars forty-three**. One dollar in Bitcoin became **four dollars thirty**, and look at the path: Bitcoin fell **81%** on the way. **[click]** Our strategy grew **28.6% a year**, and its worst fall was **31%**. One fun fact: only **39% of our trades** make money, but a winning trade is almost **three times bigger** than a losing one. Small losses, big wins: that is trend following.

*If asked:* Sharpe ratio 1.13 over 2018–2026, after all costs. Bitcoin's Sharpe is 0.54. 913 trades in total.

### Slide 9 · Tested blind, it still beats real trend funds (40 s)

A backtest can lie if you keep tuning it until it looks good. So we ran a **fair test**. [point at the timeline] We fixed all rules using **2018 to 2022 only**, then ran them **blind** on 2023 to 2026. We measure with the **Sharpe ratio**: the return you get for each unit of risk. [the grey bars] These are the years where we chose the rules. **[click]** And this is the blind test. Ours drops to **0.88**, which is normal. But the real trend funds, DBMF and KMLM, fall to **0.24** and **below zero**. Bitcoin matched us, but with a **53% fall** on the way.

*If asked:* 360 configurations tested; deflated Sharpe 0.93; probability of backtest overfitting 0.56, which is why we froze the rules in advance. Bootstrap 95% interval for the blind Sharpe: −0.23 to 1.96. DBMF data start in May 2019 and KMLM in December 2020, so their rule-setting period is shorter.

### Slide 10 · Trade daily. Hold three baskets. (30 s)

Now your two questions. **How often?** Daily wins clearly: a Sharpe of 1.13, against 0.66 for monthly, even after paying more costs. Crypto trends start and end fast. **[click]** **How many?** More baskets give more return, but also **bigger falls**. We picked **three baskets** before seeing any results. Five did a bit better, but we **don't change the rules after the fact**.

*If asked:* Daily was pre-registered unless in-sample monthly beat it or costs ate over 30% of gross returns; in-sample daily 1.37 vs monthly 0.77, costs 12% of gross. Zero baskets means BTC, ETH and the six classic markets only.

### Slide 11 · New for your fund. AI helps, maybe. (35 s)

Two extras. Does our strategy move with markets you already own? [point] A little with stocks, about **0.36**. With gold, oil and bonds, **almost nothing**. So it brings something new to your fund. **[click]** And the AI? In its fair test it lifted the Sharpe from **0.58 to 1.09**, and cut the worst fall from **21% to 12%**. But with only three years of data, **this could still be luck**. *(pause)* **So, should you invest? Hamid.**

> Handoff: "So, should you invest? Hamid."

*If asked:* Fed and inflation-release days show no special effect on our returns. The AI said risk-off in 64% of months. Bootstrap 95% interval for the Sharpe gain: −0.69 to 1.80.

## Hamid: the advice

Size limit, honest limitations, the live check and the recommendation.

### Slide 12 · It works best below $100 million (40 s)

Before you say yes, one important limit: **size**. [point at the line] When a fund gets bigger, its own orders push prices against it. Up to **100 million dollars**, the strategy keeps most of its edge. Beyond that, costs eat it. At one billion, almost nothing is left. **[click]** And if you already own a trend fund like DBMF, you don't need the full book. Add our crypto part as a **20% slice**: the Sharpe goes from **0.56 to 0.96**, and the worst fall shrinks from **20% to 14%**.

*If asked:* Costs use square-root market impact on daily volume. Above about $300M our Sharpe drops below DBMF's.

### Slide 13 · What could make us wrong (35 s)

We want to be honest about what could make us wrong. One: **dead coins are missing**. We used today's coin lists, so coins that died earlier aren't counted, and the baskets look a bit better than they really were. **[click]** Two: **the blind test is short**. Four years cannot fully prove it. **[click]** Three: **costs are estimates**. But even if costs were **double**, our Sharpe would only fall from 1.13 to 0.89. That is still better than the real trend funds.

*If asked:* Other limits are ETF weekends counted as zero-return days, CPI dates approximated, macro data at latest vintage, and a small 3B AI model tested on 36 months.

### Slide 14 · Right now, our rules are out of crypto (40 s)

Does it work right now? [point at the chart] This is Bitcoin over the last four months. On **16 October** our rules saw the trend break and sold the last crypto. Since then Bitcoin fell **47%**, including 27% in three days last week. **We held none of it.** **[click]** Our paper trading started on 6 December. The fund sat **in cash** and earned the interest: plus 0.05%. Today it holds its first position, 6% in gold. Crypto bounced a little, but our rules **wait for a real new high** before buying back. No trend, no bet.

*If asked:* The 16 October exit comes from the backtest rules run on data to 2 December; the paper-trading log starts 6 December with timestamps (results/paper). Bitcoin's bounce since 5 December is not a new high: it is still 40% below its 55-day high.

### Slide 15 · Yes, invest. Like this: (40 s)

So, our advice. *(pause)* **Yes, invest.** **[click]** Trade **daily**, with cash only: no borrowing, no short selling. Hold **Bitcoin, Ether, the three strongest story baskets**, and six classic markets. Keep it **below 100 million dollars**, or as a 20% slice next to a trend fund you already own. Test the **AI helper on paper** first, before it touches money. And we didn't stop at a backtest: **paper trading has been live since 6 December**. **[click]** Thank you. We're happy to take your questions.

## Everyone: questions

Leave the map on screen; each person takes the questions on their part.

### Slide 16 · Ask us anything (10 s)

Leave this slide on during questions. Each question goes to the person who owns that topic; anyone can add a sentence after.

## Appendix: backup slide

After the Q\&A slide and not part of the 10 minutes: show it if the jury asks how the code works (Shohjahon answers).

### Slide 17 · How the code works (backup, not timed)

If you want to see how it is built: [point at the top bar] every setting lives in **one file**, config.yaml, so nothing is hidden in the code. The code runs in **five steps**. First it **downloads free data**. **[click]** Then it **builds the nine story baskets**. **[click]** It computes the **signals**: the three judges and the safety lines. **[click]** It runs the **backtest**, trading day by day and paying the costs. **[click]** Then it **tests and reports**: the blind test, the overfitting checks, the AI, and every chart. **[click]** One command, **python main.py analyze**, rebuilds every number in about two minutes. Another one runs our **paper trading**.

*If asked:* The entry point is main.py, with the commands download, build, llm, analyze, paper and all. Results use a fixed data cut-off of 2 December 2026, so new downloads do not change them. The LLM step needs Ollama and takes about an hour, but its answers are cached in llm_stance.csv. Other files: ts_analysis.py (trend tests), metrics.py (Sharpe, drawdown), comovement.py (correlations, event study, Granger), plots.py (figures).
