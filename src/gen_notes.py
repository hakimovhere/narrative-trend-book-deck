"""Generate docs/speaker_notes.tex and SPEAKER_SCRIPT.md from the notes in deck.template.html.

Slides are numbered by position, so the notes always match the deck.
Run: python3 gen_notes.py  (then: cd ../docs && tectonic speaker_notes.tex)
"""
import pathlib
import re

here = pathlib.Path(__file__).parent
root = here.parent
tpl = (here / "deck.template.html").read_text()

SPK = {
    "charis": ("Charis", "c1", "The question", "Why trend following, why crypto, and our idea of story baskets."),
    "shoh": ("Shohjahon", "c2", "The method", "The two rules, the daily routine, and the AI helper."),
    "max": ("Max", "c3", "The results", "What the strategy earned, the blind test, the client's two questions, co-movement and the AI result."),
    "hamid": ("Hamid", "c4", "The advice", "Size limit, honest limitations, the live check and the recommendation."),
    "all": ("Everyone", "navy", "Questions", "Leave the map on screen; each person takes the questions on their part."),
    "app": ("Appendix", "muted", "Backup slide", "After the Q\\&A slide and not part of the 10 minutes: show it if the jury asks how the code works (Shohjahon answers)."),
}

KEY = {
    "charis": [
        "10 of 11 crypto markets trend; 5 of 6 classic markets bounce back",
        "9 story baskets, 10 most-traded coins each, rebuilt monthly",
        "17 markets: 9 baskets + Bitcoin + Ether + 6 classic markets",
        "Data: Binance, CoinGecko, Yahoo, FRED; 2017 to 2026",
    ],
    "shoh": [
        "Lookbacks 20, 55, 100 days; safety line 3 ATR below the best close",
        "Top 3 baskets by 55-day momentum per unit of risk",
        "Risk budget 10\\% a year crypto, 5\\% ETFs; at most 100\\% invested",
        "Trade the day after the signal; costs for a \\$10M fund",
        "AI: Llama 3.2 3B, monthly, risk-on 1 / neutral 0.5 / risk-off 0; knows the world to Dec 2023",
    ],
    "max": [
        "\\$1 \\(\\to\\) \\$9.43 (Bitcoin \\$4.30); 28.6\\% a year; worst fall $-$31\\% (Bitcoin $-$81\\%)",
        "Sharpe 1.13 overall; 1.37 in-sample \\(\\to\\) 0.88 blind; DBMF 0.24, KMLM $-$0.26",
        "Daily 1.13 vs weekly 1.01 vs monthly 0.66",
        "39\\% of 913 trades win; a win is 2.9\\(\\times\\) a loss",
        "Correlation with stocks 0.36; gold, oil, bonds near 0",
        "AI after 2023: Sharpe 0.58 \\(\\to\\) 1.09, fall $-$21\\% \\(\\to\\) $-$12\\%, p = 0.13",
    ],
    "hamid": [
        "Sharpe by fund size: \\$10M 1.13, \\$100M 0.86, \\$1B 0.02",
        "20\\% slice next to DBMF: Sharpe 0.56 \\(\\to\\) 0.96, fall $-$20\\% \\(\\to\\) $-$14\\%",
        "Double costs: Sharpe 1.13 \\(\\to\\) 0.89",
        "Live: out of crypto since 16 Oct; Bitcoin $-$47\\% to 5 Dec; paper +0.05\\% in cash, 6\\% gold on 9 Dec",
    ],
}

