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
    w(f"{s['n']} & {tex(s['title'])} & \\textcolor{{{col}}}{{\\textbf{{{nm}}}}} & {s['clicks']} & {s['t']}\\,s & {clock // 60}:{clock % 60:02d} \\\\\n")
w(r"""\bottomrule
\end{tabular}\\[3pt]{\footnotesize\color{muted}Total """ + f"{total // 60}:{total % 60:02d}" + r""". The scripts are about 1,260 words: at a calm pace (about 125 words a minute) you finish on time.}
\end{center}
""")

for key in ["charis", "shoh", "max", "hamid", "all"]:
    nm, col, role, what = SPK[key]
    mine = [s for s in slides if s["spk"] == key]
    secs = sum(s["t"] for s in mine)
    w(r"\newpage" + "\n")
    w(rf"""\begin{{tcolorbox}}[enhanced,colback={col},colframe={col},arc=0pt,left=14pt,right=14pt,top=10pt,bottom=10pt]\color{{white}}
{{\small\bfseries {role.upper()}\par}}{{\fontsize{{22}}{{26}}\selectfont\bfseries {nm}\par}}
{{\normalsize {what} \textbf{{Slides {mine[0]['n']}--{mine[-1]['n']}}}, about {secs // 60}:{secs % 60:02d}.\par}}
\end{{tcolorbox}}
""".replace("Slides 16--16", "Slide 16"))
    if key in KEY:
        w(r"\begin{tcolorbox}[colback=ambsoft,colframe=amber,boxrule=0pt,leftrule=3pt,arc=0pt,title={\bfseries\color{amber}Your numbers},colbacktitle=ambsoft,attach title to upper={\ \ }]" + "\n")
        w(r"\begin{itemize}[leftmargin=12pt]" + "".join(f"\\item {k}\n" for k in KEY[key]) + r"\end{itemize}\end{tcolorbox}" + "\n")
    for s in mine:
        w(rf"""\begin{{tcolorbox}}[enhanced,breakable,colback=white,colframe={col}!40,arc=2pt,boxrule=0.6pt,left=8pt,right=8pt,top=6pt,bottom=6pt,
title={{\bfseries Slide {s['n']} · {tex(s['title'])}\hfill {s['t']}\,s}},colbacktitle={col}!12,coltitle=navy]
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
    if key in QA:
        w(r"\begin{tcolorbox}[colback=badsoft,colframe=bad,boxrule=0pt,leftrule=3pt,arc=0pt,title={\bfseries\color{bad}Questions you own in Q\&A},colbacktitle=badsoft,attach title to upper={\ \ }]" + "\n")
        w(r"\begin{description}[leftmargin=0pt,itemsep=3pt]" + "".join(f"\\item[{q}] {a}\n" for q, a in QA[key]) + r"\end{description}\end{tcolorbox}" + "\n")
w(r"\end{document}" + "\n")
(root / "docs" / "speaker_notes.tex").write_text("".join(L))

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
    M.append(f"\n### Slide {s['n']} · {s['title']} ({s['t']} s)\n\n{md(s['script'])}\n")
    if s["handoff"]:
        M.append(f"\n> Handoff: \"{s['handoff']}\"\n")
    if s["asked"]:
        M.append(f"\n*If asked:* {s['asked']}\n")
(root / "SPEAKER_SCRIPT.md").write_text("".join(M))
print(len(slides), "slides,", total, "seconds")
