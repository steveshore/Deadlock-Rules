# 0x43fa9a EnergyNeedOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fa9a |
| Name | EnergyNeedOfTerritory |
| Range | 0x43fa9a-0x43fb03 105 sha256:98fe70385822a9cc44bcd29354ea049c919d36caca1cabe5cbcf5b7c94077d7e |
| System | 4 |
| File | 04_economy/0x43fa9a_EnergyNeedOfTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1354 |
| Rules | Formulas 5 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the energy need: the sum of the energy upkeep of the working buildings |
| Reads | 0x4979b0:i8 building table energy upkeep (table 0x4979a4 + 0xc, 40-byte records); territory + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 2 (u8 flags, bit 0x4 switched on), + 4 (i8 type), + 0x14 (u16 labor left) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43f3b8 ColonySummaryAddTerritory; 0x43fb19 FoodAndEnergyNeedsRecord; 0x43fc2b UseEnergyInAllTerritories |
| Data | buildings.csv |
| Tests | T3-0x43fa9a-01 |

## What it does

Gives a territory's energy need (spec Formulas 5): for each of its 36 squares, in order, whose building pointer (square + 0x14) is set, it adds the building type's energy upkeep (building table byte 12, signed) when the building is finished (labor left, building + 0x14, is 0) and switched on (flags byte + 2, bit 4). Only the anchor square of a 2 x 2 building holds the pointer (0x429057), so each building counts once. The sum is 32-bit; no limit.

## How it is used

Called by economy call 6, 0x43fb19 (records each territory's food and energy need), and economy call 9, 0x43fc2b (energy used and the supply %, never below 50) (Formulas 5, F23.5), and by the computer players' territory summary 0x43f3b8 (F33.15).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43fa9a-0x43fa9d
ptr territory = argument 1                                       ; 0x43fa9e
i32 square = 0                                                   ; 0x43faa1
i32 need = 0                                                     ; 0x43faa3
loop: if ptr[territory + square * 32 + 0x154] != 0     # the square has a building ; 0x43faa5-0x43fab2
    ptr building = ptr[territory + square * 32 + 0x154]          ; 0x43fab4-0x43fab9
    if u16[building + 0x14] == 0     # finished: no labor left   ; 0x43fac0-0x43fac5
        if u8[ptr[territory + square * 32 + 0x154] + 2] & 4 != 0     # switched on ; 0x43fac7-0x43fad7
            need = need + sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40])     # building table energy upkeep ; 0x43fad9-0x43faf4
        end
    end
end
square = square + 1                                              ; 0x43faf6
if square < 36 (signed), go to loop                              ; 0x43faf7-0x43fafa
return need                                                      ; 0x43fafc
frame pop ebx; pop ebp; ret 4                                    ; 0x43fafe-0x43fb00
```
