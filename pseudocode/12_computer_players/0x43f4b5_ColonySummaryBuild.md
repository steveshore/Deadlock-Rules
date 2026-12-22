# 0x43f4b5 ColonySummaryBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f4b5 |
| Name | ColonySummaryBuild |
| Range | 0x43f4b5-0x43f579 196 sha256:df212d1ed733882e6a65738ca8609cd75f4f6241c0fb0d734e161d340fc50462 |
| System | 12 |
| File | 12_computer_players/0x43f4b5_ColonySummaryBuild.md |
| Status | written |
| Build order | 16 |
| Tracker | 1346 |
| Rules | F33.15 (.344005) + F37.9 |
| Arguments | stdcall ret 8; summary:ptr@[ebp+8] (0x78-byte colony summary to fill: 0x4b4ce8 for the computer players' territory counts, a screen's own buffer otherwise); player:i32@[ebp+0xc] (player number) |
| Returns | none (eax is left as 0x44dd4f returned it, the turns to finish) |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number): player+0xc (i32 treasury), player+0xb (i8 colony-wide tax level), player+0x3a (i8 current research); 0x49915c:i16 Time Dilation known-by bits (technology 35); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number; records 0 to the territory count less 1 are visited); 0x47fb68:i16 territory count; territory+0x1d:u8 bit 0 the unusable flag (flag 0x100 of + 0x1c); territory+0x20:i8 owner; summary+0x10:u16 research points (lower 16 bits) |
| Writes | summary: all 0x78 bytes set to 0 by memset 0x45f34c, then summary+0x20 (i32 credits), summary+0x8 (i32 tax level), summary+0x14 (i32 current research), summary+0x1c (i32 turns to finish the current research), the rest by 0x43f3b8; player+0x3c:u16 research points (the lower 16 bits of summary + 0x10) |
| Random | none |
| Calls | 0x45f34c; 0x43f9c8 UnitUpkeepOfPlayer; 0x43f3b8 ColonySummaryAddTerritory; 0x44dd4f TechnologyResearchTurnsToComplete |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate; 0x4242c8 StatsBarResearchDraw; 0x4247b3 StatsBarProductionDraw; 0x4336f6 TerritoryMoraleDialogProcedure; 0x4586fe StatisticsDialogListRowDraw; 0x45aae7 ResearchDialogTechnologyDetailsShow; 0x45ac91 ResearchDialogInitialize; 0x45e209 SetTaxRatesDialogReadoutsUpdate |
| Data | none |
| Tests | T3-0x43f4b5-01 |

## What it does

Fills a colony summary for one player: it clears the summary, sets the credits to the treasury less the unit upkeep (0x43f9c8), plus 500 when the player knows Time Dilation, adds every usable territory the player owns through 0x43f3b8, then stores the tax level, the current research and its turns to finish (0x44dd4f), and writes the summed research points into the player record (+0x3c). The territory loop counts 1 to the territory count but its record pointer starts at record 0, so it visits records 0 to the count less 1.

## How it is used

Called first by the computer players' territory counts 0x4206f5 (into 0x4b4ce8), and by the screens: the status and research panel 0x4242c8, the Production part 0x4247b3, the Territory Morale dialog 0x4336f6, the Statistics screen 0x4586fe, the Research dialog 0x45aae7 and 0x45ac91, and the Set Tax Rates readouts 0x45e209. Every call also rewrites the player's research points (+0x3c).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for local_0x4); push ebx; push esi; push edi ; 0x43f4b5-0x43f4bb
ptr summary = argument 1     # the 0x78-byte colony summary to fill ; 0x43f4bc
ptr territory = 0x4f241e     # territory record 0, not record 1 (see the loop) ; 0x43f4bf
ptr player_record = 0x4ed50c + argument 2 * 0x25e     # local_0x4; signed product, lower 32 bits kept ; 0x43f4c4-0x43f4d1
call 0x45f34c(summary, 0, 0x78)     # C runtime memset (cdecl): the whole summary to 0 ; 0x43f4d4-0x43f4de
i32 upkeep = UnitUpkeepOfPlayer 0x43f9c8(argument 2)               ; 0x43f4e1-0x43f4e4
u32[summary + 0x20] = u32[player_record + 0xc] - upkeep     # credits: the treasury less the unit upkeep ; 0x43f4e9-0x43f4f1
if ((1 << (argument 2 & 31)) & sx16(i16[0x49915c])) != 0     # the player knows Time Dilation ; 0x43f4f4-0x43f507
    u32[summary + 0x20] = u32[summary + 0x20] + 500                ; 0x43f509
i32 number = 1                                                   ; 0x43f510
# the loop is tested first: the jump at 0x43f515 goes straight to the test
while number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested before each pass ; 0x43f515, 0x43f534-0x43f53d
{
    if (u8[territory + 0x1d] & 1) == 0 and sx8(i8[territory + 0x20]) == argument 2     # not an unusable slot, and owned by the player ; 0x43f517-0x43f524
        ColonySummaryAddTerritory 0x43f3b8(territory, summary)     # adds the territory to the summary ; 0x43f526-0x43f528
    number = number + 1                                          ; 0x43f52d
    territory = territory + 0x6ce     # the record pointer runs one behind the number: records 0 to count - 1 are visited ; 0x43f52e
}
u32[summary + 8] = sx8(i8[player_record + 0xb])     # the colony-wide tax level ; 0x43f53f-0x43f546
u16[player_record + 0x3c] = u16[summary + 0x10]     # the summed research points become the player's research points ; 0x43f549-0x43f550
u32[summary + 0x14] = sx8(i8[player_record + 0x3a])     # the current research ; 0x43f554-0x43f55b
u32[summary + 0x1c] = TechnologyResearchTurnsToComplete 0x44dd4f(player_record, sx8(i8[player_record + 0x3a]))     # turns to finish the current research ; 0x43f55e-0x43f56e
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8        ; 0x43f571-0x43f576
```
