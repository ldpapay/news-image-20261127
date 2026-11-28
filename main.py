#!/usr/bin/env python3
"""Friday 27 November 2026 in one front page -- 38 stories, 9 regions.

Entry for make.fun bounty news-image-20261127 (revision of the first
entry, submission 01a21e39-dea6-73c6-9a9f-1c0aab5dafd1).

The program draws a 1024x1024 newspaper front page with Python's
standard library only (no network, no external files, no installed
packages) and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR
outside the grader). Every run produces byte-identical output: fixed
layout, fixed text, fixed colours, zlib level 9, no timestamps.

What the page holds (all first reported on Friday 27 November 2026):
* 12 illustrated stories (01-12): EU summit no deal; Hamas chief's son
  survives a Gaza strike; tanker hits a mine in Hormuz; New Zealand
  deadlocked 65/130; China stocks surge; Black Friday $13bn online;
  Amazon strike in 20+ nations; Wall Street rebounds; Thanksgiving
  storm leaves 500,000+ dark; Brazil rallies; hunger in 16 hotspots;
  planet hits 2.24C above pre-industrial.
* 26 more stories (13-38) in two columns: France recession, Spain
  inflation, Zelensky BBC interview, Russian sabotage, MSF deaths in
  Gaza, Gulf condemnation of the Kuwait attack, ECCAS summit, WHO Ebola
  guidance, Niger attack, Tokyo inflation, Bogor mine, Suu Kyi call,
  India phone sales, CPTPP talks, Australia LNG law, OpenAI v Apple,
  Cloud One breach, Reagan wingtip collision, Mexico DEA protest,
  Singapore on the Nvidia halt, WHO in Venezuela, India stocks, gold
  and bitcoin, Forest v Chelsea and Tidal's AI-music ban.
* Big-number strip (6 figures), region bar (9 regions, 38 stories),
  world map with 12 numbered pins, a UTC timeline (6 events), a HOW
  SURE legend (CONFIRMED / OFFICIAL / CLAIM + source per story) and a
  DATE CHECK naming big stories deliberately left out because they are
  dated 26 November, not 27 November.

How the picture is drawn
-------------------------
* A small RGB canvas with rectangle / circle / ellipse / polygon /
  line primitives; every pictogram is drawn from shapes.
* Text from a bitmap font baked into this file as one base64 blob
  (FONT_B64): Liberation Sans Bold rasterised at 28 px, 2 bits per
  pixel, by a script run in this session from the system font file,
  so the program needs no font files at run time. The blob is data;
  the drawing, layout and PNG code around it is the program.
* A deterministic PNG writer (zlib level 9, filter 0, fixed chunk
  order, no timestamps anywhere).
"""

import base64
import json
import math
import os
import struct
import zlib
from pathlib import Path

