# 0x425361 StatsBarResearchRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425361 |
| Name | StatsBarResearchRedraw |
| Range | 0x425361-0x4253ce 109 sha256:c2db16b3fe0fcbee3358810ac1ac560815970e13bed5c56102ace0957a97a5a9 |
| System | 13 |
| File | 13_interface/0x425361_StatsBarResearchRedraw.md |
| Status | written |
| Build order | 18 |
| Tracker | 829 |
| Rules | UI U2.4 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it, or as the caller left it when View Stats Bar 0x47faf0 is not 0) |
| Reads | 0x47faf0:u32 View Stats Bar setting (not 0: nothing is done); 0x477f3c:i32 Research part left; 0x477f40:i32 Research part top; 0x477f44:i32 Research part width; 0x477f48:i32 Research part height (stats-bar part 3, record 0x477ed4 + 3 x 32, rectangle at + 8); 0x4780fc-0x47810c: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (its local rectangle only; StatsBarResearchDraw 0x4242c8 rewrites, through ColonySummaryBuild, the local player's research points and the local colony's territories) |
| Random | none |
| Calls | 0x4242c8 StatsBarResearchDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x433b44 ColonistDropOnSettlementSquare; 0x4362ca AllPlayersOrdersGive; 0x444853 ResearchCompleteCheat; 0x44c27b ToolbarReadoutsRefresh |
| Data | none |
| Tests |  |

## What it does

Unless View Stats Bar 0x47faf0 is not 0, draws the stats bar's Research part again (StatsBarResearchDraw 0x4242c8), then marks the part's rectangle (left, top, left + width, top + height; 0x477f3c-0x477f48) of the map-area window 0x4dd8cc for repainting without erasing and repaints the movie window (0x4543dc); 0x4242c8 has already done both for the same rectangle.

## How it is used

Called when the current research or the research points may have changed: after a drop of colonists onto a settlement square (0x433b44, after the Production part redraw 0x425287, before the map redraw 0x425168), at the start of each turn's orders (0x4362ca, after the Morale part redraw 0x4252f4 and before the Production part redraw), by the GHOTI code (0x444853, after the technology being researched is learned, 0x44de3b, and the next project picked, 0x44ddb9) and by the toolbar readouts' refresh 0x44c27b for the local player (after 0x425287). It has no draw site of its own and draws no random number: through StatsBarResearchDraw 0x4242c8 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory it reaches 0x42a312 (territory production only as a forecast, second argument 0, passes 1 and 2), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number; no other callee draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push esi; push edi     # locals: rect (16 bytes at [ebp-0x10]) ; 0x425361-0x425368
if u32[0x47faf0] != 0, return     # View Stats Bar off (1 hidden, 2 battle replay): jumps to the frame exit at 0x4253c8 ; 0x425369-0x425370
copy 16 bytes from 0x4780fc to rect     # rep movsd of 4 32-bit values, all 0; every field is overwritten next ; 0x425372-0x42537f
i32[rect + 0] = i32[0x477f3c]     # Research part rectangle (stats-bar part 3 record 0x477ed4 + 3 x 32, + 8): left ; 0x425381-0x425386
i32[rect + 4] = i32[0x477f40]     # top ; 0x425389-0x42538e
i32[rect + 8] = i32[0x477f3c] + i32[0x477f44]     # right = left + width ; 0x425391-0x42539c
i32[rect + 0xc] = i32[0x477f40] + i32[0x477f48]     # bottom = top + height ; 0x42539f-0x4253aa
StatsBarResearchDraw 0x4242c8()     # draws the part, invalidates the same rectangle and repaints the movie window itself ; 0x4253ad
InvalidateRect 0x465929(u32[0x4dd8cc], rect, 0)     # map-area window, the part's rectangle, no erase ; 0x4253b2-0x4253be
MovieWindowInvalidate 0x4543dc()     # repaint the movie window 0x4a75fc when it is open ; 0x4253c3
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret               ; 0x4253c8-0x4253cd
```
