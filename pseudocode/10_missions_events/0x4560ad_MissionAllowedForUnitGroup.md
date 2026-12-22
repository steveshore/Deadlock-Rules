# 0x4560ad MissionAllowedForUnitGroup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4560ad |
| Name | MissionAllowedForUnitGroup |
| Range | 0x4560ad-0x45615a 173 sha256:dee71e8e8e48216e6ba3604f0ed3005027a67dbb08ae808e8f479d70976742c4 |
| System | 10 |
| File | 10_missions_events/0x4560ad_MissionAllowedForUnitGroup.md |
| Status | written |
| Build order | 3 |
| Tracker | 1910 |
| Rules | U10 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (unit record the orders dialog is for, 0x57e9cc at the caller); mission:i32@[ebp+0xc] (mission number, list 0x4aec58); race:i32@[ebp+0x10] (race of the unit's owner) |
| Returns | i32@eax 1 when every unit of the group may take the mission (also when the unit is in neither list of its territory), 0 when one may not |
| Reads | unit+0x3c:ptr territory record; territory+0x21:i8 terrain (0 ocean); territory+0x76:ptr defenders list head; territory+0x7a:ptr invaders list head; unit+0x54:ptr next unit in the list; unit+8:u8 owner |
| Writes | none |
| Random | none |
| Calls | 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit; 0x42277d UnitListContainsUnit; 0x455cde MissionAllowedForUnit |
| Called by | 0x45615a UnitOrdersDialogControlsFill |
| Data | none |
| Tests |  |

## What it does

Tells whether a mission may be offered to a group order (spec U10): it takes the list of the unit's territory that holds the unit (defenders + 0x76 or invaders + 0x7a; the invaders when it is in both) and returns 0 as soon as a unit of that list with the same owner and the same stack category (sea categories 0x430b7a on an ocean territory, else land categories 0x430dea) may not take the mission (MissionAllowedForUnit 0x455cde, with the mission and race passed on); else 1.

## How it is used

The orders dialog filler 0x45615a calls it (0x456239) for each mission in place of MissionAllowedForUnit 0x455cde when group orders are on (0x57e9c8 not 0), with the dialog's unit 0x57e9cc and the race of its owner.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x4560ad-0x4560b5
ptr unit = argument 1     # the unit the orders dialog is for   ; 0x4560b6
i32 terrain = sx8(i8[u32[unit + 0x3c] + 0x21])     # terrain of the unit's territory, 0 ocean (local_0x4) ; 0x4560b9-0x4560c0
if terrain == 0                                                  ; 0x4560c3-0x4560c7
    i32 category = SeaStackCategoryOfUnit 0x430b7a(unit)         ; 0x4560c9-0x4560cf
else
    category = LandStackCategoryOfUnit 0x430dea(unit)            ; 0x4560d1-0x4560d2
end
i32 group_category = category     # local_0x8                ; 0x4560d7
ptr next = 0     # first unit of the list that holds the unit; none when it is in neither list ; 0x4560da
if UnitListContainsUnit 0x42277d(unit, u32[unit + 0x3c] + 0x76) != 0     # the territory's defenders ; 0x4560dc-0x4560eb
    next = u32[u32[unit + 0x3c] + 0x76]                          ; 0x4560ed-0x4560f0
end
if UnitListContainsUnit 0x42277d(unit, u32[unit + 0x3c] + 0x7a) != 0     # the territory's invaders; wins if both ; 0x4560f3-0x456102
    next = u32[u32[unit + 0x3c] + 0x7a]                          ; 0x456104-0x456107
end
if next != 0                                                     ; 0x45610a-0x45610c
    while next != 0     # tested at the end of each pass; the first pass always runs ; 0x456148-0x45614a
        ptr other = next                                         ; 0x45610e
        next = u32[other + 0x54]     # next unit of the list     ; 0x456110
        if terrain == 0                                          ; 0x456113-0x456117
            i32 other_category = SeaStackCategoryOfUnit 0x430b7a(other) ; 0x456119-0x45611f
        else
            other_category = LandStackCategoryOfUnit 0x430dea(other) ; 0x456121-0x456122
        end
        # same colony (byte + 8, owner) and same stack category: the unit itself is one of them
        if u8[other + 8] == u8[unit + 8] and other_category == group_category ; 0x456127-0x456132
            if MissionAllowedForUnit 0x455cde(other, argument 2 mission, argument 3 race) == 0 ; 0x456134-0x456142
                return 0     # one unit of the group may not take the mission ; 0x456144-0x456146
            end
        end
    end
end
return 1                                                         ; 0x45614c
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc     # returns eax ; 0x456151-0x456157
```