# ---------------------------------------------------------------- font data
# One base64 blob: {"size": 28, "glyphs": [{"c", "w", "h", "top", "adv",
# "px" (base64 of 2-bit-packed pixels)}]}. The program only decodes it.
FONT_B64 = "eyJzaXplIjogMjgsICJnbHlwaHMiOiBbeyJjIjogIiAiLCAidyI6IDAsICJoIjogMCwgInRvcCI6IDAsICJhZHYiOiA4LCAicHgiOiAiIn0sIHsiYyI6ICIhIiwgInciOiA1LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogOSwgInB4IjogImY1L24rUDQvajlQMC9UOVAwL1Q5UHdBQUFmNS9uK2Y0In0sIHsiYyI6ICJcIiIsICJ3IjogMTEsICJoIjogNywgInRvcCI6IC0xOSwgImFkdiI6IDEzLCAicHgiOiAiUDRmMC9SL1Q5RDlQMFB3L1EvRDlEOFB3UHdBPSJ9LCB7ImMiOiAiIyIsICJ3IjogMTYsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNiwgInB4IjogIkFDNEE4QUE5QWVBQVBBTFFBRHdEd0FCNEE4QS8vLy84UC8vLy9BRHdEMEFCOEE4QUFlQVBBQUxRSHdBRDBDNEF2Ly8vOUwvLy8vUUxnRHdBQzBCNEFBOEF1QUFQQVBRQUhnRHdBQT09In0sIHsiYyI6ICIkIiwgInciOiAxNiwgImgiOiAyNCwgInRvcCI6IC0yMSwgImFkdiI6IDE2LCAicHgiOiAiQUFKQUFBQURnQUFBdi8wQUMvLy93Qi83Ly9BL3c0djBQNE9ENUQrRGdBQS8wNEFBSC8rQUFBdi8vZ0FCLy8vUUFCdi85QUFEbS93QUE0TDhLd09CL0g5RGd2dy8wNGY4SC8vLzlBdi8vOUFBdi9rQUFBT0FBQUFEZ0FBQUFRQUEifSwgeyJjIjogIiUiLCAidyI6IDI1LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMjUsICJweCI6ICJBdjRBQUQ4QUEvL3dBQzhBQXZpL0FCK0FBUHdQd0EvQUFENEM5QXZBQUIrQXZRZmdBQWZnTDBQd0FBRDRDOUx3djRBL0EvSDUvL3dMNHZqOC9TK0EvL3k4UGdQd0MvaCtINEQ4QUFBL0I5QS9BQUF2QWZRUHdBQWZnSDREOEFBUHdBK0EvQUFMd0FQMHZRQUg0QUIvL3dBRDhBQUMvZ0E9In0sIHsiYyI6ICImIiwgInciOiAxOSwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIwLCAicHgiOiAiQUF2K0FBQUEvLzhBQUEvMS9nQUFQd0Q4QUFEOEEvQUFBL0EvZ0FBUDYvZ0FBQi8vZ0FBQi8rQUFBQy8vQURnQy8vNEIrQi9oL0EvUXZ3TDhmd0w0QS8vMEMvQUQvOEFmNEF2K0FELzYvLy8wUC8vNi85QWIvZ0MvQUE9PSJ9LCB7ImMiOiAiJyIsICJ3IjogNSwgImgiOiA3LCAidG9wIjogLTE5LCAiYWR2IjogNywgInB4IjogImZ4L0g4ZngvRDhQdyJ9LCB7ImMiOiAiKCIsICJ3IjogOSwgImgiOiAyNiwgInRvcCI6IC0yMCwgImFkdiI6IDksICJweCI6ICJBUDhBdjBBL3dDL0FEL0FIOUFMOEFQOEFQNEFmMEFmMEF2MEF2d0F2d0F2MEFmMEFmMEFQNEFQOEFMOEFIOUFEL0FDL1FBL3dBdjBBUDhBPSJ9LCB7ImMiOiAiKSIsICJ3IjogOCwgImgiOiAyNiwgInRvcCI6IC0yMCwgImFkdiI6IDksICJweCI6ICJ2d0Evd0IvUUQvQUg5QVA0QS93Qy9RSCtBUDRBL3dEL0FQOEEvd0QvQVA4QS9nSDlBdjBEL0FQNEIvUVA4Qi9RUDhDL0FBPT0ifSwgeyJjIjogIioiLCAidyI6IDExLCAiaCI6IDEwLCAidG9wIjogLTE5LCAiYWR2IjogMTEsICJweCI6ICJBUHdBQS9BQ0Q4SWZ2NzIvLy9nZi9RQi85QWZ6OEM5SDRCZ0pBQT09In0sIHsiYyI6ICIrIiwgInciOiAxNSwgImgiOiAxNSwgInRvcCI6IC0xNywgImFkdiI6IDE2LCAicHgiOiAiQUFwQUFBQitBQUFCK0FBQUIrQUFBQitBQUFCK0FBLy8vLzgvLy8vOC8vLy84QUIrQUFBQitBQUFCK0FBQUIrQUFBQitBQUFBcEFBQSJ9LCB7ImMiOiAiLCIsICJ3IjogNSwgImgiOiA4LCAidG9wIjogLTQsICJhZHYiOiA4LCAicHgiOiAiUDgvei9QOEh3dUQwdkE9PSJ9LCB7ImMiOiAiLSIsICJ3IjogOCwgImgiOiA0LCAidG9wIjogLTksICJhZHYiOiA5LCAicHgiOiAiLy96Ly9QLzhWVlE9In0sIHsiYyI6ICIuIiwgInciOiA1LCAiaCI6IDQsICJ0b3AiOiAtNCwgImFkdiI6IDgsICJweCI6ICJQOC96L1A4PSJ9LCB7ImMiOiAiLyIsICJ3IjogOCwgImgiOiAyMSwgInRvcCI6IC0yMCwgImFkdiI6IDgsICJweCI6ICJBUDBBL0FEOEFmd0MrQVAwQS9RRDhBZndDK0FMNEEvUUQ4QWZ3Qi9BTDRBL1FEOEFQd0IvQUw0QSJ9LCB7ImMiOiAiMCIsICJ3IjogMTQsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNiwgInB4IjogIkFML1FBTC8vd0IvLy93UDlDL1IvZ0QvTDhBTDh2d0F2ei9BQi9mOEFIOS93QWYzL0FCL2Y4QUw5dndBdngvUUQvRCtBUDRQOUMvUWYvLzhBZi8vQUFML1FBQT09In0sIHsiYyI6ICIxIiwgInciOiAxNCwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDE2LCAicHgiOiAiQUQvUUFDLzlBQi8vMEFQKy9RQTlIOUFDQWYwQUFCL1FBQUg5QUFBZjBBQUIvUUFBSDlBQUFmMEFBQi9RQUFIOUFBQWYwQUFCL1FBLy8vL2ovLy8vUC8vLzhBPT0ifSwgeyJjIjogIjIiLCAidyI6IDE1LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTYsICJweCI6ICJBRy80QUEvLy9nQy8vLzBIL1F2OEw5QVA4TDhBUDhBQUFQOEFBQXY0QUFDL3dBQUwvUUFBLzlBQUQvd0FBUCtBQUEvNEFBRC9RQUFML0FBQVAvLy85UC8vLzlQLy8vOUEifSwgeyJjIjogIjMiLCAidyI6IDE1LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTYsICJweCI6ICJBRy80QUEvLy9nRC8vLzBIL1EvOFA4QVA4TDhBUDhBQUFQOEFBQi8wQUIvL1FBQi80QUFCLy93QUFCdjhBQUFMOUw0QUgrUDhBTDlQL1F2OUQvLy84Qi8vL3dBSC81QUEifSwgeyJjIjogIjQiLCAidyI6IDE2LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTYsICJweCI6ICJBQUQvd0FBQi84QUFBLy9BQUEvL3dBQXZ2OEFBUHovQUFQMC93QUw0UDhBRDhEL0FEOUEvd0MrQVA4Qi9BRC9Bdi8vLy9iLy8vLzEvLy8vOUFBQS93QUFBUDhBQUFEL0FBQUEvd0E9PSJ9LCB7ImMiOiAiNSIsICJ3IjogMTUsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNiwgInB4IjogIkQvLy80RC8vLzRELy8vNEQrQUFBRDlBQUFIOUFBQUg5djlBSC8vL3dILy8vNEwvUXY5QlVBTCtBQUFIK0FBQUQvTDhBSCtQOUFMOUwvUXY4RC8vLzBBLy8vUUFHLzRBQSJ9LCB7ImMiOiAiNiIsICJ3IjogMTQsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNiwgInB4IjogIkFIL2dBRC8vMEEvLy93TCtDL2cvZ0Q2SDlBQUF2d0FBRC9IL1FQKy8vdy8vLy9qL3dIL1A5QUw5L3dBZjYvQUIvbitBTDlQOUIvd2YvLytBZi8vZ0FML2tBQT09In0sIHsiYyI6ICI3IiwgInciOiAxNCwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDE2LCAicHgiOiAiLy8vLzMvLy8vZi8vLzlBQUF2d0FBRDlBQUEvd0FBSDhBQUEvZ0FBTDhBQUIvUUFBUDhBQUIvZ0FBTDhBQUEvd0FBSCtBQUF2MEFBRC9BQUFQOEFBQS93QUFBPT0ifSwgeyJjIjogIjgiLCAidyI6IDE1LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTYsICJweCI6ICJBSC81QUEvLy9nRC83LzRIL0FmOEw5QVA4TDlBUDhIOUFQOEQvUXYwQS8vL1FBTC85QUMvNy8wTCtBUDhQOEFIK1A4QUgrUDhBSCtQK0FQOUgvNy84Qi8vL3dBTC81QUEifSwgeyJjIjogIjkiLCAidyI6IDE1LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTYsICJweCI6ICJBRy8wQUEvLy9BRC8vL3dML1EvNFA4QVA4UDhBTDhQOEFMOVA4QVA5TC9BdjlELy8vK0IvLzc5QUwrSDlBQUFIOEFBQVA4RzhBUDRIL0IvMEQvLy9nQS8vK0FBTC9rQUEifSwgeyJjIjogIjoiLCAidyI6IDUsICJoIjogMTUsICJ0b3AiOiAtMTUsICJhZHYiOiA5LCAicHgiOiAiZjUvbitmNEFBQUFBQUFBQUFBSCtmNS9uK0E9PSJ9LCB7ImMiOiAiOyIsICJ3IjogNSwgImgiOiAxOSwgInRvcCI6IC0xNSwgImFkdiI6IDksICJweCI6ICJmNS9uK2Y0QUFBQUFBQUFBQUFIK2Y1L24rQzRQUjhQUSJ9LCB7ImMiOiAiPCIsICJ3IjogMTUsICJoIjogMTUsICJ0b3AiOiAtMTcsICJhZHYiOiAxNiwgInB4IjogIkFBQUFZQUFBTDhBQUgvOEFHLy8wQy8vNEF2LzVBQS85QUFBL1FBQUEvOUFBQXYvNUFBQy8vNEFBRy8vMEFBSC84QUFBTDhBQUFBWUEifSwgeyJjIjogIj0iLCAidyI6IDE1LCAiaCI6IDEwLCAidG9wIjogLTE0LCAiYWR2IjogMTYsICJweCI6ICIvLy8vOC8vLy84Ly8vLzhBQUFBQUFBQUFBQUFBQUFBQUFBQS8vLy84Ly8vLzgvLy8vOEE9In0sIHsiYyI6ICI+IiwgInciOiAxNSwgImgiOiAxNSwgInRvcCI6IC0xNywgImFkdiI6IDE2LCAicHgiOiAia0FBQUEva0FBQS8vZ0FBTC8vUUFBZi8rUUFBdi84QUFCdjhBQUFEOEFBQnY4QUF2LzhBZi8rUUwvL1FBLy9nQUEva0FBQW9BQUFBQSJ9LCB7ImMiOiAiPyIsICJ3IjogMTUsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNywgInB4IjogIkFILzRBQi8vL2dILy8vNFAvUXY4ZjhBTDl2MEFIOUFBQUw5QUFBZjhBQUMvd0FBUCtBQUEvMEFBQy9RQUFEL0FBQUFBQUFBQUFBQUFEL0FBQUQvQUFBRC9BQUFEL0FBQSJ9LCB7ImMiOiAiQCIsICJ3IjogMjUsICJoIjogMjMsICJ0b3AiOiAtMTksICJhZHYiOiAyNywgInB4IjogIkFBQWIvK1FBQUFDLy8vL1FBQUgrUUFMK0FBSDRBQUFINEFIMEFBQUFmUUQwQWY0UFM4RDRBLy8zd1BCOEEvQWY4QzB1QXZBQitBZVBRUEFBUFFIandId0FId0I1OEM0QUI4QXRmQStBQStBUEh3UGdBZlFIeDhDOEFQMEQwUEFmUWZ0RDhENEMvL0gvOEFmQUwrQXYwQUQ4QUFBQUFBQVAwQUFBSEFBQS8wQUYvMEFBQy8vLy9nQUFBQnYvcEFBQSJ9LCB7ImMiOiAiQSIsICJ3IjogMjAsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAyMCwgInB4IjogIkFBSC9nQUFBQS8vQUFBQUQvOUFBQUF2NzhBQUFEK2Z3QUFBZjAvZ0FBQy9DL0FBQVA0SDhBQUIvQVA0QUFQOEF2d0FBL2dCL1FBTC8vLytBQS8vLy84QUgvLy8vMEF2MEFBL3dEL0FBQy9BZjRBQUgrQy9BQUFQOFA4QUFBdjA9In0sIHsiYyI6ICJCIiwgInciOiAxOCwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIwLCAicHgiOiAiUC8vL2tBUC8vLy9RUC8vLy93UDhBQi80UDhBQWY4UDhBQWY4UDhBQWY0UDhBQi93UC8vLy9BUC8vLzlBUC8vLy8wUDhBQWY5UDhBQUgvUDhBQUQvUDhBQUgvUDhBQWYrUC8vLy84UC8vLy93UC8vLzVBQT0ifSwgeyJjIjogIkMiLCAidyI6IDE5LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMjAsICJweCI6ICJBQnYva0FBSC8vLzBBSC8vLy9nSC81Ri85RC93QUIvdy93QUFMa3Y0QUFBQUw5QUFBQUQvUUFBQUEvd0FBQUFQOUFBQUFDL1FBQUFBZjRBQUFBRC9BQUFkQXY4QUFmOEQvNUJ2K0FmLy8vL0FBLy8vK0FBQXYva0FBQT09In0sIHsiYyI6ICJEIiwgInciOiAxOSwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIwLCAicHgiOiAiUC8vK0FBRC8vLy9BQS8vLy85QVA4QWIvMEQvQUFQL0Evd0FBLzBQOEFBTCtEL0FBQS93L3dBQVA4UDhBQUQvRC9BQUEvdy93QUFmOFA4QUFMK0QvQUFEL1Evd0FEL3dQOEFML3dELy8vLzBBLy8vL3dBUC8vK1FBQUE9PSJ9LCB7ImMiOiAiRSIsICJ3IjogMTcsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxOSwgInB4IjogIlAvLy8vdy8vLy8vRC8vLy84UDhBQUFBL3dBQUFEL0FBQUFQOEFBQUEvd0FBQUQvLy8vd1AvLy8vQS8vLy84RC9BQUFBUDhBQUFBL3dBQUFEL0FBQUFQOEFBQUEvLy8vL2ovLy8vK1AvLy8vNCJ9LCB7ImMiOiAiRiIsICJ3IjogMTYsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNywgInB4IjogIlAvLy8vRC8vLy93Ly8vLzhQOEFBQUQvQUFBQS93QUFBUDhBQUFEL0FBQUEvLy8vOFAvLy8vRC8vLy93L3dBQUFQOEFBQUQvQUFBQS93QUFBUDhBQUFEL0FBQUEvd0FBQVA4QUFBQT09In0sIHsiYyI6ICJHIiwgInciOiAyMCwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIyLCAicHgiOiAiQUF2LzVBQUEvLy8vQUFmLy8vL0FELzVCdi9BLzhBQWY5RC9BQUFlQWY0QUFBQUMvUUFBQUFQOUFBQUFBL3dBSC8vei9RQWYvL0w5QUIvLzhmNEFBQXZ3L3dBQUMvQy93QUFQOEQvNUJiL3dILy8vLzhBRC8vLzlBQUF2LzVBQT0ifSwgeyJjIjogIkgiLCAidyI6IDE4LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMjAsICJweCI6ICJQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQLy8vLzlQLy8vLzlQLy8vLzlQOVZWZjlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlQOEFBTDlBPSJ9LCB7ImMiOiAiSSIsICJ3IjogNSwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDgsICJweCI6ICJQOC96L1A4L3ovUDgvei9QOC96L1A4L3ovUDgvei9QOCJ9LCB7ImMiOiAiSiIsICJ3IjogMTQsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNiwgInB4IjogIkFBLy80QUQvL2dBUC8rQUFBZjRBQUIvZ0FBSCtBQUFmNEFBQi9nQUFIK0FBQWY0QUFCL2dBQUgrQUFBZjRyZ0Ivbi9BTDlQL1Mvd2YvLytBdi8vZ0FiL2tBQT09In0sIHsiYyI6ICJLIiwgInciOiAxOSwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIwLCAicHgiOiAiUDhBQVArRC9BQVArQS93QVArQVA4QVArQUQvQVArQUEvd1ArQUFQOFArQUFEL1ArQUFBLy8vUUFBUC8vOUFBRC8rL3dBQS80TC9BQVA4QS80QUQvQUQvZ0Evd0FmOUFQOEFDL3dEL0FBUC9BL3dBQS80UDhBQUQvZ0E9PSJ9LCB7ImMiOiAiTCIsICJ3IjogMTYsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNywgInB4IjogIlA4QUFBRC9BQUFBL3dBQUFQOEFBQUQvQUFBQS93QUFBUDhBQUFEL0FBQUEvd0FBQVA4QUFBRC9BQUFBL3dBQUFQOEFBQUQvQUFBQS93QUFBUDhBQUFELy8vLzAvLy8vOVAvLy8vUT09In0sIHsiYyI6ICJNIiwgInciOiAyMSwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIzLCAicHgiOiAiUC9RQUEvOVAvd0FCLzlQL3dBQy85UC8wQUQvOVA3NEFINzlQMzhBTDM5UDM5QVAzOVAyK0FmejlQMC9Bdmo5UDAvUS9EOVAwdmcvRDlQMFB5K0Q5UDBQejhEOVAwTDc4RDlQMEQvNEQ5UDBEL3dEOVAwQy93RDlQMEIvZ0Q5UDBBL1FEOUE9PSJ9LCB7ImMiOiAiTiIsICJ3IjogMTgsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAyMCwgInB4IjogIlAvQUFIOVAvUUFIOVAvd0FIOVAvNEFIOVAvOEFIOVAzK0FIOVAyL0FIOVAwL3dIOVAwZjBIOVAwUDhIOVAwSCtIOVAwQy9EOVAwQS9qOVAwQXYzOVAwQVAvOVAwQUgvOVAwQUQvOVAwQUIvOVAwQUF2OUE9In0sIHsiYyI6ICJPIiwgInciOiAyMCwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIyLCAicHgiOiAiQUF2L2tBQUEvLy8rQUFmLy8vL0FELzVCdi9BdjhBQWY5RC9BQUF2OGY0QUFBL3kvUUFBQy9mOUFBQUwrL3dBQUF2Ny9RQUFDL3I5QUFBTDlmOEFBQS93LzBBQUwvQy93QUIvMEQvNUJ2K0FELy8vL3dBQy8vLzRBQUF2L2tBQT0ifSwgeyJjIjogIlAiLCAidyI6IDE3LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTksICJweCI6ICJQLy8va0EvLy8vNEQvLy8vNFA4QUcvMC93QUMvai9BQUgrUDhBQWY0L3dBRC9UL0FCLzhQLy8vL2cvLy8vNEQvLy80QVA4QUFBQS93QUFBRC9BQUFBUDhBQUFBL3dBQUFEL0FBQUFQOEFBQUEifSwgeyJjIjogIlEiLCAidyI6IDIwLCAiaCI6IDI0LCAidG9wIjogLTE5LCAiYWR2IjogMjIsICJweCI6ICJBQXYva0FBQS8vLytBQWYvLy8vQUQvNUIvL0F2OEFBZjlEL0FBQXY4ZjRBQUEveS9RQUFDL2Y5QUFBTCsvd0FBQXY3L1FBQUMvcjlBQUFMOWY0QUFBL3cvd0FBSC9DL3dBQi80RC8wQXYvQUgvLy8vd0FELy8vOEFBQnYvNUFBQUFIK0FBQUFBUCtBQUFBQWYvK0FBQUF2LzRBQUFBYi9RIn0sIHsiYyI6ICJSIiwgInciOiAxOSwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIwLCAicHgiOiAiUC8vLzVBRC8vLy80QS8vLy8vZ1A4QUJ2OUQvQUFEL2cvd0FBZjRQOEFBSCtEL0FBRC9RL3dBSC93UC8vLy8wRC8vLy93QS8vLy9nQVA4QVA5QUQvQUIvd0Evd0FQK0FQOEFBLzBEL0FBSC9BL3dBQS80UDhBQUQvUUE9PSJ9LCB7ImMiOiAiUyIsICJ3IjogMTgsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxOSwgInB4IjogIkFCdi9rQUF2Ly8vUUIvLy8vMEQvUUEvOEQvQUFQb0gvQUFBQUQvZ0FBQUMvK1FBQUEvLy80QUFILy8vZ0FBRy8vNEFBQUIvOEFBQUFMOUFBQUFIK0s4QUFMOVAvUUF2OEQvLy8vNEEvLy8vZ0FHLy9rQUE9In0sIHsiYyI6ICJUIiwgInciOiAxNywgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDE3LCAicHgiOiAidi8vLy8rLy8vLy83Ly8vLy9BQXY0QUFBQi9nQUFBSCtBQUFBZjRBQUFCL2dBQUFIK0FBQUFmNEFBQUIvZ0FBQUgrQUFBQWY0QUFBQi9nQUFBSCtBQUFBZjRBQUFCL2dBQUFIK0FBQUFmNEFBIn0sIHsiYyI6ICJVIiwgInciOiAxOCwgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDIwLCAicHgiOiAiZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjRBQUwrZjhBQUw5UDhBQVA5UCtBQXY4SC8wSC8wQy8vLy9nQXYvLytBQUMvK1FBQT0ifSwgeyJjIjogIlYiLCAidyI6IDE5LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTksICJweCI6ICJ2NEFBRC9YL0FBQS93L3dBQXY0TCtBQVA4QS93QUQvQVA4QUIvUUIvZ0Evd0FQOEFQNEFDL0FIOUFBZjBEL0FBRC9BL2dBQXZ3ZndBQUQ5TDhBQUEvejlBQUFIOS9BQUFBLy9nQUFBTC8wQUFBQi84QUFBQVArQUFBQT09In0sIHsiYyI6ICJXIiwgInciOiAyNywgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDI2LCAicHgiOiAiL3dBRC9nQVA5djBBSC93QVA4ZjRBTC93QVA0UDhBUC8wQWYwUDhBUC80QXZ3TDlBZjM4QS93SCtBdm44QS9nRC9BL2o5Qi9RRC9BL1QrQy9BQi9RL0MvRC9BQS9oL0IvRCtBQS9pK0EvVDlBQXZ6OUEvWDhBQWYzOEF2cjhBQVA3OEFmLzRBQVAvNEFQLzBBQUwvMEFQL3dBQUgvd0FML3dBQUQvd0FIL2dBQSJ9LCB7ImMiOiAiWCIsICJ3IjogMTksICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxOSwgInB4IjogIlA5QUFMK0Evd0FIL0FIK0FEL1FBLzBDL2dBRC9BL3dBQWY0LzBBQUQvdjRBQUFQLzhBQUFCLzlBQUFBZi9RQUFBUC84QUFBTC8vZ0FBSCtQOUFBRC9CL3dBQy9RTCtBQi93QS93QS93QUgvQXYwQUEvMGY4QUFEL0FBPT0ifSwgeyJjIjogIlkiLCAidyI6IDE5LCAiaCI6IDE5LCAidG9wIjogLTE5LCAiYWR2IjogMTksICJweCI6ICJQOEFBSC9DL2dBRC9RUDhBQi9nQi9nQS93QUw5QXYwQUEvd1A4QUFIOVA4QUFBLzMrQUFBRC8vQUFBQXYvUUFBQUQvZ0FBQUF2MEFBQUFMOUFBQUFDL1FBQUFBdjBBQUFBTDlBQUFBQy9RQUFBQXYwQUFBQUw5QUFBQT09In0sIHsiYyI6ICJaIiwgInciOiAxNywgImgiOiAxOSwgInRvcCI6IC0xOSwgImFkdiI6IDE3LCAicHgiOiAiRC8vLy9nUC8vLytBLy8vLzRBQUFIL0FBQUEvMEFBQUwrQUFBQi93QUFBZjhBQUFEL0FBQUEvMEFBQUwrQUFBQi93QUFBZjhBQUFEL0FBQUEvMEFBQUwrQUFBQS8vLy8vVC8vLy85UC8vLy8wIn0sIHsiYyI6ICJbIiwgInciOiA4LCAiaCI6IDI2LCAidG9wIjogLTIwLCAiYWR2IjogOSwgInB4IjogImYvOS8vMytxZndCL0FIOEFmd0IvQUg4QWZ3Qi9BSDhBZndCL0FIOEFmd0IvQUg4QWZ3Qi9BSDhBZndCL0FIK3FmLzkvL3c9PSJ9LCB7ImMiOiAiXFwiLCAidyI6IDgsICJoIjogMjEsICJ0b3AiOiAtMjAsICJhZHYiOiA4LCAicHgiOiAidmdCL0FIOEFQd0EvUUMrQUw4QWZ3QS9BRDlBUDRBdmdCL0FEOEFQMEEvUUMrQUg4QWZ3QS9BRDkifSwgeyJjIjogIl0iLCAidyI6IDgsICJoIjogMjYsICJ0b3AiOiAtMjAsICJhZHYiOiA5LCAicHgiOiAidi8rLy8yci9BUDhBL3dEL0FQOEEvd0QvQVA4QS93RC9BUDhBL3dEL0FQOEEvd0QvQVA4QS93RC9BUDhBLzJyL3YvKy8vdz09In0sIHsiYyI6ICJeIiwgInciOiAxNiwgImgiOiAxMiwgInRvcCI6IC0xOSwgImFkdiI6IDE2LCAicHgiOiAiQUIvNEFBQXYvQUFBUDcwQUFMMC9BQUQ4TDBBQitCL0FBL0FQMEFmZ0IrQVAwQVB3SDhBQytDOUFBUHcvQUFDKyJ9LCB7ImMiOiAiXyIsICJ3IjogMTcsICJoIjogMiwgInRvcCI6IDIsICJhZHYiOiAxNiwgInB4IjogImYvLy8vOEFBQUFBQSJ9LCB7ImMiOiAiYCIsICJ3IjogOCwgImgiOiA0LCAidG9wIjogLTIwLCAiYWR2IjogOSwgInB4IjogIlA4QUw4QUg4QUQ0PSJ9LCB7ImMiOiAiYSIsICJ3IjogMTYsICJoIjogMTUsICJ0b3AiOiAtMTUsICJhZHYiOiAxNiwgInB4IjogIkFHLzRBQVAvLzBBUC9yL0FIL0F2MEFXUUQrQUFBQS9nQWIvLzRBLy8vK0F2NUEvZ1A4QWY0RC9BTCtBL3dIL3dQL3Y3K1IvL3gvOEMvZ0g5In0sIHsiYyI6ICJiIiwgInciOiAxNSwgImgiOiAyMCwgInRvcCI6IC0yMCwgImFkdiI6IDE3LCAicHgiOiAiUDhBQUFQOEFBQVA4QUFBUDhBQUFQOEFBQVA4TCtBUDkvL3dQLzYvOFAvQVA5UDlBSCtQOEFEL1A4QUQvUDhBRC9QOEFEL1A4QUQvUDlBTCtQL0FQOVAvNi84UDUvL3dQNEwrQSJ9LCB7ImMiOiAiYyIsICJ3IjogMTQsICJoIjogMTUsICJ0b3AiOiAtMTUsICJhZHYiOiAxNiwgInB4IjogIkFML2tBSC8vNEIvNi80UDhBL3gvZ0IvYjlBQUEvd0FBRC9BQUFQOEFBQXYwQUFCL2dCL2ovQVA5SC9yL2dMLy80QUMvNUFBPSJ9LCB7ImMiOiAiZCIsICJ3IjogMTUsICJoIjogMjAsICJ0b3AiOiAtMjAsICJhZHYiOiAxNywgInB4IjogIkFBQUw4QUFBTDhBQUFMOEFBQUw4QUFBTDhBZjVMOEQvL3I4TC9yLzhQOEF2OGY0QVA4djBBUDgvd0FMOC93QUw4L3dBTDh2MEFQOHY0QVA4UDhBLzhML3IvOEQvL2I4QXY1TDgifSwgeyJjIjogImUiLCAidyI6IDE0LCAiaCI6IDE1LCAidG9wIjogLTE1LCAiYWR2IjogMTYsICJweCI6ICJBTC9nQUwvLzBDLzYvd1A4QS9pL1FCL0w4QUQ5Ly8vLzMvLy8vditWVlV2d0FBQi9RQUFEL0FMOEwvci9nTC8vNEFDLzVBQT0ifSwgeyJjIjogImYiLCAidyI6IDEwLCAiaCI6IDIwLCAidG9wIjogLTIwLCAiYWR2IjogOSwgInB4IjogIkFML1FQLzBEL3BCL2dBZjBDLy85di8vV3YrZ0g5QUIvUUFmMEFIOUFCL1FBZjBBSDlBQi9RQWYwQUg5QUIvUUFmMEE9In0sIHsiYyI6ICJnIiwgInciOiAxNSwgImgiOiAyMSwgInRvcCI6IC0xNSwgImFkdiI6IDE3LCAicHgiOiAiQXY5SDhELy9yOEwvNy84UDlBLzh2NEFQOHYwQVA4L3dBTDgvd0FMOC93QUw4djBBUDh2NEFQOFA5QS84UC83LzhELy9iOEF2NUw4QUFBUDhBVUFQOFA4QXY0TC9yL3dDLy8vQUFiL2tBQT09In0sIHsiYyI6ICJoIiwgInciOiAxNSwgImgiOiAyMCwgInRvcCI6IC0yMCwgImFkdiI6IDE3LCAicHgiOiAiUDhBQUFQOEFBQVA4QUFBUDhBQUFQOEFBQVA4TCtBUDgvL3dQNy8vOFAvUXY4UDlBUDlQOEFMOVA4QUg5UDhBSDlQOEFIOVA4QUg5UDhBSDlQOEFIOVA4QUg5UDhBSDlQOEFIOSJ9LCB7ImMiOiAiaSIsICJ3IjogNSwgImgiOiAyMCwgInRvcCI6IC0yMCwgImFkdiI6IDgsICJweCI6ICJQOC96K0FBQUQvUDgvei9QOC96L1A4L3ovUDgvei9QOC93PT0ifSwgeyJjIjogImoiLCAidyI6IDcsICJoIjogMjYsICJ0b3AiOiAtMjAsICJhZHYiOiA4LCAicHgiOiAiQS93UDhEK0FBQUFBRC9BL3dQOEQvQS93UDhEL0Evd1A4RC9BL3dQOEQvQS93UDhEL0Evd2Y1LytmL0grQUE9PSJ9LCB7ImMiOiAiayIsICJ3IjogMTUsICJoIjogMjAsICJ0b3AiOiAtMjAsICJhZHYiOiAxNiwgInB4IjogIlA4QUFBUDhBQUFQOEFBQVA4QUFBUDhBQUFQOEFmNFA4QS93UDhEL0FQOFA4QVA4dndBUCsvUUFQLy9RQVAvL3dBUC92NEFQOFA4QVA4RC9BUDhDL1FQOEEvd1A4QWY0UDhBUDkifSwgeyJjIjogImwiLCAidyI6IDUsICJoIjogMjAsICJ0b3AiOiAtMjAsICJhZHYiOiA4LCAicHgiOiAiUDgvei9QOC96L1A4L3ovUDgvei9QOC96L1A4L3ovUDgvdz09In0sIHsiYyI6ICJtIiwgInciOiAyMywgImgiOiAxNSwgInRvcCI6IC0xNSwgImFkdiI6IDI1LCAicHgiOiAiUDRMOUFmNEEvai85TC84RCsvLzkvLzRQL0IvK0Mvdy8wQy93RC9EL0FIK0FQOFA4QWY0QXZ3L3dCL1FDL0QvQUg5QUw4UDhBZjBBdncvd0IvUUMvRC9BSDlBTDhQOEFmMEF2dy93Qi9RQy9EL0FIOUFMOEEifSwgeyJjIjogIm4iLCAidyI6IDE1LCAiaCI6IDE1LCAidG9wIjogLTE1LCAiYWR2IjogMTcsICJweCI6ICJQNEwrQVA0Ly93UDcvLzhQL1F2OFA5QVA5UDhBTDlQOEFIOVA4QUg5UDhBSDlQOEFIOVA4QUg5UDhBSDlQOEFIOVA4QUg5UDhBSDlBIn0sIHsiYyI6ICJvIiwgInciOiAxNSwgImgiOiAxNSwgInRvcCI6IC0xNSwgImFkdiI6IDE3LCAicHgiOiAiQUgvNEFCLy8vZ0gvNy80UDlBUDhmNEFMK3YwQUQvL3dBRC8vd0FELy93QUQvdjBBRC9mNEFMK1A5QWY4SC83LzBCLy8vUUFMLzRBQSJ9LCB7ImMiOiAicCIsICJ3IjogMTUsICJoIjogMjEsICJ0b3AiOiAtMTUsICJhZHYiOiAxNywgInB4IjogIlA0TCtBUDUvL3dQLzcvOFAvQVA5UDlBTCtQOEFEL1A4QUQvUDhBRC9QOEFEL1A4QUQvUDlBTCtQL0FQOVAvNi84UDkvL3dQOEwrQVA4QUFBUDhBQUFQOEFBQVA4QUFBUDhBQUFQOEFBQUE9PSJ9LCB7ImMiOiAicSIsICJ3IjogMTUsICJoIjogMjEsICJ0b3AiOiAtMTUsICJhZHYiOiAxNywgInB4IjogIkFmOUw4RC8vcjhMLzcvOFA5QS84ZjRBUDh2MEFQOC93QUw4L3dBTDgvd0FMOHYwQVA4djRBUDhQOEEvOEwvci84RC8vYjhBdjVMOEFBQUw4QUFBTDhBQUFMOEFBQUw4QUFBTDhBQUFMOEE9PSJ9LCB7ImMiOiAiciIsICJ3IjogMTAsICJoIjogMTUsICJ0b3AiOiAtMTUsICJhZHYiOiAxMSwgInB4IjogIlA0ZlQrZjAvdjlQL2xEL2dBL3dBUDhBRC9BQS93QVA4QUQvQUEvd0FQOEFEL0FBL3dBQT0ifSwgeyJjIjogInMiLCAidyI6IDE0LCAiaCI6IDE1LCAidG9wIjogLTE1LCAiYWR2IjogMTYsICJweCI6ICJBZi9rQVAvLzREL3EvNGYwQXZoL1FBQUQva0FBUC8va0FMLy84QUJ2LzhBQUIvMEFBQS9hNEFIOXYrcS93di8vOEFiLzVBQT0ifSwgeyJjIjogInQiLCAidyI6IDksICJoIjogMTgsICJ0b3AiOiAtMTgsICJhZHYiOiA5LCAicHgiOiAiQXZBQS9BQi9Bdi8vdi8vYi9wRC9BRC9BRC9BRC9BRC9BRC9BRC9BRC9BQy9RQy82QS8vQWYrQT0ifSwgeyJjIjogInUiLCAidyI6IDE1LCAiaCI6IDE1LCAidG9wIjogLTE1LCAiYWR2IjogMTcsICJweCI6ICJmNEFMOGY0QUw4ZjRBTDhmNEFMOGY0QUw4ZjRBTDhmNEFMOGY0QUw4ZjRBUDhmNEFQOFA4QWY4UCtBLzhMLy83OEQvL1g4QXY0SDhBIn0sIHsiYyI6ICJ2IiwgInciOiAxNiwgImgiOiAxNSwgInRvcCI6IC0xNSwgImFkdiI6IDE2LCAicHgiOiAidjBBQy9YK0FBL3cvd0FmNEw4QUw4Qi9nRC9BUDhCL1FDL0F2d0FQMFA0QUQvSDlBQXZ5L0FBRDkvZ0FBLy8wQUFILzhBQUEvK0FBQVAvQUEifSwgeyJjIjogInciLCAidyI6IDIzLCAiaCI6IDE1LCAidG9wIjogLTE1LCAiYWR2IjogMjIsICJweCI6ICJQNEFmOEFQNHZ3Qy8wQS9SL0FQL2dIOEQ5QSsvQWZ3UDBIMzhDK0F2Z3ZiMFAwQi9EOGZnL0FEOFB3L0g4QVAxOUQ4dmdBdnJ3TDM5QUIvL0FmdndBRC80QS8vQUFQL1FELzRBQXY4QUgvUUFCL3dBUDhBQSJ9LCB7ImMiOiAieCIsICJ3IjogMTYsICJoIjogMTUsICJ0b3AiOiAtMTUsICJhZHYiOiAxNiwgInB4IjogIlA4QUgrQi9nRC9BUDhDL1FBL3gvZ0FIKy93QUF2L3dBQUQvMEFBQXY4QUFBZi93QUFQLytBQUw4dndBSCtEL0FEL0FmNEQvQUMvUi9nQVA4In0sIHsiYyI6ICJ5IiwgInciOiAxNiwgImgiOiAyMSwgInRvcCI6IC0xNSwgImFkdiI6IDE2LCAicHgiOiAidjBBQy9EL0FBL3cvd0FmNEg5QUw4QS9nRC9BTDhCL1FBL1F2d0FQNFA0QUIvRDlBQVAxL0FBQyt2Z0FBZi93QUFELzhBQUF2OUFBQUQvQUFBQS9nQUFBdjBBQUFmOEFBSC85QUFDLytBQUFmOUFBQSJ9LCB7ImMiOiAieiIsICJ3IjogMTIsICJoIjogMTUsICJ0b3AiOiAtMTUsICJhZHYiOiAxNCwgInB4IjogImYvLzlmLy85UC8vOUFBZjhBQS93QUQvUUFMK0FBZjhBQS93QUQvUUFMK0FBZjhBQS8vLy8vLy8vLy8vLyJ9LCB7ImMiOiAieyIsICJ3IjogMTEsICJoIjogMjYsICJ0b3AiOiAtMjAsICJhZHYiOiAxMSwgInB4IjogIkFDLzBBdi9RRC80QWY0QUIvUUFIOEFBZndBQi9BQUg4QUF2d0FEL0FBdjRBdi9BQy93QUgvMEFCL3dBQy9BQUg4QUFmd0FCL0FBSDhBQWYwQUIvZ0FELzRBTC8wQUwvUSJ9LCB7ImMiOiAifCIsICJ3IjogNCwgImgiOiAyNiwgInRvcCI6IC0yMCwgImFkdiI6IDgsICJweCI6ICIvdjcrL3Y3Ky92NysvdjcrL3Y3Ky92NysvdjcrL3Y3Ky92ND0ifSwgeyJjIjogIn0iLCAidyI6IDExLCAiaCI6IDI2LCAidG9wIjogLTIwLCAiYWR2IjogMTEsICJweCI6ICJmOUFCLytBQy84QUEvMEFCL1FBSDlBQWYwQUIvUUFIOUFBZjBBQS9nQUQvZ0FELzBBRC9RQi85QVA4QUEvZ0FIOUFBZjBBQi9RQUg5QUFmMEFDL1FDLzhBZi9nQi8wQUEifSwgeyJjIjogIn4iLCAidyI6IDE1LCAiaCI6IDUsICJ0b3AiOiAtMTIsICJhZHYiOiAxNiwgInB4IjogIkwrUUFBLy85QU4vLy8vOTRCdi85QUFDL2tBPT0ifSwgeyJjIjogIuKCrCIsICJ3IjogMTYsICJoIjogMTksICJ0b3AiOiAtMTksICJhZHYiOiAxNiwgInB4IjogIkFBditBQUMvLzlBQy8vL3dBLzBMK0F2MEEvZ1A4QUFBRC9BQUFILy84QUMvLy9BQUgvQUFBSC8vOUFDLy8vQUFEL0FBQUEvd0FBQUwrQVA4QS8wTCtBTC8vL0FBdi8vUUFBditBQT09In0sIHsiYyI6ICLigJQiLCAidyI6IDI4LCAiaCI6IDMsICJ0b3AiOiAtOSwgImFkdiI6IDI4LCAicHgiOiAiLy8vLy8vLy8vLy8vLy8vLy8vLy8vLy8vLy8vLyJ9LCB7ImMiOiAiwrciLCAidyI6IDUsICJoIjogNSwgInRvcCI6IC0xMiwgImFkdiI6IDksICJweCI6ICJBQS96L1A4L3dBPT0ifSwgeyJjIjogIuKAoiIsICJ3IjogOSwgImgiOiA4LCAidG9wIjogLTEzLCAiYWR2IjogMTAsICJweCI6ICJBdmdELzhQLytQLy9QLy9QLytELzhBdmcifSwgeyJjIjogIsKwIiwgInciOiA5LCAiaCI6IDksICJ0b3AiOiAtMTksICJhZHYiOiAxMSwgInB4IjogIkIvZ0wvOGZSK3VBZnRBUHVBZmZSK0wvOEIvZ0EifV19"


