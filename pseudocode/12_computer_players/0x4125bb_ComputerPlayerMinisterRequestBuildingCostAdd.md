# 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4125bb |
| Name | ComputerPlayerMinisterRequestBuildingCostAdd |
| Range | 0x4125bb-0x412616 91 sha256:b654b8c9b72dd5417805b50f47ed28fe7e3d7b0755466fa09944d5ebdd6ca5d2 |
| System | 12 |
| File | 12_computer_players/0x4125bb_ComputerPlayerMinisterRequestBuildingCostAdd.md |
| Status | written |
| Build order | 2 |
| Tracker | 479 |
| Rules | F33.6 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the minister's slot); type:i32@[ebp+0x10] (building type) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number, passed to PriceOfBuildingType); price + 4 + 4 x k (low 16 bits of the amount of resource k, k 0 to 10, from the local price block); slot + 0x40:u16 upkeep request start value; slot + 0x3c:u16 upkeep request; 0x4979b0:i8 building table + 0xc energy upkeep, low byte (0x4979a4 + 40 x type) |
| Writes | slot + 0x26 + 2 x k (u16 requested amount of resource k, k 0 to 10, 16-bit, wraps); slot + 0x3c:u16 upkeep request (16-bit, wraps) |
| Random | none |
| Calls | 0x4295cd PriceOfBuildingType |
| Called by | 0x417f4b DefenseMinisterScore; 0x4181ad CommerceMinisterBuildingListChoose; 0x41893e GovernmentMinisterScore; 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet; 0x418d21 LaborMinisterHousingWanted; 0x41956e LaborMinisterScore; 0x419e21 TechnologyMinisterScore; 0x41b97b WarMinisterScore |
| Data | buildings.csv |
| Tests |  |

## What it does

Adds the price of one building of the type (PriceOfBuildingType 0x4295cd) to the minister's request: for each of the 11 resources the low 16 bits of its amount are added to the slot's 16-bit requested value (+ 0x26 + 2 x resource); then, while the upkeep request (+ 0x3c) still equals its start value (+ 0x40), the type's energy upkeep (building table byte + 0xc, sign-extended) is added to it (spec F33.6 .297342).

## How it is used

Used by all six ministers for the building type each wants: Defense score 0x417f4b (the type kept at slot + 0x44), Commerce choice 0x4181ad, Government score 0x41893e, Labor's territory step 0x418b83, 0x418d21 and score 0x41956e, Technology score 0x419e21, War score 0x41b97b.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi ; 0x4125bb-0x4125c2
i32 type = argument 3     # building type                    ; 0x4125c3
ptr slot = argument 2     # the minister's slot              ; 0x4125c6
# price is the local block of 13 32-bit numbers at [ebp - 0x34]: + 0 labor, + 4 + 4 x k resource k (k 0 to 10), + 0x30 technology needed
PriceOfBuildingType 0x4295cd(0x4ed50c + argument 1 * 0x25e, type, 1, address of price)     # player record (signed product, lower 32 bits kept); terrain argument 1, never read ; 0x4125c9-0x4125de
i32 resource = 0                                             ; 0x4125e3
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4125f0-0x4125f3
    u16 amount = u16[price + 4 + resource * 4]     # low 16 bits of the amount ; 0x4125e5
    u16[slot + 0x26 + resource * 2] = trunc16(u16[slot + 0x26 + resource * 2] + amount)     # requested amount of resource, 16-bit, wraps ; 0x4125ea
    resource = resource + 1                                  ; 0x4125ef
end
if u16[slot + 0x40] == u16[slot + 0x3c]     # the upkeep request is still at its start value ; 0x4125f5-0x4125fd
    i32 upkeep = sx8(i8[0x4979b0 + type * 40])     # building table + 0xc energy upkeep, low byte; type * 5 * 8 ; 0x4125ff-0x412602
    u16[slot + 0x3c] = trunc16(u16[slot + 0x3c] + trunc16(upkeep))     # upkeep request, 16-bit, wraps ; 0x41260a
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc       ; 0x41260e-0x412613
```