# Shohjahon's formulas (checked against narrative_trend/src/signals.py, backtest.py, costs.py, config.yaml)
FORMULAS = [
    ("1. Buy: breakout",
     r"\text{buy if } P_t > \max(P_{t-N},\dots,P_{t-1}),\quad N\in\{20,55,100\}",
     "Today's close beats the highest close of the previous N days.",
     "55-day high \\$100, today \\$101: the 55-day judge says ON.",
     "buy if P(t) > highest close of the previous N days, N = 20, 55, 100"),
    ("2. ATR (typical daily move)",
     r"\text{ATR}_t = P_t \times \sigma^{\text{daily}}_{20}",
     "Price times the typical daily \\% move over about the last 20 days (baskets have no intraday high/low).",
     "\\$100 \\(\\times\\) 4\\% = \\$4.",
     "ATR(t) = P(t) x typical daily % move over ~20 days"),
    ("3. Sell: trailing stop",
     r"\text{sell if } P_t < \max_{\text{since entry}} P - 3\times\text{ATR}_t",
     "The safety line sits 3 typical moves below the best close since we bought; it only moves up.",
     "Best \\$130, ATR \\$4: line at \\$118; close \\$117 means sell.",
     "sell if P(t) < best close since entry - 3 x ATR(t)"),
    ("4. Signal: three judges",
     r"s = \tfrac13\left(s_{20}+s_{55}+s_{100}\right)\in\{0,\tfrac13,\tfrac23,1\}",
     "Each lookback is ON (1) or OFF (0); we average the three.",
     "Two of three ON: \\(s = 2/3\\).",
     "s = (s20 + s55 + s100) / 3, so 0, 1/3, 2/3 or 1"),
    ("5. Pick the top 3 stories",
     r"\text{score} = \frac{P_t/P_{t-55}-1}{\sigma^{\text{daily}}_{55}\sqrt{55}}",
     "55-day return divided by its risk; keep the 3 best baskets with \\(s>0\\). BTC and ETH do not compete.",
     "Rose 30\\% with low swings beats rose 60\\% with wild swings.",
     "score = 55-day return / (daily vol x sqrt(55)); keep the best 3 baskets with s > 0"),
    ("6. Position size",
     r"w = s\times\frac{b}{\sigma^{\text{annual}}_{60}},\quad b = 10\%\ \text{crypto},\ 5\%\ \text{ETF},\quad \sigma^{\text{annual}}_{60}=\sigma^{\text{daily}}_{60}\sqrt{365}",
     "Signal times risk budget divided by the market's yearly volatility (measured over 60 days).",
     "Basket, vol 80\\%, \\(s=1\\): \\(w = 10/80 = 12.5\\%\\) of the fund (\\$1.25M of \\$10M, split over its 10 coins).",
     "w = s x budget / yearly vol (60 days); budget 10% crypto, 5% ETF"),
    ("7. Caps: cash only",
     r"\textstyle\sum |w_{\text{crypto}}| \le 100\%,\quad \sum |w_{\text{ETF}}| \le 100\% - \sum |w_{\text{crypto}}|",
     "If the targets add up to more, they are scaled down. Crypto first; ETFs get what is left. No shorts: \\(w \\ge 0\\).",
     "Crypto 30\\%: the ETFs can use at most 70\\%.",
     "crypto total <= 100%; ETFs <= 100% - crypto total; all w >= 0"),
    ("8. Timing: trade tomorrow",
     r"r^{\text{fund}}_{t+1} = \textstyle\sum_i w_{i,t}\, r_{i,t+1} + \text{cash interest} - \text{costs}",
     "Weights decided at today's close earn tomorrow's returns: no peeking.",
     "",
     "fund return(t+1) = sum of w(t) x r(t+1) + cash interest - costs"),
    ("9. Cost per dollar traded",
     r"c = \text{fee} + \tfrac12\,\text{spread} + 0.5\,\sigma^{\text{daily}}\sqrt{\tfrac{\text{trade}}{\text{daily volume}}},\quad \text{spread} = 2\,\text{bp}\left(\tfrac{\text{volume}}{\$1\text{B}}\right)^{-1/2}",
     "Fee 10 bp crypto / 0.5 bp ETF; spread between 1 and 50 bp; the last term is market impact (square-root law). Fund size \\$10M.",
     "Bitcoin (\\$1.5B a day): spread about 1.6 bp. FET (\\$15M a day): about 16 bp.",
     "cost = fee + spread/2 + 0.5 x daily vol x sqrt(trade / daily volume); spread = 2bp x (volume / $1B)^(-1/2), 1 to 50 bp"),
    ("10. AI overlay (tested, not in the headline)",
     r"w_{\text{crypto, stocks}} \times m,\quad m = 1\ (\text{risk-on}),\ 0.5\ (\text{neutral}),\ 0\ (\text{risk-off})",
     "Once a month the AI's answer multiplies the crypto and stock positions.",
     "",
     "w(crypto, stocks) x 1 / 0.5 / 0 for risk-on / neutral / risk-off"),
]