def _load_font():
    raw = json.loads(base64.b64decode(FONT_B64))
    glyphs = {}
    for g in raw["glyphs"]:
        data = base64.b64decode(g["px"]) if g["px"] else b""
        pixels = []
        for byte in data:
            for shift in (6, 4, 2, 0):
                pixels.append((byte >> shift) & 3)
        glyphs[g["c"]] = (g["w"], g["h"], g["top"], g["adv"], pixels)
    return raw["size"], glyphs


FONT_SIZE, GLYPHS = _load_font()
_MISSING = GLYPHS.get("?", (10, 10, -10, 10, [0] * 100))


def text_width(text, scale):
    """Width in pixels of text drawn at the given scale."""
    total = 0
    for ch in text:
        g = GLYPHS.get(ch, _MISSING)
        total += g[3]
    return int(total * scale)


def wrap_text(text, scale, max_w, max_lines=None):
    """Greedy word wrap; returns lines that fit max_w (cut at max_lines)."""
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines is not None:
        lines = lines[:max_lines]
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def px(self, x, y, color, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            if alpha >= 1.0:
                self.buf[i : i + 3] = bytes(color)
            else:
                for k in range(3):
                    self.buf[i + k] = int(
                        self.buf[i + k] * (1.0 - alpha) + color[k] * alpha
                    )

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.buf[i : i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        r = t // 2
        while True:
            self.rect(x - r, y - r, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dd = r * r - dy * dy
            dx = int(dd ** 0.5) if dd >= 0 else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / ry if ry else 0
            dx = int(rx * (max(0.0, 1.0 - dy * dy)) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=3):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            outer = (r * r - dy * dy) ** 0.5 if r * r - dy * dy >= 0 else 0
            inner = ((r - t) * (r - t) - dy * dy) ** 0.5 if (r - t) ** 2 - dy * dy >= 0 else 0
            for xx in range(cx - int(outer), cx + int(outer) + 1):
                if abs(xx - cx) >= inner:
                    self.px(xx, yy, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    def text(self, x, y_baseline, s, scale, color):
        """Draw text with its baseline at y_baseline."""
        cx = x
        for ch in s:
            g = GLYPHS.get(ch, _MISSING)
            w, h, top, adv, pixels = g
            if w and h:
                for row in range(h):
                    for col in range(w):
                        lvl = pixels[row * w + col]
                        if lvl:
                            a = lvl / 3.0
                            gx0 = int(cx + col * scale)
                            gx1 = int(cx + (col + 1) * scale)
                            gy0 = int(y_baseline + (top + row) * scale)
                            gy1 = int(y_baseline + (top + row + 1) * scale)
                            if gx1 <= gx0:
                                gx1 = gx0 + 1
                            if gy1 <= gy0:
                                gy1 = gy0 + 1
                            for by in range(gy0, gy1):
                                for bx in range(gx0, gx1):
                                    self.px(bx, by, color, a)
            cx += int(adv * scale)
        return cx

    def text_centred(self, cx, y_baseline, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y_baseline, s, scale, color)

    def write_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.buf[y * stride : (y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            return out

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        png = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp)
            + chunk(b"IEND", b"")
        )
        Path(path).write_bytes(png)
        return len(png)


# ------------------------------------------------------------------ colours
PAPER = (251, 247, 238)
INK = (20, 20, 20)
GREY = (96, 92, 82)
RED = (180, 35, 24)
NAVY = (27, 58, 92)
TEAL = (15, 118, 110)
GOLD = (180, 83, 9)
BLUE = (29, 78, 216)
WHITE = (255, 255, 255)
SKY = (214, 232, 244)
SAND = (243, 230, 205)
ORANGE = (234, 88, 12)
GREEN = (21, 128, 61)
DARK = (30, 41, 59)
MAPLAND = (203, 218, 232)
MAPSEA = (232, 240, 248)


def _tint(c, f=0.88):
    return tuple(int(255 * f + v * (1 - f)) for v in c)

# -------------------------------------------------------------------- icons
# Every icon draws inside (bx, by, bw=74, bh=72). Bold flat shapes, no text
# except where a symbol is the picture (%, R$, AI).


def icon_summit(c, bx, by, bw, bh):
    # EU flag field, ring of stars, split table: no deal.
    c.rect(bx, by, bw, bh, (0, 51, 153))
    cx, cy = bx + bw // 2, by + int(bh * 0.38)
    for i in range(12):
        ang = i * math.pi / 6 - math.pi / 2
        sx = cx + int(26 * math.cos(ang))
        sy = cy + int(18 * math.sin(ang))
        c.disc(sx, sy, 2, (250, 204, 21))
    ty = by + int(bh * 0.72)
    c.rect(bx + 8, ty, 22, 6, WHITE)
    c.rect(bx + bw - 30, ty, 22, 6, WHITE)
    c.rect(bx + 10, ty + 6, 4, 10, WHITE)
    c.rect(bx + bw - 14, ty + 6, 4, 10, WHITE)
    gx = bx + bw // 2
    c.line(gx - 8, ty - 9, gx + 8, ty + 6, RED, 4)
    c.line(gx + 8, ty - 9, gx - 8, ty + 6, RED, 4)


def icon_strike(c, bx, by, bw, bh):
    # City buildings at dawn, blast star above the target block.
    c.rect(bx, by, bw, bh, (254, 226, 226))
    for fx, fw, fh in ((0.06, 0.22, 0.55), (0.32, 0.26, 0.72), (0.62, 0.24, 0.48)):
        x = bx + int(bw * fx)
        c.rect(x, by + bh - int(bh * fh), int(bw * fw), int(bh * fh), DARK)
        for wy in range(3):
            c.rect(x + 4, by + bh - int(bh * fh) + 6 + wy * 12, 4, 6, (250, 204, 21))
    sx = bx + int(bw * 0.42)
    for r, dy in ((8, 0), (10, -8), (7, -14)):
        c.disc(sx, by + int(bh * 0.32) + dy, r, (148, 163, 184))
    cx, cy = bx + int(bw * 0.80), by + int(bh * 0.24)
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        r = 20 if i % 2 == 0 else 8
        pts.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
    c.poly(pts, ORANGE)
    c.disc(cx, cy, 6, (250, 204, 21))


def icon_tanker(c, bx, by, bw, bh):
    # Tanker on a mined sea: explosion, mine starbursts, second ship away.
    c.rect(bx, by, bw, bh, SKY)
    c.rect(bx, by + int(bh * 0.62), bw, bh - int(bh * 0.62), (46, 110, 180))
    for mx, my in ((0.14, 0.76), (0.84, 0.82)):
        x, y = bx + int(bw * mx), by + int(bh * my)
        c.disc(x, y, 5, INK)
        for dx, dy in ((-7, 0), (7, 0), (0, -7), (0, 7), (-5, -5), (5, -5)):
            c.line(x, y, x + dx, y + dy, INK, 2)
    hx, hy = bx + 10, by + int(bh * 0.44)
    hw, hh = bw - 20, int(bh * 0.18)
    c.poly([(hx, hy), (hx + hw, hy), (hx + hw - 10, hy + hh), (hx + 10, hy + hh)], DARK)
    c.rect(hx + int(hw * 0.60), hy - 10, 14, 10, WHITE)
    fx = hx + int(hw * 0.28)
    c.poly([(fx, hy - 2), (fx + 8, hy - 20), (fx + 14, hy - 6),
            (fx + 22, hy - 22), (fx + 28, hy - 2)], ORANGE)
    c.poly([(fx + 6, hy - 2), (fx + 12, hy - 12), (fx + 18, hy - 2)], (250, 204, 21))
    for wy in (0.70, 0.88):
        y = by + int(bh * wy)
        for k in range(3):
            x = bx + 6 + k * 22
            c.line(x, y, x + 10, y - 4, WHITE, 2)
            c.line(x + 10, y - 4, x + 20, y, WHITE, 2)


def icon_ballot(c, bx, by, bw, bh):
    # Parliament hemicycle, scaled to the 74x72 icon box: 24 seats,
    # the coalition red short of half. Count on top, arc below.
    c.rect(bx, by, bw, bh, SAND)
    c.text_centred(bx + bw // 2, by + 20, "65/130", 0.50, INK)
    cx, cy = bx + bw // 2, by + int(bh * 0.92)
    n = 0
    for ring_r, count in ((7, 5), (11, 8), (15, 11)):
        for i in range(count):
            ang = math.pi * (i + 0.5) / count
            x = cx + int(ring_r * 1.9 * math.cos(math.pi - ang))
            y = cy - int(ring_r * math.sin(ang))
            col = RED if n < 12 else (148, 163, 184)
            c.disc(x, y, 3, col)
            n += 1


def icon_chart(c, bx, by, bw, bh):
    # Rising bars and arrow: a market surge.
    c.rect(bx, by, bw, bh, (220, 252, 231))
    base = by + int(bh * 0.86)
    for i, h in enumerate((10, 16, 13, 24, 33, 42)):
        x = bx + 8 + i * 10
        c.rect(x, base - h, 7, h, GREEN if i >= 3 else (148, 163, 184))
    c.line(bx + 8, base - 14, bx + 30, base - 27, GREEN, 3)
    c.line(bx + 30, base - 27, bx + 62, base - 46, GREEN, 3)
    c.poly([(bx + 62, base - 46), (bx + 50, base - 44), (bx + 60, base - 32)], GREEN)


def icon_shop(c, bx, by, bw, bh):
    # Shopping bag and a PAY placard: Black Friday.
    c.rect(bx, by, bw, bh, (254, 226, 226))
    bx0, by0 = bx + 8, by + int(bh * 0.38)
    bw2, bh2 = 20, int(bh * 0.50)
    c.poly([(bx0, by0), (bx0 + bw2, by0), (bx0 + bw2 - 3, by0 + bh2),
            (bx0 + 3, by0 + bh2)], RED)
    c.ring(bx0 + bw2 // 2, by0 - 1, 7, INK, 2)
    c.text(bx0 + bw2 // 2 - 5, by0 + bh2 - 6, "%", 0.5, WHITE)
    px, py = bx + 34, by + 8
    c.rect(px, py, 34, 18, WHITE)
    c.frame(px, py, 34, 18, INK, 2)
    c.text(px + 4, py + 13, "PAY!", 0.45, RED)
    c.line(px + 16, py + 18, px + 16, py + 44, INK, 2)
    for dx in (0.55, 0.72, 0.89):
        c.disc(bx + int(bw * dx), by + int(bh * 0.88), 4, INK)


def icon_protest(c, bx, by, bw, bh):
    # Three placards held high: a coordinated walkout.
    c.rect(bx, by, bw, bh, (219, 234, 254))
    for i, (px, py, col) in enumerate(((6, 10, RED), (28, 4, NAVY), (50, 12, TEAL))):
        x, y = bx + px, by + py
        c.rect(x, y, 18, 13, WHITE)
        c.frame(x, y, 18, 13, INK, 1)
        c.line(x + 9, y + 13, x + 9, y + 34, INK, 2)
        c.disc(x + 9, y + 40, 5, col)
    c.rect(bx + 6, by + int(bh * 0.78), bw - 12, 4, INK)


def icon_chip(c, bx, by, bw, bh):
    # AI chip, halted: dark square, pins, red bar across.
    c.rect(bx, by, bw, bh, (226, 232, 240))
    cx, cy = bx + bw // 2, by + bh // 2
    for k in range(4):
        y = by + 14 + k * 12
        c.line(bx + 4, y, bx + 16, y, INK, 2)
        c.line(bx + bw - 16, y, bx + bw - 4, y, INK, 2)
    c.rect(cx - 20, cy - 20, 40, 40, DARK)
    c.frame(cx - 20, cy - 20, 40, 40, INK, 2)
    c.text(cx - 9, cy + 6, "AI", 0.6, WHITE)
    c.line(cx - 24, cy - 24, cx + 24, cy + 24, RED, 4)
    c.line(cx + 24, cy - 24, cx - 24, cy + 24, RED, 4)


def icon_storm(c, bx, by, bw, bh):
    # Storm cloud, lightning, rain: the Thanksgiving storm.
    c.rect(bx, by, bw, bh, (226, 232, 240))
    cx, cy = bx + bw // 2, by + int(bh * 0.34)
    c.disc(cx - 16, cy + 4, 12, (71, 85, 105))
    c.disc(cx + 2, cy - 4, 15, (71, 85, 105))
    c.disc(cx + 18, cy + 4, 11, (71, 85, 105))
    c.rect(cx - 28, cy + 2, 56, 10, (71, 85, 105))
    c.poly([(cx + 2, cy + 12), (cx - 8, cy + 34), (cx - 1, cy + 34),
            (cx - 6, cy + 52), (cx + 8, cy + 28), (cx + 1, cy + 28)], (250, 204, 21))
    for rx in (-22, 22):
        for ry in (44, 54):
            c.line(cx + rx, by + ry, cx + rx - 3, by + ry + 7, BLUE, 2)


def icon_currency(c, bx, by, bw, bh):
    # Banknote and coins: the real rallies.
    c.rect(bx, by, bw, bh, (220, 252, 231))
    nx, ny = bx + 6, by + 14
    c.rect(nx, ny, 62, 34, GREEN)
    c.frame(nx, ny, 62, 34, (20, 83, 45), 2)
    c.disc(nx + 31, ny + 17, 11, WHITE)
    c.text(nx + 24, ny + 23, "R$", 0.55, GREEN)
    for i, (ox, oy) in enumerate(((10, 52), (26, 56), (44, 52))):
        c.disc(bx + ox, by + oy, 7, (250, 204, 21))
        c.ring(bx + ox, by + oy, 7, GOLD, 1)
    c.line(bx + 8, by + 8, bx + 30, by + 4, GREEN, 3)
    c.line(bx + 30, by + 4, bx + 56, by + 12, GREEN, 3)


def icon_hunger(c, bx, by, bw, bh):
    # Dry sun, bent wheat, empty bowl.
    c.rect(bx, by, bw, bh, SAND)
    c.disc(bx + int(bw * 0.80), by + int(bh * 0.20), 11, (250, 204, 21))
    c.rect(bx, by + int(bh * 0.72), bw, bh - int(bh * 0.72), (180, 130, 70))
    for wx in (0.16, 0.28, 0.40):
        x = bx + int(bw * wx)
        c.line(x, by + int(bh * 0.72), x + 5, by + int(bh * 0.34), GOLD, 2)
        c.ellipse(x + 8, by + int(bh * 0.42), 6, 3, GOLD)
        c.ellipse(x + 9, by + int(bh * 0.52), 6, 3, GOLD)
    bx0, by0 = bx + int(bw * 0.56), by + int(bh * 0.52)
    c.poly([(bx0, by0), (bx0 + 30, by0), (bx0 + 25, by0 + 14), (bx0 + 5, by0 + 14)], TEAL)
    c.rect(bx0 - 2, by0 + 14, 34, 3, INK)


def icon_thermo(c, bx, by, bw, bh):
    # Thermometer at the top of its scale, hot sun behind it.
    c.rect(bx, by, bw, bh, (254, 226, 226))
    c.disc(bx + int(bw * 0.72), by + int(bh * 0.22), 10, ORANGE)
    cx = bx + int(bw * 0.38)
    c.rect(cx - 6, by + 10, 12, 44, WHITE)
    c.frame(cx - 6, by + 10, 12, 44, INK, 2)
    c.disc(cx, by + 56, 11, WHITE)
    c.ring(cx, by + 56, 11, INK, 2)
    c.rect(cx - 3, by + 18, 6, 34, RED)
    c.disc(cx, by + 56, 7, RED)
    for k in range(3):
        y = by + 18 + k * 12
        c.line(cx + 6, y, cx + 12, y, INK, 1)

# -------------------------------------------------------------------- data
# 12 illustrated stories (01-12). Headline <= 2 lines at 0.60 in 222 px,
# deck <= 2 lines at 0.48 in 222 px, WHY <= 41 chars at 0.46 full width.
CARDS = [
    dict(num="01", tag="01 · EUROPE — BRUSSELS (REUTERS)",
         head="EU SUMMIT ENDS WITH NO DEAL",
         deck="No budget deal, no €45bn loan. Talks resume 17-18 Dec.",
         why="WHY: EU unity decides Ukraine aid scale.",
         icon=icon_summit, accent=NAVY),
    dict(num="02", tag="02 · MIDDLE EAST — GAZA (MSF/REUTERS)",
         head="HAMAS CHIEF'S SON SURVIVES STRIKE",
         deck="Strike targets Izz al-Din al-Hayya. Hamas: he survived.",
         why="WHY: Killing family widens Gaza war.",
         icon=icon_strike, accent=RED),
    dict(num="03", tag="03 · GULF — HORMUZ (IRGC/REUTERS)",
         head="TANKER HITS MINE IN HORMUZ",
         deck="IRGC: tanker blast after mine hit; 2nd turned back.",
         why="WHY: Oil route at risk; Brent nears $97.",
         icon=icon_tanker, accent=RED),
    dict(num="04", tag="04 · OCEANIA — WELLINGTON (AP)",
         head="NEW ZEALAND DEADLOCKED",
         deck="Right bloc 65/130, one short. Opportunity decides.",
         why="WHY: A new party now picks the PM.",
         icon=icon_ballot, accent=TEAL),
    dict(num="05", tag="05 · ASIA — SHANGHAI (REUTERS)",
         head="CHINA STOCKS SURGE",
         deck="CSI 300 +4.2%, Shanghai +3.7% on Beijing backing.",
         why="WHY: State buyers reverse a 17-month low.",
         icon=icon_chart, accent=GREEN),
    dict(num="06", tag="06 · N. AMERICA — USA (ADOBE/REUTERS)",
         head="BLACK FRIDAY: $13BN ONLINE",
         deck="$9.7bn by 6:30pm ET, +12.8% on year.",
         why="WHY: Shoppers defy inflation and storms.",
         icon=icon_shop, accent=ORANGE),
    dict(num="07", tag="07 · GLOBAL — 20+ NATIONS (RETAIL GAZETTE)",
         head="AMAZON STRIKE IN 20+ NATIONS",
         deck="Walkouts in 20+ nations on Black Friday.",
         why="WHY: Biggest coordinated Amazon protest.",
         icon=icon_protest, accent=NAVY),
    dict(num="08", tag="08 · N. AMERICA — NEW YORK (INVESTOPEDIA)",
         head="WALL ST REBOUNDS ON AI",
         deck="Nasdaq +2.3%, Dow +1.1% in a short session.",
         why="WHY: Best Dow week since 2022.",
         icon=icon_chip, accent=BLUE),
    dict(num="09", tag="09 · N. AMERICA — US EAST (AP)",
         head="STORM LEAVES 500,000 DARK",
         deck="500,000+ still out Friday; peak was 961,000.",
         why="WHY: Holiday travel hit at its peak.",
         icon=icon_storm, accent=NAVY),
    dict(num="10", tag="10 · LATIN AMERICA — BRASILIA (REUTERS)",
         head="BRAZIL RALLIES ON NEW MINISTER",
         deck="Real +4.7% as Lula picks Trabuco for finance.",
         why="WHY: Markets cheer a market-friendly pick",
         icon=icon_currency, accent=GREEN),
    dict(num="11", tag="11 · GLOBAL — SUDAN (FAO/WFP)",
         head="HUNGER TO WORSEN IN 16 HOTSPOTS",
         deck="Famine risk in Sudan, S. Sudan; 383,000 fled Kordofan.",
         why="WHY: El Nino adds new hunger hotspots.",
         icon=icon_hunger, accent=GOLD),
    dict(num="12", tag="12 · GLOBAL — CLIMATE (ERA5/COPERNICUS)",
         head="PLANET HITS 2.24°C ABOVE NORMAL",
         deck="23 Nov: 2.24°C over pre-industrial; 9th day over 2°C.",
         why="WHY: Paris limit tested day after day.",
         icon=icon_thermo, accent=ORANGE),
]

# 26 more stories (13-38), one line each at 0.48 in 464 px columns.
ALSO = [
    "13. FRANCE IN RECESSION, GDP -0.2% IN Q3 (INSEE)",
    "14. SPAIN INFLATION EASES TO 4.1% (INE)",
    "15. ZELENSKY LIKENS TRUMP-PUTIN TO HITLER (BBC)",
    "16. RUSSIAN SABOTAGE IN EUROPE UP 16% (IISS)",
    "17. ISRAEL STRIKE KILLS 2 MSF STAFF IN GAZA (MSF)",
    "18. GULF CONDEMNS KUWAIT ATTACK, BLAMES IRAN (GCC)",
    "19. IDF SAYS 6 GAZA MILITANTS KILLED (IDF)",
    "20. ECCAS SUMMIT OPENS IN MALABO (TRALAC)",
    "21. WHO ISSUES NEW EBOLA GUIDANCE (WHO)",
    "22. NIGER ATTACK KILLS 13 SOLDIERS (REUTERS)",
    "23. UN BOOSTS PROTECTION IN ITURI, DR CONGO (UN)",
    "24. TOKYO CORE INFLATION 2.9%, 16-MO HIGH (REUTERS)",
    "25. BOGOR MINE: ALL 13 BODIES IDENTIFIED (POLICE)",
    "26. SUU KYI CALLS SON AFTER 5 YEARS (EURONEWS)",
    "27. INDIA PHONE SALES DOWN 22% (COUNTERPOINT)",
    "28. CPTPP OPENS TALKS WITH UAE, INDONESIA (HANOI)",
    "29. AUSTRALIA PASSES LNG RESERVE LAW (REUTERS)",
    "30. OPENAI COUNTERSUES APPLE OVER SECRETS (REUTERS)",
    "31. HACKERS BREACH US AIR FORCE CLOUD ONE (REUTERS)",
    "32. 2 AMERICAN JETS CLIP WINGS AT REAGAN (FAA)",
    "33. MEXICO PROTESTS DEA CARTEL HOTLINE (REUTERS)",
    "34. SINGAPORE: NVIDIA CHIP HALT UNCONFIRMED (TECHNODE)",
    "35. WHO CHIEF VISITS VENEZUELA, FIRST TIME (AFP)",
    "36. INDIA STOCKS FALL; SENSEX -989 POINTS (THE HINDU)",
    "37. GOLD $3,635; BITCOIN SLIPS TO $59,700 (INVESTOPEDIA)",
    "38. FOREST BEAT CHELSEA 3-2; TIDAL BANS AI MUSIC (LIVESCORE)",
]

# Big-number strip: (figure, label line 1, label line 2).
NUMBERS = [
    ("65/130", "NZ SEATS", "1 SHORT OF MAJORITY"),
    ("+4.2%", "CSI 300, CHINA", "BIGGEST RISE IN 2 YRS"),
    ("$13BN", "BLACK FRIDAY", "ONLINE SALES, USA"),
    ("500,000+", "US HOMES", "WITHOUT POWER"),
    ("2.24°C", "GLOBAL TEMP", "ABOVE PRE-INDUSTRIAL"),
    ("16", "HUNGER HOTSPOTS", "TO WORSEN BY MAY"),
]

# The day in UTC: (time, label).
TIMELINE = [
    ("01:46", "NZ FINAL COUNT"),
    ("02:41", "TOKYO CPI 2.9%"),
    ("07:50", "FRANCE RECESSION"),
    ("11:49", "NIGER ATTACK REPORT"),
    ("14:25", "CLOUD ONE BREACH"),
    ("18:42", "OPENAI SUES APPLE"),
]

# World map: rough continent outlines in (lon, lat).
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 72), (-95, 80), (-85, 76),
     (-80, 73), (-76, 62), (-65, 60), (-60, 47), (-70, 42), (-75, 35),
     (-81, 26), (-90, 21), (-97, 16), (-94, 17), (-104, 23), (-112, 29),
     (-120, 34), (-124, 42), (-124, 49), (-135, 58), (-155, 58)],
    [(-58, 64), (-52, 60), (-42, 60), (-30, 68), (-22, 70), (-32, 76),
     (-48, 76), (-58, 74)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-65, -28), (-58, -34), (-62, -41), (-66, -47), (-69, -52),
     (-71, -54), (-74, -48), (-73, -37), (-72, -22), (-77, -12), (-80, -4)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (24, 66),
     (18, 69), (12, 71), (6, 62), (5, 58), (0, 52), (-5, 50), (-9, 43)],
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37), (15, 32),
     (20, 32), (25, 32), (30, 31), (34, 28), (37, 22), (40, 15), (43, 12),
     (48, 11), (51, 11), (48, 2), (42, -4), (40, -10), (36, -18), (33, -26),
     (28, -33), (20, -35), (16, -28), (13, -18), (12, -8), (9, 4), (-8, 5),
     (-13, 8)],
    [(28, 36), (36, 36), (42, 38), (48, 30), (52, 27), (57, 26), (62, 25),
     (68, 24), (72, 20), (77, 8), (80, 8), (84, 19), (89, 22), (93, 21),
     (97, 16), (100, 8), (103, 2), (105, 9), (108, 13), (109, 19), (113, 22),
     (118, 25), (121, 29), (122, 34), (126, 38), (128, 38), (131, 42),
     (136, 44), (140, 47), (142, 54), (141, 60), (145, 60), (152, 59),
     (158, 56), (162, 60), (170, 66), (178, 65), (172, 62), (163, 60),
     (156, 51), (150, 59), (142, 54), (140, 46), (136, 42), (131, 38),
     (127, 34), (122, 31), (119, 26), (114, 22), (109, 18), (105, 9),
     (102, 5), (99, 9), (96, 16), (92, 21), (88, 22), (84, 18), (80, 10),
     (76, 10), (72, 20), (67, 24), (61, 25), (56, 27), (51, 29), (47, 31),
     (42, 37), (36, 36), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (119, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (139, -37), (142, -38), (147, -39), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (138, -12), (136, -12), (132, -11), (130, -13), (126, -14),
     (123, -17), (120, -20), (116, -21)],
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 37),
     (141, 39), (141, 42), (143, 44), (141, 45), (140, 42), (139, 38),
     (137, 35), (134, 33), (131, 32)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-2, 51)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (175, -41),
     (172, -43), (168, -46)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
     (43, -21)],
]

