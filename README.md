# The World in One Image — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ldpapay/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ldpapay/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for the make.fun bounty **news-image-20261127** — "Sum up 27 November's
world news in one image". See the bounty page:
https://make.fun/bounty/news-image-20261127

## What it is

`main.py` (Python 3, standard library only) draws a 1024×1024 newspaper
front page and writes it to `/output/entry.png`. No network, no external
files, no installed packages. Two runs produce byte-identical output
(51,880 bytes, verified locally).

The page names its day in the masthead — **FRIDAY 27 NOVEMBER 2026** — and
states that every story on it was first reported that day. It sums up the
day in eight illustrated stories plus an "Also today" strip:

| Panel | Story |
| --- | --- |
| EU summit, Brussels | Leaders end the summit with no 2028–34 budget deal and no final EUR 45bn Ukraine loan; 24 of 27 back the loan, talks return 17–18 December |
| Gaza | Son of Hamas chief Khalil al-Hayya survives a dawn Israeli strike in Gaza City; Hamas says no one was killed and the truce is at risk |
| Strait of Hormuz | IRGC says a tanker exploded after hitting a mine north of Ghanam Island; a second tanker turned back — claim not independently verified |
| Global hunger | FAO and WFP warn hunger will worsen in 16 hotspots, up from 13, with famine risk in Sudan and South Sudan; El Niño adds new hotspots |
| New Zealand | Final count leaves Luxon's coalition on 65 of 130 seats, one short; the newcomer Opportunity Party, with 7 seats, is kingmaker |
| China | Stocks surge the most in two years — Shanghai +3.7%, CSI 300 +4.2% — after the State Council backs state-backed buyers |
| CPTPP trade | Bloc agrees accession talks with the UAE, Indonesia and the Philippines in Hanoi |
| Black Friday | Amazon workers strike and protest in 20+ countries as shoppers return and storm-hit US homes regain power |
| Also today | US Air Force Cloud One hacked; Spain votes Sunday; Brent about $96.60; Thailand–Myanmar river checks; Australia sanctions |

Every fact was checked against Reuters, AP, WFP/FAO, the New Zealand
Electoral Commission and GOV.UK reporting from 27 November 2026. Claims
are worded as reported ("IRGC says…", "Hamas says…") where the source
itself attributes them, and nothing is invented or hyped. Stories first
reported on 26 November (the Kuwait drone attack, the Cairo tanker fire,
the UK migration figures, the DR Congo Ebola count) were deliberately
left out.

## How the picture is drawn

* A small RGB canvas with rectangle / circle / ellipse / polygon / line
  primitives — every pictogram (EU summit table, Gaza buildings, tanker,
  wheat and bowl, parliament hemicycle, rising chart, globe, shopping
  bag and placard) is drawn from shapes.
* Text from a bitmap font baked into `main.py` as one base64 blob
  (`FONT_B64`): Liberation Sans Bold rasterised once at 28 px, 2 bits per
  pixel, so the program needs no font files at run time. The blob is data;
  the drawing, layout and PNG code around it is the program.
* A deterministic PNG writer (zlib level 9, filter 0, fixed chunk order,
  no timestamps anywhere).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, 51,880 bytes)
```

Run it twice and compare: the two files are byte-identical.

## License

MIT — see `LICENSE`.
