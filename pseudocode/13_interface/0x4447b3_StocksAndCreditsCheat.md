# 0x4447b3 StocksAndCreditsCheat
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4447b3 |
| Name | StocksAndCreditsCheat |
| Range | 0x4447b3-0x444805 82 sha256:c10ff58b5a0712ab1ec96394d6ff4008f513784eefc2fdfe86610f3dd1569daa |
| System | 13 |
| File | 13_interface/0x4447b3_StocksAndCreditsCheat.md |
| Status | written |
| Build order | 20 |
| Tracker | 1474 |
| Rules | F37.8; UI U6.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa78:ptr local player record (+ 6 i16 home territory, -1 none; + 0xc i32 treasury); 0x4f241e: territory records, 0x6ce bytes each (record 0 at 0x4f241e; the address is used as a number); territory + 0x3e to + 0x62 (u32 stocks of resources 1 to 10, Food to Art, inside Stock + 0x3a) |
| Writes | home territory + 0x3e to + 0x62 (u32 stocks of resources 1 to 10, each + 100, wrapping); local player record + 0xc (i32 treasury, + 5,000, wrapping) |
| Random | none |
| Calls | 0x44c27b ToolbarReadoutsRefresh; 0x425287 StatsBarProductionRedraw |
| Called by | 0x444a4a CheatCodeCommand |
| Data | menus_keys.json#command_codes |
| Tests |  |

## What it does

The MAKE IT SO command code: when the local colony has a home territory (player + 6 not -1), adds 100 to each of its stocks of resources 1 to 10 (Food to Art) and 5,000 credits to the treasury, then refreshes the toolbar readouts with the stats bar's Production and Research parts (0x44c27b) and redraws the Production part once more (0x425287); with no home territory it does nothing at all.

## How it is used

Called only by the Command Code Input opener 0x444a4a for result 1 (at 0x444aac). Draws: it draws no random number; through ToolbarReadoutsRefresh 0x44c27b (StatsBarProductionRedraw 0x425287, then StatsBarResearchRedraw 0x425361) and then StatsBarProductionRedraw 0x425287 again, each stats-bar redraw > its draw routine > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory reaches TerritoryProductionBarsApply 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4447b3-0x4447b4
if u16[u32[0x47fa78] + 0x6] != 0xffff     # local player record + 6 home territory; -1 (none): nothing at all ; 0x4447b6-0x4447c0
    ptr home = sx16(i16[u32[0x47fa78] + 0x6]) * 0x6ce + 0x4f241e     # home territory record; signed multiply, lower 32 bits kept ; 0x4447c2-0x4447d1
    i32 resource = 1                                             ; 0x4447d7
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4447e2-0x4447e5
        u32[home + 0x3a + resource * 4] = u32[home + 0x3a + resource * 4] + 100     # stock of resources 1 to 10 (Food to Art), wraps ; 0x4447dc
        resource = resource + 1                                  ; 0x4447e1
    end
    u32[u32[0x47fa78] + 0xc] = u32[u32[0x47fa78] + 0xc] + 5000     # treasury + 5,000 credits, wraps ; 0x4447e7-0x4447ec
    ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # credits and turn readouts, then the Production and Research parts ; 0x4447f3-0x4447f9
    StatsBarProductionRedraw 0x425287()     # a second redraw of the Production part ; 0x4447fe
end
frame pop ebp; ret                                               ; 0x444803-0x444804
```
