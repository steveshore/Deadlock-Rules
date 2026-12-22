# 0x43fb62 EatFoodInAllTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fb62 |
| Name | EatFoodInAllTerritories |
| Range | 0x43fb62-0x43fc2b 201 sha256:71eb4c3070633dd59417cf062c6f36e067ebff6596509d87a1304faefdd2a9c7 |
| System | 4 |
| File | 04_economy/0x43fb62_EatFoodInAllTerritories.md |
| Status | written |
| Build order | 8 |
| Tracker | 1357;228 |
| Rules | Formulas 5; F23.5 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x47fb68:i16 territory count; territory + 0x1a (i16 territory number), + 0x20 (i8 owner), + 0x29 (i8 starvation counter), + 0x3e (i32 food stock) |
| Writes | territory + 0x3e (i32 food stock), + 0x29 (i8 starvation counter, 0 to 7), for territory records 0 to the count |
| Random | none |
| Calls | 0x43fb03 FoodNeedOfTerritory; 0x437118 EventMessagePostWithLogValues |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Economy call 8 "L-7" (spec Formulas 5, F23.5): for every territory record from record 0 through the territory count, the territory eats the smaller of its food stock (+ 0x3e) and its food need (population / 100, 0x43fb03); only the low 16 bits of that amount, sign-extended, are taken from the stock. When the stock was below the need the starvation counter (+ 0x29) goes up 1 to at most 7, and on reaching 1 the owner gets message 43 (0x437118); otherwise the counter goes down 1 to at least 0.

## How it is used

Its only caller is the economy step 0x4404a9, at 0x440585 (call 8, after the automatic shipping of L-6). The counter is read later for the morale penalty (table 0x47f98c, 0x43fe07).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx, esi, edi ; 0x43fb62-0x43fb6a
ptr need_slot = address of local_0x4     # holds the food need   ; 0x43fb6b
ptr lowered_slot = address of local_0x10     # holds counter - 1 ; 0x43fb6e
ptr territory = 0x4f241e     # territory record 0                ; 0x43fb71
go to test                                                       ; 0x43fb76
loop: i32 food_need = call 0x43fb03(territory)     # population / 100, kept in local_0x4 ; 0x43fb7b-0x43fb81
i32 eaten = i32[territory + 0x3e]     # food stock; the smaller of stock and need: ; 0x43fb83
if eaten >= food_need (signed), eaten = food_need                ; 0x43fb86-0x43fb91
i32[territory + 0x3e] = i32[territory + 0x3e] - sx16(trunc16(eaten))     # only the low 16 bits of eaten, sign-extended ; 0x43fb93-0x43fb96
if eaten < food_need (signed)     # food ran out                 ; 0x43fb99-0x43fb9b
    i32 raised = sx8(i8[territory + 0x29]) + 1     # starvation counter + 1, kept in local_0x8 ; 0x43fb9d-0x43fba2
    if raised > 7 (signed), raised = 7     # 7 kept in local_0xc ; 0x43fba5-0x43fbbc
    i8[territory + 0x29] = trunc8(raised)                        ; 0x43fbbe
    if sx8(i8[territory + 0x29]) == 1     # first starving turn  ; 0x43fbc1-0x43fbc6
        EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 43, territory, 0, 0, 0, sx16(i16[territory + 0x1a]), 0)     # post message 43 to the owner; log fields +8 = territory number, +0xc = 0 ; 0x43fbc8-0x43fbe2
    end
else
    i32 lowered = sx8(i8[territory + 0x29]) - 1     # kept in local_0x10 ; 0x43fbe4-0x43fbe9
    if lowered < 0 (signed), lowered = 0     # 0 kept in local_0x14 ; 0x43fbeb-0x43fbfe
    i8[territory + 0x29] = trunc8(lowered)                       ; 0x43fc00
end
territory = territory + 0x6ce                                    ; 0x43fc03
test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # through the last territory ; 0x43fc09-0x43fc1e
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret             ; 0x43fc24-0x43fc2a
```