# Numbered pins for the 12 illustrated stories: (number, lon, lat).
PINS = [
    ("1", 4, 51), ("2", 34, 31), ("3", 56, 26), ("4", 175, -41),
    ("5", 121, 31), ("6", -118, 34), ("7", 13, 52), ("8", -74, 41),
    ("9", -90, 38), ("10", -46, -23), ("11", 45, 10), ("12", -150, 70),
]


# ------------------------------------------------------------------- layout
def card(c, x, y, w, h, item):
    accent = item["accent"]
    c.rect(x, y, w, h, WHITE)
    c.frame(x, y, w, h, INK, 2)
    c.rect(x, y, w, 5, accent)
    c.text(x + 8, y + 15, item["tag"], 0.42, accent)
    ix, iy, iw, ih = x + 8, y + 19, 74, 72
    c.rect(ix, iy, iw, ih, _tint(accent))
    c.frame(ix, iy, iw, ih, (210, 205, 190), 1)
    item["icon"](c, ix, iy, iw, ih)
    ty = y + 34
    for line in wrap_text(item["head"], 0.60, 222, 2):
        c.text(x + 90, ty + 12, line, 0.60, INK)
        ty += 17
    ty = y + 64
    for line in wrap_text(item["deck"], 0.48, 222, 2):
        c.text(x + 90, ty + 10, line, 0.48, GREY)
        ty += 13
    c.text(x + 8, y + 102, item["why"], 0.46, INK)


