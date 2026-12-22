# 0x418a68 LaborMinisterFoodNeedOfColony
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418a68 |
| Name | LaborMinisterFoodNeedOfColony |
| Range | 0x418a68-0x418a96 46 sha256:b9ff11d3e0a704bc8d420f685e1b945105e372595e1b92e9cffbd1c97a1f68f2 |
| System | 12 |
| File | 12_computer_players/0x418a68_LaborMinisterFoodNeedOfColony.md |
| Status | written |
| Build order | 1 |
| Tracker | 591 |
| Rules | F33.13 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number; never read); list:ptr@[ebp+0xc] (first entry of the colony's territory list ring; every caller passes 0x4b4d60) |
| Returns | i32@eax the sum over the list's territories of colonists / 100 (FoodNeedOfTerritory 0x43fb03); the sum wraps at 32 bits |
| Reads | list entries: + 0 (ptr territory), + 4 (ptr next entry) |
| Writes | none |
| Random | none |
| Calls | 0x43fb03 FoodNeedOfTerritory |
| Called by | 0x41956e LaborMinisterScore; 0x419696 LaborMinisterOrders; 0x41970e LaborMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

Sums the food need (colonists / 100, 0x43fb03) of every territory on the territory list ring it is given: the Labor minister's food need, what the colony eats in a turn (F33.13 .308430).

## How it is used

Called by the Labor minister's score 0x41956e, orders 0x419696 and follow-up 0x41970e, each with 0x4b4d60, which store the result at 0x4b5878.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x418a68-0x418a6e
# argument 1 (player number) is never read
ptr entry = argument 2     # the colony's territory list ring (10-byte entries: + 0 territory, + 4 next entry) ; 0x418a6f
ptr first_entry = entry                                          ; 0x418a72
i32 food_need = 0                                                ; 0x418a74
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x418a88-0x418a8a
    ptr territory = u32[entry + 0]     # kept at [ebp - 4]       ; 0x418a76-0x418a78
    food_need = food_need + FoodNeedOfTerritory 0x43fb03(territory)     # colonists / 100; the sum wraps ; 0x418a7b-0x418a83
    entry = u32[entry + 4]     # next entry                      ; 0x418a85
end
return food_need                                                 ; 0x418a8c
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8         ; 0x418a8e-0x418a93
```
