# 0x43f3b8 ColonySummaryAddTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f3b8 |
| Name | ColonySummaryAddTerritory |
| Range | 0x43f3b8-0x43f4b5 253 sha256:e9f95ff44ade8ad85c0ac564a76be77e39972c5aa51cd068142ff6781cfde78b |
| System | 12 |
| File | 12_computer_players/0x43f3b8_ColonySummaryAddTerritory.md |
| Status | written |
| Build order | 15 |
| Tracker | 1345 |
| Rules | F33.15 (.344005); F23.5 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); summary:ptr@[ebp+0xc] (0x78-byte colony summary that the territory's figures are added to) |
| Returns | none (eax is left as 11, the end of the resource loop) |
| Reads | 0x4dd920:u32 local player; 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: the owner's record, or the local player's when the owner is -1, is passed to 0x43f5dc); 0x49915c:i16 Time Dilation known-by bits (technology 35); territory+0x20:i8 owner; territory+0x21:u8 terrain (0 ocean); territory+0x30:i16 colonists; territory+0x2a:i16 this turn's trade; territory+0x2e:i16 research points; territory+0x3a+4r:i32 stock of resource r (1 to 10); territory+0x69c+4r:i32 forecast of resource r; territory+0x670+4r:i32 wanted level of resource r; the summary fields it adds to |
| Writes | territory+0x670:11 x u32 wanted levels, set to 0 by memset 0x45f34c (then refilled by 0x43f2f2); territory+0x69c:11 x u32 forecast values, set to 0 by memset 0x45f34c (then refilled by 0x42a312); summary+0:u32 territories counted (+ 1); summary+4:i32 colonists; summary+0xc:i32 tax income; summary+0x10:i32 research points; summary+0x20:i32 credits (+ the trade); summary+0x20:i32 stock of resource r at + 4r (1 to 10); summary+0x4c:i32 net change of resource r at + 4r (food + 0x50 and energy + 0x54 also less the needs) |
| Random | none |
| Calls | 0x45f34c; 0x43f5dc TaxOfTerritory; 0x43fb03 FoodNeedOfTerritory; 0x43fa9a EnergyNeedOfTerritory; 0x42a312 TerritoryProductionBarsApply; 0x43f2f2 WantedLevelsAddMissingSiteMaterials |
| Called by | 0x41f9a0 ComputerPlayerRegionRecordsCount; 0x43f4b5 ColonySummaryBuild; 0x4586fe StatisticsDialogListRowDraw |
| Data | none |
| Tests | T3-0x43f3b8-01 |

## What it does

Adds one territory to a colony summary: it clears and recomputes the territory's forecast (+0x69c, territory production 0x42a312 as a forecast, passes 1 and 2) and wanted levels (+0x670, 0x43f2f2), then adds 1 to the territory count and the territory's colonists, tax (0x43f5dc), trade (into the credits), research points and the stocks of resources 1 to 10, and to each resource's net change its forecast less its wanted level, less the food and energy needs for food and energy, plus 100 per resource when the territory is land with colonists and its owner knows Time Dilation. All sums are 32-bit and wrap.

## How it is used

Called per territory by the colony summary ColonySummaryBuild 0x43f4b5, by 0x41f9a0 for every territory in use (with a summary of its own, so every territory's forecast and wanted levels are recomputed whoever owns it), and by the Statistics screen 0x4586fe for a single territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x43f3b8-0x43f3bd
ptr summary = argument 2     # the 0x78-byte colony summary being filled ; 0x43f3be
ptr territory = argument 1                                       ; 0x43f3c1
ptr owner_record = 0x4ed50c + i32[0x4dd920] * 0x25e     # the local player's record (signed product, lower 32 bits kept) ; 0x43f3c4-0x43f3ce
if sx8(i8[territory + 0x20]) + 1 != 0     # the owner is not -1 ; 0x43f3d4-0x43f3d9
    owner_record = 0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e     # the owner's player record (signed product, lower 32 bits kept) ; 0x43f3db-0x43f3e5
call 0x45f34c(territory + 0x670, 0, 0x2c)     # C runtime memset (cdecl): the 11 wanted levels to 0 ; 0x43f3eb-0x43f3fb
call 0x45f34c(territory + 0x69c, 0, 0x2c)     # C runtime memset (cdecl): the 11 forecast 32-bit values to 0 (TerritoryProductionBarsApply 0x42a312 adds each pass 1 sum to them as its low 16 bits, signed, 0x42a7dc-0x42a7e4) ; 0x43f3fe-0x43f40e
u32[summary + 0] = u32[summary + 0] + 1     # territories counted ; 0x43f411
u32[summary + 4] = u32[summary + 4] + sx16(i16[territory + 0x30])     # colonists ; 0x43f413-0x43f417
u32[summary + 0xc] = u32[summary + 0xc] + TaxOfTerritory 0x43f5dc(owner_record, territory)     # tax income ; 0x43f41a-0x43f421
u32[summary + 0x50] = u32[summary + 0x50] - FoodNeedOfTerritory 0x43fb03(territory)     # net change of food (resource 1) ; 0x43f424-0x43f42a
u32[summary + 0x54] = u32[summary + 0x54] - EnergyNeedOfTerritory 0x43fa9a(territory)     # net change of energy (resource 2) ; 0x43f42d-0x43f433
TerritoryProductionBarsApply 0x42a312(territory, 0, 1)     # territory production as a forecast only (second argument 0), pass 1: fills the forecast + 0x69c ; 0x43f436-0x43f43b
TerritoryProductionBarsApply 0x42a312(territory, 0, 2)     # the same, pass 2 ; 0x43f440-0x43f445
WantedLevelsAddMissingSiteMaterials 0x43f2f2(territory)     # the building sites' missing materials into the wanted levels + 0x670 ; 0x43f44a-0x43f44b
u32[summary + 0x20] = u32[summary + 0x20] + sx16(i16[territory + 0x2a])     # credits += this turn's trade ; 0x43f450-0x43f454
u32[summary + 0x10] = u32[summary + 0x10] + sx16(i16[territory + 0x2e])     # research points ; 0x43f457-0x43f45b
i32 resource = 1                                                 ; 0x43f45e
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs; resources 1 to 10 ; 0x43f4a9-0x43f4ac
{
    u32[summary + 0x20 + resource * 4] = u32[summary + 0x20 + resource * 4] + u32[territory + 0x3a + resource * 4]     # stock ; 0x43f463-0x43f467
    u32[summary + 0x4c + resource * 4] = u32[summary + 0x4c + resource * 4] + u32[territory + 0x69c + resource * 4]     # net change += forecast ; 0x43f46b-0x43f472
    u32[summary + 0x4c + resource * 4] = u32[summary + 0x4c + resource * 4] - u32[territory + 0x670 + resource * 4]     # net change -= wanted level ; 0x43f476-0x43f47d
    if u8[territory + 0x21] != 0 and u16[territory + 0x30] != 0     # land (terrain not 0, ocean), with colonists ; 0x43f481-0x43f48c
        if ((1 << (u8[territory + 0x20] & 31)) & sx16(i16[0x49915c])) != 0     # the owner knows Time Dilation (the shift uses the low 5 bits of the owner byte) ; 0x43f48e-0x43f4a1
            u32[summary + 0x4c + resource * 4] = u32[summary + 0x4c + resource * 4] + 100 ; 0x43f4a3
    resource = resource + 1                                      ; 0x43f4a8
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                ; 0x43f4ae-0x43f4b2
```
