# 0x44c27b ToolbarReadoutsRefresh
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c27b |
| Name | ToolbarReadoutsRefresh |
| Range | 0x44c27b-0x44c31c 161 sha256:f8709191f6908a9335d4b615266803b004a970e433aadd81cdf473b69ef3729c |
| System | 13 |
| File | 13_interface/0x44c27b_ToolbarReadoutsRefresh.md |
| Status | written |
| Build order | 19 |
| Tracker | 1674 |
| Rules |  |
| Arguments | stdcall ret 4; player:ptr@[ebp+8] (player record; every caller passes the local player record u32[0x47fa78]) |
| Returns | none |
| Reads | 0x4dd920:u32 local player number; 0x47fa78:ptr local player record (+ 0xc i32 treasury); 0x4ed500:u32 turn number; player + 0 (i8 player number); 0x480c84:toolbar list of the world view (the address is passed only); 0x4810a4:toolbar list of the settlement view (the address is passed only) |
| Writes | none (its 64-byte local text; ToolbarReadoutTextSetByIdentifier 0x44c1ef writes the readout text + 0x1c of the items with id 1 and id 2 of the world list 0x480c84 and the settlement list 0x4810a4) |
| Random | none |
| Calls | 0x441405 NumberToTextWithThousandsCommas; 0x45f37c; 0x44c1ef ToolbarReadoutTextSetByIdentifier; 0x461e8c; 0x425287 StatsBarProductionRedraw; 0x425361 StatsBarResearchRedraw |
| Called by | 0x42697a SkirineenResourceTradeDialogCommand; 0x427824 SkirineenTechnologyDialogCommand; 0x427d5b SkirineenMercenaryDialogCommand; 0x4339cd DemolishClickOnSettlementSquare; 0x433f8f BuildingOrdersDialogOpen; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434904 StockpileDropOnWorldMapTerritory; 0x435d3e ColonyTaxLevelApply; 0x435e0a BuildingSetDownClickOnSettlementSquare; 0x4362ca AllPlayersOrdersGive; 0x443c1e ResourceSaleBetweenColonies; 0x4447b3 StocksAndCreditsCheat; 0x457318 BuildingProductionDialogCommand; 0x4584b5 StatisticsDialogListEntryOpen; 0x45dcb2 SkirineenInformationPurchaseDialogOpen |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

For the local player only (argument's player number + 0 equal to 0x4dd920; else nothing): writes the local player record's treasury (+ 0xc) with thousands commas followed by " Cr." into readout id 1 (Your Treasury) and the turn number 0x4ed500 ("%d") into readout id 2 (Turn Number, Game Turn) of both the world and the settlement toolbar lists, so either view shows the current texts, then redraws the stats bar's Production part (0x425287) and Research part (0x425361).

## How it is used

All 16 call sites pass u32[0x47fa78], so the player test at 0x44c287 always holds; it runs after the local colony's treasury may have changed: the Skirineen resource, mercenary, technology and information deals (0x42697a, 0x427d5b, 0x427824, 0x45dcb2), a demolition (0x4339cd), a building set down (0x435e0a), colonists or a stockpile dropped on the world map (0x434649, 0x434904), the tax level (0x435d3e), a sale between colonies (0x443c1e), the building production dialog's commands (0x457318), the building orders opener (0x433f8f) and the Statistics dialog after it (0x4584b5), the MAKE IT SO code (0x4447b3), and at the start of each turn's orders (0x4362ca, which brings the new turn number). Draws: it draws no random number; through StatsBarProductionRedraw 0x425287 and then StatsBarResearchRedraw 0x425361, each > its draw routine > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory, it reaches TerritoryProductionBarsApply 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number; NumberToTextWithThousandsCommas 0x441405 and ToolbarReadoutTextSetByIdentifier 0x44c1ef draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40     # 64-byte local text ; 0x44c27b-0x44c27e
ptr player = argument 1     # player record; every caller passes u32[0x47fa78], the local player record ; 0x44c281
if sx8(i8[player + 0]) == u32[0x4dd920]     # player number is the local player (0x4dd920) ; 0x44c284-0x44c28d
    NumberToTextWithThousandsCommas 0x441405(i32[u32[0x47fa78] + 0xc], address of text at ebp - 0x40)     # the treasury of the local player record (not of the argument) as text with commas; stdcall ; 0x44c293-0x44c29f
    call 0x45f37c(address of text at ebp - 0x40, 0x481874)     # strcat(text, " Cr."); cdecl, 8 bytes removed ; 0x44c2a4-0x44c2b2
    ToolbarReadoutTextSetByIdentifier 0x44c1ef(0x480c84, 1, address of text at ebp - 0x40)     # world toolbar list, readout id 1 Your Treasury ; 0x44c2b5-0x44c2c0
    ToolbarReadoutTextSetByIdentifier 0x44c1ef(0x4810a4, 1, address of text at ebp - 0x40)     # settlement toolbar list, readout id 1 ; 0x44c2c5-0x44c2d0
    call 0x461e8c(address of text at ebp - 0x40, 0x481879, u32[0x4ed500])     # sprintf(text, "%d", turn number); cdecl, 12 bytes removed ; 0x44c2d5-0x44c2e9
    ToolbarReadoutTextSetByIdentifier 0x44c1ef(0x480c84, 2, address of text at ebp - 0x40)     # world toolbar list, readout id 2 Turn Number ; 0x44c2ec-0x44c2f7
    ToolbarReadoutTextSetByIdentifier 0x44c1ef(0x4810a4, 2, address of text at ebp - 0x40)     # settlement toolbar list, readout id 2 Game Turn ; 0x44c2fc-0x44c307
    StatsBarProductionRedraw 0x425287()                          ; 0x44c30c
    StatsBarResearchRedraw 0x425361()                            ; 0x44c311
end
frame mov esp, ebp; pop ebp; ret 4                               ; 0x44c316-0x44c319
```
