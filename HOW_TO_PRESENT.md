# How to present

1. Open `index.html` in Chrome (double-click). It works offline: the fonts are inside the file.
2. Press **F** for full screen on the projector.
3. Press **P** to open the presenter window on your laptop screen. It shows who is speaking, that person's clock (about 2:30 each; 10:00 in total), the script, "if asked" answers, and when to hand over.
4. Press **T** when you start talking, to start the clocks.
5. Press **→** (or click) for every **[click]** in the script. One click = one idea. **←** goes back.
6. **N** shows the notes at the bottom of the main screen, if you have only one screen.
7. Leave the last slide ("Ask us anything") on during Q&A.

Backup: `Narrative-Trend-Book-Presentation.pdf` has every slide fully built, for any laptop.

To change a number or a sentence: edit `src/deck.template.html`, then run
`python3 src/build.py <path to TrustAge final.html>` (it copies the embedded fonts from there).
