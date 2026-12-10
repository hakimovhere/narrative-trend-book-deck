"""Assemble presentation/index.html from the template, embedded fonts and chart data."""
import re, json, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
tpl = (here / "deck.template.html").read_text()
fonts_src = pathlib.Path(sys.argv[1]).read_text()            # TrustAge final.html: same fonts, embedded
fonts = "\n".join(re.findall(r"@font-face\{[^}]+\}", fonts_src))
growth = (here / "growth.json").read_text()
btc = (here / "btc_live.json").read_text()
out = tpl.replace("/*FONTS*/", fonts).replace("__GROWTH__", growth).replace("__BTCLIVE__", btc)
(here.parent / "index.html").write_text(out)
print("fonts:", fonts.count("@font-face"), "size:", len(out))
