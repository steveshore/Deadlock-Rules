# 0x430f04 UnitCountsByStackCategoryInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430f04 |
| Name | UnitCountsByStackCategoryInTerritory |
| Range | 0x430f04-0x430fb5 177 sha256:0c72dbb38c30ddb03c399e7162e5ef64b4d332ecdc966cc9d7fa6e4c6038d50a |
| System | 12 |
| File | 12_computer_players/0x430f04_UnitCountsByStackCategoryInTerritory.md |
| Status | written |
| Build order | 1 |
| Tracker | 1053 |
| Rules | F33.15 + F23.6 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); invaders:ptr@[ebp+0xc] (i32 counts by stack category 0 to 3 of units whose owner does not own the territory; added to, not cleared); defenders:ptr@[ebp+0x10] (i32 counts by stack category 0 to 3 of units of the territory's owner; added to, not cleared) |
| Returns | i32@eax the selected unit's place in its category: the count of that category before it was added (0 when the selected unit is not counted here, the same as when it is first) |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the address is used as a number); 0x571d9e:end of the unit records (the address is used as a number); 0x4dd920:u32 local player; 0x4d1d14:u32 developer see-all switch; 0x4d1e70:ptr selected unit; unit + 2 (u8 bit 0 covert hit mark), + 6 (i8 unit type, 0 = empty record), + 8 (i8 owner), + 0x38 (ptr territory where it started the turn), + 0x3c (ptr current territory); territory + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x66 + player (i8 seen level of each player) |
| Writes | invaders[0..3] and defenders[0..3] (i32, one added per unit counted) |
| Random | none |
| Calls | 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit |
| Called by | 0x41684e ComputerTaskForceSpyAction; 0x430fb5 WorldMapViewSelectedUnitIconRedraw; 0x43122f WorldMapViewTerritoryUnitIconsDraw |
| Data | none |
| Tests |  |

## What it does

Counts the units in a territory as the local player sees them, by stack category (SeaStackCategoryOfUnit 0x430b7a on an ocean, LandStackCategoryOfUnit 0x430dea on land), into the defenders' counts when the unit's owner owns the territory and the invaders' counts otherwise. The local player's own units count where they are now (+ 0x3c); another player's unit counts at the territory where it started the turn (+ 0x38), only when that territory's seen level for the local player is 2 or more and the unit has no covert hit mark (unit + 2 bit 0) or the developer see-all switch is on; it returns the selected unit's place among the counted units of its category.

## How it is used

The territory unit icons 0x43122f (UI U4) and 0x430fb5 (for the selected unit's current territory) use the counts and the place; the computer players' Spy step 0x41684e (F33.15 .332263) sums the defenders' categories 1 to 3 as the Mechanical Sabotage value, so a computer player counts the units the local player sees.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x430f04-0x430f09
ptr territory = argument 1                                       ; 0x430f0a
i32 selected_index = 0                                           ; 0x430f0d
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes        ; 0x430f0f
while unit < 0x571d9e (unsigned)     # end of the unit records; 0x430f14 jumps to the test first ; 0x430f14, 0x430fa0-0x430fa6
    if u8[unit + 6] != 0     # unit type 0: empty record         ; 0x430f19-0x430f1d
        u32 shown = sx8(i8[unit + 8]) == u32[0x4dd920] and territory == ptr[unit + 0x3c]     # the local player's own unit, in its current territory ; 0x430f1f-0x430f2e
        if shown == 0 and sx8(i8[unit + 8]) != u32[0x4dd920] and territory == ptr[unit + 0x38]     # another player's unit, at the territory where it started the turn ; 0x430f30-0x430f3f
            if (u8[unit + 2] & 1 == 0 or u32[0x4d1d14] != 0) and sx8(i8[territory + 0x66 + u32[0x4dd920]]) >= 2 (signed), shown = 1     # covert hit mark clear or the developer see-all switch on; the local player's seen level 2 or more ; 0x430f41-0x430f5d
        end
        if shown != 0     # the branches at 0x430f2e, 0x430f3f and 0x430f45-0x430f5d skip to 0x430f9d when not shown ; 0x430f5d
            if u8[territory + 0x21] == 0     # terrain 0: ocean  ; 0x430f5f-0x430f63
                i32 category = SeaStackCategoryOfUnit 0x430b7a(unit)     # 0 to 3 ; 0x430f65-0x430f6b
            else
                category = LandStackCategoryOfUnit 0x430dea(unit)     # 0 to 3 ; 0x430f6d-0x430f6e
            end
            if u8[territory + 0x20] == u8[unit + 8]     # the unit's owner owns the territory ; 0x430f73-0x430f79
                i32 old_count = i32[argument 3 + category * 4]     # defenders' counts ; 0x430f7b-0x430f7e
                i32[argument 3 + category * 4] = old_count + 1   ; 0x430f81-0x430f86
            else
                old_count = i32[argument 2 + category * 4]     # invaders' counts ; 0x430f88-0x430f8b
                i32[argument 2 + category * 4] = old_count + 1   ; 0x430f8e-0x430f91
            end
            if unit == ptr[0x4d1e70], selected_index = old_count     # the selected unit: its place among the counted units of its category ; 0x430f93-0x430f9b
        end
    end
    unit = unit + 0x5c                                           ; 0x430f9d
end
return selected_index                                            ; 0x430fac
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x430fae-0x430fb2
```