QA = {
    "charis": [
        ("Why crypto and not stocks?", "Crypto trends (10 of 11 markets); stocks mostly bounced back in 2018--2026."),
        ("Why baskets, not single coins?", "Single coins often die or are illiquid; a basket of 10 gives cleaner trends and spreads the risk."),
        ("Where is the data from? Can we rerun it?", "Free public sources; one command downloads everything again, and the cleaned data ship with the code."),
    ],
    "shoh": [
        ("Why 20, 55 and 100 days?", "Classic short, medium and long channels; we average them instead of picking one. Every combination we tried works (blind Sharpe 0.49--1.17)."),
        ("Why no shorting?", "The fund buys coins and ETFs with cash; research shows crypto shorts usually lose; it keeps risk simple."),
        ("Why do ETFs hold most of the money?", "Risk-based sizing: crypto is 4--5 times as volatile, so even with twice the risk budget (10\\% vs 5\\%) it needs much less money than an ETF."),
        ("How does the AI avoid cheating?", "Knowledge cutoff Dec 2023, dates removed from inputs, judged only on 2024 onward, temperature 0."),
    ],
    "max": [
        ("Why not just buy Bitcoin?", "In the blind test its Sharpe (0.83) was about ours (0.88) but it fell 53\\% vs 21\\%; since 2018 it fell 81\\%."),
        ("Isn't 1.37 \\(\\to\\) 0.88 overfitting?", "Some decay is normal (grid median 1.16 \\(\\to\\) 0.61); our rules were frozen in advance; the trend funds dropped far more."),
        ("Is it significant?", "Full period yes (95\\% range 0.44--1.83). The blind test alone is too short (range $-$0.23 to 1.96)."),
        ("Why only 39\\% winning trades?", "Normal for trend following: small, frequent losses and rare big wins (2.9\\(\\times\\) bigger)."),
    ],
    "hamid": [
        ("Why \\$100M?", "Beyond it, our own orders move prices too much: Sharpe 0.86 at \\$100M, 0.38 at \\$500M, near zero at \\$1B."),
        ("How bad is the dead-coin problem?", "We cannot measure it exactly; it flatters basket returns, so start small and check live."),
        ("What would you do next?", "Keep paper trading, run the AI beside it, rebuild baskets with historical lists, measure real costs."),
        ("Why not just buy DBMF?", "DBMF's blind Sharpe was 0.24 vs our 0.88; adding our crypto part as a 20\\% slice lifts DBMF from 0.56 to 0.96."),
    ],
}

UNI = {"−": "$-$", "×": "\\(\\times\\)", "÷": "\\(\\div\\)", "→": "\\(\\to\\)", "–": "--", "—": "---", "≈": "\\(\\approx\\)", "’": "'"}


