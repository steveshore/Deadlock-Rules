# 0x415d98 ComputerPlayerFinishedBuildingOfFamilyFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415d98 |
| Name | ComputerPlayerFinishedBuildingOfFamilyFind |
| Range | 0x415d98-0x415de6 78 sha256:aedf9f950f0430abdd29e4feff2ab81b4d352ba092e22f683107f6430b5b4efc |
| System | 12 |
| File | 12_computer_players/0x415d98_ComputerPlayerFinishedBuildingOfFamilyFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 536 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; family:i32@[ebp+8] (building family); list:ptr@[ebp+0xc] (the colony's territory list, a ring of nodes: + 0 territory record pointer, + 4 next node; 0x4b4d60 as called); territory_out:ptr@[ebp+0x10] (32-bit place for the territory record pointer) |
| Returns | ptr@eax the first finished building record of the family, or 0 when there is none |
| Reads | list node + 0 (territory record pointer) and + 4 (next node); territory+0x154:ptr building record of each of the 36 slots, 32 bytes each (0 none); building+0x5:i8 family; building+0x14:u16 labor left |
| Writes | territory_out (the territory record pointer of each list node in turn; on success the territory holding the building, else the last territory of the list) |
| Random | none |
| Calls | none |
| Called by | 0x41609e ComputerPlayerBuildUpUnitQueue |
| Data | none |
| Tests |  |

## What it does

Finds the colony's first finished building (no labor left) of a family, searching the territories in list order and each one's 36 slots in grid order, and gives it with its territory; 0 when there is none.

## How it is used

Called by the unit queueing 0x41609e (at 0x416149) with the family for the unit's class and the list 0x4b4d60.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x415d98-0x415d9d
ptr territory_out = argument 3                                   ; 0x415d9e
ptr node = argument 2     # the territory list: a ring of nodes, + 0 territory record pointer, + 4 next node ; 0x415da1
ptr first_node = node     # local_0x4                            ; 0x415da4
while node != first_node     # tested at the end of each pass; the first pass always runs ; 0x415dd8-0x415ddb
    u32[territory_out] = u32[node + 0]     # the territory being searched ; 0x415da7-0x415da9
    i32 slot = 0                                                 ; 0x415dab
    while slot < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415dd0-0x415dd3
        ptr building = u32[u32[territory_out] + slot * 0x20 + 0x154]     # the slot's building record, 0 none ; 0x415dad-0x415db4
        if building != 0                                         ; 0x415dbb-0x415dbd
            if sx8(i8[building + 5]) == argument 1     # the building's family ; 0x415dbf-0x415dc6
                if u16[building + 0x14] == 0, return building     # no labor left: finished; jumps to the frame exit with building in eax ; 0x415dc8-0x415dcd
            end
        end
        slot = slot + 1                                          ; 0x415dcf
    end
    node = u32[node + 4]     # next node                         ; 0x415dd5
end
return 0     # none found; territory_out keeps the last territory of the list ; 0x415ddd
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0xc                ; 0x415ddf-0x415de3
```