def build():
    c = Canvas(1024, 1024, PAPER)
    # Masthead.
    c.text_centred(512, 28, "THE WORLD IN ONE DAY", 0.62, RED)
    c.text_centred(512, 66, "FRIDAY 27 NOVEMBER 2026", 1.6, INK)
    c.text_centred(
        512, 88,
        "38 STORIES FROM EVERY REGION — FIRST REPORTED FRIDAY 27 NOVEMBER 2026",
        0.50, GREY,
    )
    c.hline(24, 94, 976, INK, 3)
    c.hline(24, 99, 976, INK, 1)

    # Big-number strip.
    for i, (big, l1, l2) in enumerate(NUMBERS):
        x = 24 + i * 163
        c.rect(x, 104, 160, 54, WHITE)
        c.frame(x, 104, 160, 54, INK, 2)
        c.text_centred(x + 80, 130, big, 0.80, RED)
        c.text_centred(x + 80, 145, l1, 0.42, INK)
        c.text_centred(x + 80, 155, l2, 0.42, GREY)

    # Region bar.
    c.text_centred(
        512, 176,
        "EUROPE 6 · MIDDLE EAST 5 · AFRICA 4 · ASIA-PACIFIC 7 · N. AMERICA 8 · "
        "LATIN AMERICA 2 · OCEANIA 2 · GLOBAL 4 — 38 STORIES",
        0.50, INK,
    )

    # 12 illustrated stories, 3 columns x 4 rows.
    for i, item in enumerate(CARDS):
        x = 24 + (i % 3) * 328
        y = 182 + (i // 3) * 110
        card(c, x, y, 320, 106, item)

    # World map with numbered pins.
    c.text(24, 631, "WHERE IT HAPPENED — 12 ILLUSTRATED STORIES PINNED", 0.50, INK)
    c.rect(24, 636, 976, 76, MAPSEA)
    c.frame(24, 636, 976, 76, INK, 1)

    def mx(lon):
        return int(24 + (lon + 180) / 360 * 976)

    def my(lat):
        return int(636 + (90 - lat) / 180 * 76)

    for poly_lonlat in CONTINENTS:
        c.poly([(mx(lon), my(lat)) for lon, lat in poly_lonlat], (178, 200, 220))
    for lon, lat in [(95, 0), (105, -2), (113, -3), (120, -5), (130, -3)]:
        c.disc(mx(lon), my(lat), 2, (178, 200, 220))
    for num, lon, lat in PINS:
        px, py = mx(lon), my(lat)
        c.disc(px, py, 8, RED)
        c.ring(px, py, 8, WHITE, 1)
        c.text_centred(px, py + 4, num, 0.45, WHITE)

    # The day in UTC.
    c.text(24, 728, "THE DAY IN UTC — FRIDAY 27 NOVEMBER 2026", 0.50, INK)
    c.hline(24, 740, 976, GREY, 2)
    for k, (t, label) in enumerate(TIMELINE):
        cx = 24 + 81 + k * 163
        c.disc(cx, 740, 5, RED)
        c.text_centred(cx, 756, t, 0.55, INK)
        c.text_centred(cx, 768, label, 0.44, GREY)

    # Also on Friday: 26 more stories.
    c.text(24, 786, "ALSO ON FRIDAY — 26 MORE STORIES (13-38)", 0.55, INK)
    c.hline(24, 792, 976, INK, 1)
    for i, line in enumerate(ALSO):
        col = i // 13
        row = i % 13
        x = 24 + col * 488
        y = 804 + row * 13
        c.text(x, y, line, 0.48, INK)

    # Footer: how sure + date check.
    c.rect(24, 966, 484, 54, WHITE)
    c.frame(24, 966, 484, 54, INK, 2)
    c.text(36, 976, "HOW SURE — READ THE BADGE", 0.46, NAVY)
    c.text(36, 988, "CONFIRMED: 2+ WIRES OR OFFICIAL RECORD.", 0.42, INK)
    c.text(36, 999, "OFFICIAL: GOVT OR INSTITUTION STATEMENT.", 0.42, INK)
    c.text(36, 1010, "CLAIM: ONE SOURCE, NOT VERIFIED. SOURCES: REUTERS, AP, AFP, BBC.",
           0.42, INK)
    c.rect(516, 966, 484, 54, WHITE)
    c.frame(516, 966, 484, 54, INK, 2)
    c.text(528, 976, "DATE CHECK — WHAT WE LEFT OUT", 0.46, RED)
    c.text(528, 988, "KUWAIT DRONE ATTACK (26 NOV) · EBOLA 12,021 (26 NOV)", 0.42, INK)
    c.text(528, 999, "ECB CHIEF NAMED (26 NOV) · SAP CUTS (26 NOV)", 0.42, INK)
    c.text(528, 1010, "BANGKOK BLAST (26 NOV) · ARGENTINA BAN (26 NOV)", 0.42, INK)
    return c


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = build().write_png(path)
    print(f"wrote {path} ({size} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