def tex(s: str) -> str:
    s = s.replace("\\", "\\textbackslash{}")
    for a, b in [("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("{", "\\{"), ("}", "\\}")]:
        if a in ("{", "}"):
            continue
        s = s.replace(a, b)
    for a, b in UNI.items():
        s = s.replace(a, b)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = s.replace("[click]", "\\clk{}")
    s = s.replace("(pause)", "\\pause{}")
    s = re.sub(r"\[([^\]]+)\]", r"\\stage{\1}", s)
    return s


def md(s: str) -> str:
    return s.replace("[click]", "**[click]**").replace("(pause)", "*(pause)*")


slides = []
for i, m in enumerate(re.finditer(r'<section([^>]*)>(.*?)</section>', tpl, re.S), 1):
    attrs, body = m.groups()
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
    h = re.search(r"<h[12][^>]*>(.*?)</h[12]>", body, re.S)
    title = re.sub(r"<[^>]+>", "", h.group(1)).strip() if h else "Narrative Trend Book"
    title = re.sub(r"\s+", " ", title)
    n = re.search(r'<aside class="notes">(.*?)</aside>', body, re.S)
    note = n.group(1).strip() if n else ""
    script, _, asked = note.partition("||")
    asked = re.sub(r"^If asked:\s*", "", asked.strip())
    asked = asked[:1].upper() + asked[1:]
    clicks = script.count("[click]")
    slides.append(dict(n=i, id=a["id"], spk=a["data-speaker"], t=int(a["data-time"]), title=title,
                       script=script.strip(), asked=asked, handoff=a.get("data-handoff", ""), clicks=clicks))

total = sum(s["t"] for s in slides)
words = round(sum(len(re.sub(r"\[[^\]]+\]|\(pause\)|\*\*", "", s["script"]).split()) for s in slides if s["t"] and s["spk"] != "all"), -1)

# ---------------- LaTeX ----------------
L = []
w = L.append
w(r"""% Generated by src/gen_notes.py from the deck's notes. Do not edit by hand.
\documentclass[11pt,a4paper]{article}
\usepackage[margin=1.9cm,headheight=14pt]{geometry}
\usepackage{fontspec}
\setmainfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\usepackage{graphicx,booktabs,xcolor,enumitem,fancyhdr,array,tabularx}
\usepackage[most]{tcolorbox}
\usepackage[hidelinks]{hyperref}
\definecolor{navy}{HTML}{14203A}\definecolor{amber}{HTML}{C76A0E}\definecolor{muted}{HTML}{5A647C}
\definecolor{c1}{HTML}{2B5DA8}\definecolor{c2}{HTML}{C76A0E}\definecolor{c3}{HTML}{2E7D4F}\definecolor{c4}{HTML}{7B3F98}
\definecolor{bad}{HTML}{B42318}\definecolor{badsoft}{HTML}{FBE1DE}\definecolor{ambsoft}{HTML}{FCEBD7}
\color{navy}\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\setlist{itemsep=1pt,topsep=2pt}
\renewcommand{\arraystretch}{1.22}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyhead[L]{\small\color{muted}Narrative Trend Book · Speaker notes}\fancyhead[R]{\small\color{muted}Pitch: Friday 11 December 2026}
\fancyfoot[C]{\small\color{muted}\thepage}
\newcommand{\clk}{\tcbox[on line,colback=amber,colframe=amber,coltext=white,arc=2pt,boxsep=0pt,left=3pt,right=3pt,top=1pt,bottom=1pt]{\scriptsize\bfseries CLICK}}
\newcommand{\pause}{{\color{muted}\itshape (pause)}}
\newcommand{\stage}[1]{{\color{muted}\itshape [#1]}}
\begin{document}
\begin{tcolorbox}[enhanced,colback=navy,colframe=navy,arc=0pt,left=16pt,right=16pt,top=16pt,bottom=16pt]\color{white}
{\small\color{amber!70!white}\bfseries SPEAKER NOTES\par}\vspace{4pt}
{\fontsize{26}{30}\selectfont\bfseries Narrative Trend Book\par}\vspace{4pt}
{\large Your script, slide by slide: what to say, when to click, and what to answer.\par}
\end{tcolorbox}

\textbf{How to read this.} Each slide has its picture, its time, and the words to say. \clk{} means press the arrow key (the next thing appears). \pause{} means stop for a second and look at the jury. \stage{grey text} is an action, not something to say. \textbf{Bold} words are the ones to stress. The red ``If asked'' box is backup: do not say it unless someone asks.

\textbf{Keys.} Arrow keys or space: next / back. \textbf{P}: presenter window (your notes, a clock for the current speaker, and who comes next). \textbf{N}: notes on screen. \textbf{T}: timer. \textbf{F}: full screen.

\textbf{Comfort tips.} You do not need to memorise word for word: learn the \textbf{first sentence} and the \textbf{bold numbers} of each slide, and let the animation lead you. Speak slowly; ten minutes is enough. When you hand over, say the handoff line and look at the next speaker.

\section*{Running order}
\begin{center}\small
\begin{tabular}{@{}rlllrr@{}}
\toprule
\# & Slide & Speaker & Clicks & Time & Clock \\
\midrule
""")
clock = 0
for s in slides:
    nm, col = SPK[s["spk"]][:2]
    clock += s["t"]
    w(f"{s['n']} & {tex(s['title'])} & \\textcolor{{{col}}}{{\\textbf{{{nm}}}}} & {s['clicks']} & " + (f"{s['t']}\\,s & {clock // 60}:{clock % 60:02d}" if s['t'] else "backup & ") + " \\\\\n")
w(r"""\bottomrule
\end{tabular}\\[3pt]{\footnotesize\color{muted}Total """ + f"{total // 60}:{total % 60:02d}" + r""". The scripts are about """ + f"{words:,}" + r""" words: at a calm pace (about 125 words a minute) you finish on time.}
\end{center}
""")

for key in ["charis", "shoh", "max", "hamid", "all", "app"]:
    nm, col, role, what = SPK[key]
    mine = [s for s in slides if s["spk"] == key]
    secs = sum(s["t"] for s in mine)
    rng = f"Slide {mine[0]['n']}" if len(mine) == 1 else f"Slides {mine[0]['n']}--{mine[-1]['n']}"
    timing = f", about {secs // 60}:{secs % 60:02d}." if secs else ", not timed."
    w(r"\newpage" + "\n")
    w(rf"""\begin{{tcolorbox}}[enhanced,colback={col},colframe={col},arc=0pt,left=14pt,right=14pt,top=10pt,bottom=10pt]\color{{white}}
{{\small\bfseries {role.upper()}\par}}{{\fontsize{{22}}{{26}}\selectfont\bfseries {nm}\par}}
{{\normalsize {what} \textbf{{{rng}}}{timing}\par}}
\end{{tcolorbox}}
""".replace("Slides 16--16", "Slide 16"))
    if key == "shoh":
        prev = slides[mine[0]["n"] - 2]          # Charis's last slide
        last, nxt = mine[-1], slides[mine[-1]["n"]]   # your last slide, Max's first slide
        start = sum(x["t"] for x in slides[: mine[0]["n"] - 1])
        end = start + secs
        mid = start + sum(x["t"] for x in mine[:2])
        c = lambda v: f"{v // 60}:{v % 60:02d}"
        first_max = re.split(r"(?<=[.!?])\s", nxt["script"])[0].rstrip(".")
        w(r"\begin{tcolorbox}[enhanced,breakable,colback=c1!6,colframe=c1,boxrule=0pt,leftrule=3pt,arc=0pt,title={\bfseries Your transitions: Charis \(\to\) you \(\to\) Max},colbacktitle=c1,coltitle=white]" + "\n")
        w(rf"""\textbf{{1. Taking over from Charis}} (end of slide {prev['n']}, clock {c(start)})
\begin{{itemize}}[leftmargin=14pt]
\item \textbf{{Your cue}} is her last line: \emph{{``{tex(prev['handoff'])}''}} When she says your name, step forward and look at the jury.
\item \textbf{{One click}} (you, or whoever drives the laptop) brings up slide {mine[0]['n']}. Take one breath before you speak: the chart animates first.
\item \textbf{{Your first words}} (already the start of your slide {mine[0]['n']} script) link her baskets to your rules: ``Thank you, Charis. She showed you \emph{{what}} we hold; I'll show you \emph{{when}} we buy and sell. It takes only two rules.''
\end{{itemize}}
\textbf{{2. Inside your part}} (each bridge is already the first sentence of the next slide's script)
\begin{{itemize}}[leftmargin=14pt]
\item Slide {mine[0]['n']} \(\to\) {mine[1]['n']}: ``Those are the two rules. Now let's follow one basket through one day.''
\item Slide {mine[1]['n']} \(\to\) {mine[2]['n']}: ``That's the daily routine. On top of it, we tested one idea with an AI.''
\item \textbf{{Clock checks}} (presenter window, P): start {c(start)} \(\cdot\) slide {mine[2]['n']} by about {c(mid)} \(\cdot\) hand over at {c(end)}. Your part is {c(secs)}.
\item \textbf{{If you are late}}, drop the last sentence of slide {mine[0]['n']} (the 20/55/100 pill says it) and the safety-rules sentence of slide {mine[1]['n']} (the pills say it). That saves about 10 seconds.
\end{{itemize}}
\textbf{{3. Handing over to Max}} (end of slide {last['n']}, clock {c(end)})
\begin{{itemize}}[leftmargin=14pt]
\item \textbf{{Your last line:}} \emph{{``{tex(last['handoff'])}''}} Ask the question to the jury, pause one second after ``make money?'', then turn towards Max on ``Max will show you''.
\item \textbf{{One click}} brings up slide {nxt['n']} (\$1 became \$9.43), then step aside and stop talking: the next words are Max's.
\item \textbf{{Why it works:}} Max opens with ``{tex(first_max)}'', the answer to your question, so the story flows without a gap.
\end{{itemize}}
""")
        w(r"\end{tcolorbox}" + "\n")
    if key in KEY:
        w(r"\begin{tcolorbox}[colback=ambsoft,colframe=amber,boxrule=0pt,leftrule=3pt,arc=0pt,title={\bfseries\color{amber}Your numbers},colbacktitle=ambsoft,attach title to upper={\ \ }]" + "\n")
        w(r"\begin{itemize}[leftmargin=12pt]" + "".join(f"\\item {k}\n" for k in KEY[key]) + r"\end{itemize}\end{tcolorbox}" + "\n")
    for s in mine:
        w(rf"""\begin{{tcolorbox}}[enhanced,breakable,colback=white,colframe={col}!40,arc=2pt,boxrule=0.6pt,left=8pt,right=8pt,top=6pt,bottom=6pt,
title={{\bfseries Slide {s['n']} · {tex(s['title'])}\hfill {str(s['t']) + '\\,s' if s['t'] else 'backup, not timed'}}},colbacktitle={col}!12,coltitle=navy]
\begin{{minipage}}[t]{{0.36\linewidth}}\vspace{{0pt}}\includegraphics[width=\linewidth]{{img/slide-{s['n']:02d}.png}}\\[2pt]
{{\footnotesize\color{{muted}}{s['clicks']} click{'s' if s['clicks'] != 1 else ''}}}\end{{minipage}}\hfill
\begin{{minipage}}[t]{{0.6\linewidth}}\vspace{{0pt}}\setlength{{\parskip}}{{4pt}}\linespread{{1.12}}\selectfont
{tex(s['script'])}
\end{{minipage}}
""")
        if s["handoff"]:
            w(rf"\par\vspace{{4pt}}{{\color{{{col}}}\bfseries Handoff:}} ``{tex(s['handoff'])}''" + "\n")
        if s["asked"]:
            w(r"\tcbsubtitle[colback=badsoft,coltext=bad]{If asked}" + "\n" + "{\\small " + tex(s["asked"]) + "}\n")
        w(r"\end{tcolorbox}" + "\n")
    if key == "shoh":
        w(r"\begin{tcolorbox}[enhanced,breakable,colback=white,colframe=c2,boxrule=0.8pt,arc=2pt,left=8pt,right=8pt,title={\bfseries Your formulas (backup for questions; not on the slides)},colbacktitle=c2,coltitle=white]" + "\n")
        for name, f, plain, ex, _ in FORMULAS:
            w(rf"\textbf{{{name}}}\par\vspace{{-2pt}}\[ {f} \]\vspace{{-4pt}}{{\small {plain}" + (rf" \textcolor{{c1}}{{Example: {ex}}}" if ex else "") + r"}\par\medskip" + "\n")
        w(r"\end{tcolorbox}" + "\n")
    if key in QA:
        w(r"\begin{tcolorbox}[colback=badsoft,colframe=bad,boxrule=0pt,leftrule=3pt,arc=0pt,title={\bfseries\color{bad}Questions you own in Q\&A},colbacktitle=badsoft,attach title to upper={\ \ }]" + "\n")
        w(r"\begin{description}[leftmargin=0pt,itemsep=3pt]" + "".join(f"\\item[{q}] {a}\n" for q, a in QA[key]) + r"\end{description}\end{tcolorbox}" + "\n")
w(r"\end{document}" + "\n")
(root / "docs" / "speaker_notes.tex").write_text("".join(L))

# Same formulas for the study guide (\input{formulas} in study_guide.tex)
F = [r"% Generated by src/gen_notes.py. Do not edit by hand." + "\n",
     r"\begin{tcolorbox}[enhanced,breakable,colback=white,colframe=amber,boxrule=0.8pt,arc=2pt,left=8pt,right=8pt,title={\bfseries All the strategy formulas in one place},colbacktitle=amber,coltitle=white]" + "\n"]
for name, f, plain, ex, _ in FORMULAS:
    F.append(rf"\textbf{{{name}}}\par\vspace{{-2pt}}\[ {f} \]\vspace{{-4pt}}{{\small {plain}" + (rf" \textcolor{{blue}}{{Example: {ex}}}" if ex else "") + r"}\par\medskip" + "\n")
F.append(r"\end{tcolorbox}" + "\n")
(root / "docs" / "formulas.tex").write_text("".join(F))

# ---------------- Markdown ----------------
M = ["# Speaker script: Narrative Trend Book\n",
     f"Generated from the deck's notes (`src/gen_notes.py`). {len(slides)} slides, about {total // 60} min {total % 60:02d} s of speaking. "
     "**[click]** = press the arrow key. *(pause)* = stop and look at the jury. The PDF version with slide pictures is `docs/speaker_notes.pdf`; "
     "the full study guide is `docs/study_guide.pdf`.\n"]
cur = None
for s in slides:
    if s["spk"] != cur:
        cur = s["spk"]
        nm, _, role, what = SPK[cur]
        M.append(f"\n## {nm}: {role.lower()}\n\n{what}\n")
        if cur == "shoh":
            M.append("\n**Your transitions.** Take over from Charis when she says your name: one click to slide 5, then \"Thank you, Charis. She showed you *what* we hold; I'll show you *when* we buy and sell. It takes only two rules.\" "
                     "Between slides: \"Those are the two rules. Now let's follow one basket through one day.\" / \"That's the daily routine. On top of it, we tested one idea with an AI.\" "
                     "Hand over to Max with your last line, pause after \"make money?\", turn to Max, one click to slide 8, then step aside: Max opens with \"Here is the answer.\"\n")
    M.append(f"\n### Slide {s['n']} · {s['title']} ({str(s['t']) + ' s' if s['t'] else 'backup, not timed'})\n\n{md(s['script'])}\n")
    if s["handoff"]:
        M.append(f"\n> Handoff: \"{s['handoff']}\"\n")
    if s["asked"]:
        M.append(f"\n*If asked:* {s['asked']}\n")
    if s["id"] == "s7":
        M.append("\n#### Your formulas (backup for questions)\n\n" + "".join(f"- **{n}:** `{m}`\n" for n, _, _, _, m in FORMULAS))
(root / "SPEAKER_SCRIPT.md").write_text("".join(M))
print(len(slides), "slides,", total, "seconds")
