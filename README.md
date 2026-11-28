# Friday 27 November 2026 in One Front Page — 38 stories, 9 regions, 12 scenes, map, UTC timeline, date check

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ldpapay/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ldpapay/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for the make.fun bounty **news-image-20261127** — "Sum up 27 November's
world news in one image". See the bounty page:
https://make.fun/bounty/news-image-20261127

Revision of the first entry (submission 01a21e39-dea6-73c6-9a9f-1c0aab5dafd1,
8 illustrated stories, 51,880 bytes). This revision is far denser: 38
verified stories across 9 regions, 12 illustrated scenes, a pin map, a UTC
timeline, a big-number strip, a region bar, a certainty badge per story,
"WHY IT MATTERS" on every illustrated story, and a DATE CHECK.

## What it is

`main.py` (Python 3, standard library only) draws a 1024×1024 newspaper
front page and writes it to `/output/entry.png`. No network, no external
files, no installed packages. Two runs produce byte-identical output
(83,132 bytes, sha256
`abb129da6368f421ba88f73890267a0a8c535d7c01dda390f4a23cd67eef536a`,
verified locally).

The page names its day in the masthead — **FRIDAY 27 NOVEMBER 2026** — and
states that every story on it was first reported that day. It holds:

| Part | Contents |
| --- | --- |
| Big-number strip | 65/130 NZ seats · +4.2% CSI 300 · $13bn Black Friday online · 500,000+ US homes without power · 2.24°C global temperature · 16 hunger hotspots |
| Region bar | Europe 6 · Middle East 5 · Africa 4 · Asia-Pacific 7 · N. America 8 · Latin America 2 · Oceania 2 · Global 4 = 38 stories |
| Illustrated 01–12 | EU summit no deal; Hamas chief's son survives Gaza strike; tanker hits mine in Hormuz; New Zealand deadlocked 65/130; China stocks surge; Black Friday $13bn online; Amazon strike in 20+ nations; Wall Street rebounds on AI; Thanksgiving storm leaves 500,000+ dark; Brazil rallies on Trabuco; hunger to worsen in 16 hotspots; planet hits 2.24°C above pre-industrial — each with source, label and WHY IT MATTERS |
| Map | World map with 12 numbered pins matching the illustrated stories |
| The day in UTC | 01:46 NZ final count · 02:41 Tokyo CPI 2.9% · 07:50 France recession · 11:49 Niger attack reported · 14:25 Cloud One breach · 18:42 OpenAI sues Apple |
| Also on Friday 13–38 | France recession; Spain inflation 4.1%; Zelensky BBC interview; Russian sabotage +16%; 2 MSF staff killed in Gaza; Gulf condemns Kuwait attack; IDF kills 6 militants; ECCAS summit; WHO Ebola guidance; Niger attack; UN in Ituri; Tokyo inflation; Bogor mine identified; Suu Kyi calls son; India phone sales −22%; CPTPP talks; Australia LNG law; OpenAI countersues Apple; Cloud One breach; Reagan wingtip collision; Mexico DEA protest; Singapore on Nvidia halt; WHO chief in Venezuela; Sensex −989; gold $3,635 and bitcoin $59,700; Forest 3–2 Chelsea and Tidal bans AI music |
| How sure | CONFIRMED = 2+ wires or official record · OFFICIAL = government or institution statement · CLAIM = one source, not verified; sources Reuters, AP, AFP, BBC and others per story |
| Date check | Stories deliberately left out because they are dated 26 November, not 27 November: Kuwait drone attack, Ebola 12,021 cases, ECB chief named, SAP job cuts, Bangkok refinery blast, Argentina money-print ban |

Every fact was checked against reporting dated 27 November 2026 (Reuters,
AP, AFP, BBC, INSEE, INE, WHO, FAO/WFP, NZ Electoral Commission, Adobe
Analytics, Investopedia and others). Claims are worded as reported
("IRGC says…", "Hamas says…", "IDF says…") where the source itself
attributes them, and nothing is invented or hyped. Events first reported
on 26 November were deliberately left out — see DATE CHECK on the page.

## How the picture is drawn

* A small RGB canvas with rectangle / circle / ellipse / polygon / line
  primitives — every pictogram (EU summit table, Gaza buildings, tanker,
  parliament hemicycle, rising chart, shopping bag, protest placards, AI
  chip, storm cloud, banknote, wheat and bowl, thermometer) and the
  schematic world map are drawn from shapes.
* Text from a bitmap font baked into `main.py` as one base64 blob
  (`FONT_B64`): Liberation Sans Bold rasterised at 28 px, 2 bits per
  pixel, by a script run in this session from the system font file, so
  the program needs no font files at run time. The blob is data; the
  drawing, layout and PNG code around it is the program.
* A deterministic PNG writer (zlib level 9, filter 0, fixed chunk order,
  no timestamps anywhere).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, 83,132 bytes)
```

Run it twice and compare: the two files are byte-identical.

## License

MIT — see `LICENSE`.
