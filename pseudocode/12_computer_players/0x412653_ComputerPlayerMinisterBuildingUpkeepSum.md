# 0x412653 ComputerPlayerMinisterBuildingUpkeepSum
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412653 |
| Name | ComputerPlayerMinisterBuildingUpkeepSum |
| Range | 0x412653-0x4126fe 171 sha256:7f0efe2e641c17ee8c6e85f3b5918342bad4e81b163c8d1f5662d68518f22f61 |
| System | 12 |
| File | 12_computer_players/0x412653_ComputerPlayerMinisterBuildingUpkeepSum.md |
| Status | written |
| Build order | 1 |
| Tracker | 481 |
| Rules | F33.6 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (not read); slot:ptr@[ebp+0xc] (minister slot; + 0x0 u8 its position); list:ptr@[ebp+0x10] (the colony's territory list, a ring of entries: + 0x0 territory, + 0x4 next entry) |
| Returns | i32@eax the energy upkeep of the minister's buildings, plus the upkeep rise of each one whose upgrade bar is above 0% |
| Reads | list entry + 0x0 (ptr territory), + 0x4 (ptr next entry); territory + 0x154 + 32 x square (ptr building of square 0 to 35, 0 when empty); building + 0x4 (i8 type, 0 none), + 0xe (u8 owning minister), + 0x19 + bar (u8 bar value); slot + 0x0 (u8 position); 0x4979b0:i8 building table + 0xc energy upkeep, low byte (0x4979a4 + 40 x type); 0x4979d8:i8 building table + 0x34, the energy upkeep (+ 0xc) of the next type (0x4979a4 + 40 x (type + 1)), low byte |
| Writes | none |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind |
| Called by | 0x417f4b DefenseMinisterScore; 0x4186cc CommerceMinisterScore; 0x41893e GovernmentMinisterScore; 0x41956e LaborMinisterScore; 0x419e21 TechnologyMinisterScore; 0x41b97b WarMinisterScore |
| Data | buildings.csv |
| Tests |  |

## What it does

Walks every territory of the list and each of its 36 squares; for each building whose owning minister (+ 0xe) is the slot's position, adds the type's energy upkeep and, when the building's upgrade bar (kind 0x11, ComputerPlayerBuildingBarIndexOfKind 0x412e57) is not 0, the rise to the next type's upkeep. A 2 x 2 building's pointer is held only by its anchor square (0x429069), so it is counted once.

## How it is used

The ministers' score steps use it as the start of the energy-upkeep request (spec F33.6 .297342); compare ComputerPlayerMinisterBuildingUpkeepRiseLargest 0x4126fe, which walks the same way.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x412653-0x41265b
# argument 1 (player) is not read
ptr list_start = argument 3; ptr entry = argument 3     # the colony's territory list (callers pass 0x4b4d60): a ring of entries, + 0x0 territory, + 0x4 next entry ; 0x41265c-0x41265f
i32 upkeep_total = 0                                             ; 0x412662
while entry != list_start     # tested at the end of each pass; the first pass always runs (entry is kept in argument 3) ; 0x4126ea-0x4126ed
    ptr territory = u32[entry + 0x0]                             ; 0x412664-0x412669
    i32 square = 0                                               ; 0x41266c
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4126d9-0x4126dc
        ptr building = u32[territory + 0x154 + square * 32]     # building anchored on the square, 0 when empty; a 2 x 2 building is held only by its anchor square (0x429069), so it is met once ; 0x41266e-0x412676
        if building != 0 and u8[building + 0x4] != 0 and u8[argument 2 + 0x0] == u8[building + 0xe]     # a building whose type is set and whose owning minister is the slot's position ; 0x41267d-0x41268f
            i32 type = sx8(i8[building + 0x4])                   ; 0x412691
            upkeep_total = upkeep_total + sx8(i8[0x4979b0 + type * 40])     # building table + 0xc energy upkeep of the type ; 0x412695-0x4126a0
            i32 bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0x11)     # its upgrade bar, -1 when none ; 0x4126a2-0x4126a5
            if bar != -1 and u8[building + 0x19 + bar] != 0     # upgrade bar above 0% ; 0x4126aa-0x4126b4
                i32 next_upkeep = sx8(i8[0x4979d8 + type * 40])     # building table + 0x34: energy upkeep (+ 0xc) of the next type, type + 1 ; 0x4126b6-0x4126bd
                i32 own_upkeep = sx8(i8[0x4979b0 + type * 40])   ; 0x4126c5-0x4126cc
                upkeep_total = upkeep_total + (next_upkeep - own_upkeep)     # the upkeep rise of the upgrade ; 0x4126d4-0x4126d6
            end
        end
        square = square + 1                                      ; 0x4126d8
    end
    entry = u32[entry + 0x4]     # next entry ; 0x4126de-0x4126e7
end
return upkeep_total                                              ; 0x4126f3
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x4126f5-0x4126fb
```
