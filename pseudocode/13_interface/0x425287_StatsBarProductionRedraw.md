# 0x425287 StatsBarProductionRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425287 |
| Name | StatsBarProductionRedraw |
| Range | 0x425287-0x4252f4 109 sha256:6b7aaf045fbecd1d2eb6bb8c9b8f62955ff72ac071313b8040330c9db625fb5b |
| System | 13 |
| File | 13_interface/0x425287_StatsBarProductionRedraw.md |
| Status | written |
| Build order | 18 |
| Tracker | 827 |
| Rules | UI U2.4 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it, or as the caller left it when View Stats Bar 0x47faf0 is not 0) |
| Reads | 0x47faf0:u32 View Stats Bar setting (not 0: nothing is done); 0x477f5c:i32 Production part left; 0x477f60:i32 Production part top; 0x477f64:i32 Production part width; 0x477f68:i32 Production part height (stats-bar part 4, record 0x477ed4 + 4 x 32, rectangle at + 8); 0x4780dc-0x4780ec: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (its local rectangle only; StatsBarProductionDraw 0x4247b3 writes 0x4bf6a0-0x4bf6f0 and, through ColonySummaryBuild, the local colony's territories) |
| Random | none |
| Calls | 0x4247b3 StatsBarProductionDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x433b44 ColonistDropOnSettlementSquare; 0x4362ca AllPlayersOrdersGive; 0x4447b3 StocksAndCreditsCheat; 0x44c27b ToolbarReadoutsRefresh |
| Data | none |
| Tests |  |

## What it does

Unless View Stats Bar 0x47faf0 is not 0, draws the stats bar's Production part again (StatsBarProductionDraw 0x4247b3), then marks the part's rectangle (left, top, left + width, top + height; 0x477f5c-0x477f68) of the map-area window 0x4dd8cc for repainting without erasing and repaints the movie window (0x4543dc); 0x4247b3 has already done both for a rectangle one pixel wider and higher.

## How it is used

Called when the colony's stocks may have changed: after a drop of colonists onto a settlement square (0x433b44, before the Research part redraw 0x425361 and the map redraw 0x425168), at the start of each turn's orders (0x4362ca, after the map, satellite, Morale and Research redraws, before the turn boxes), by the MAKE IT SO code (0x4447b3, after 100 of each resource and 5,000 credits are added and the toolbar readouts are refreshed by 0x44c27b, which has already run this routine once) and by the toolbar readouts' refresh 0x44c27b for the local player (after the credits and turn texts, before 0x425361). It has no draw site of its own and draws no random number: through StatsBarProductionDraw 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory it reaches 0x42a312 (territory production only as a forecast, second argument 0, passes 1 and 2), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number; no other callee draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push esi; push edi     # locals: rect (16 bytes at [ebp-0x10]) ; 0x425287-0x42528e
if u32[0x47faf0] != 0, return     # View Stats Bar off (1 hidden, 2 battle replay): jumps to the frame exit at 0x4252ee ; 0x42528f-0x425296
copy 16 bytes from 0x4780dc to rect     # rep movsd of 4 32-bit values, all 0; every field is overwritten next ; 0x425298-0x4252a5
i32[rect + 0] = i32[0x477f5c]     # Production part rectangle (stats-bar part 4 record 0x477ed4 + 4 x 32, + 8): left ; 0x4252a7-0x4252ac
i32[rect + 4] = i32[0x477f60]     # top ; 0x4252af-0x4252b4
i32[rect + 8] = i32[0x477f5c] + i32[0x477f64]     # right = left + width ; 0x4252b7-0x4252c2
i32[rect + 0xc] = i32[0x477f60] + i32[0x477f68]     # bottom = top + height ; 0x4252c5-0x4252d0
StatsBarProductionDraw 0x4247b3()     # draws the part, invalidates it (one pixel wider and higher) and repaints the movie window itself ; 0x4252d3
InvalidateRect 0x465929(u32[0x4dd8cc], rect, 0)     # map-area window, the part's rectangle, no erase ; 0x4252d8-0x4252e4
MovieWindowInvalidate 0x4543dc()     # repaint the movie window 0x4a75fc when it is open ; 0x4252e9
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret               ; 0x4252ee-0x4252f3
```
