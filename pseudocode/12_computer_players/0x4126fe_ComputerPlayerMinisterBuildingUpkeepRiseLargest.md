# 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4126fe |
| Name | ComputerPlayerMinisterBuildingUpkeepRiseLargest |
| Range | 0x4126fe-0x412795 151 sha256:134eab5867b6434fc3246efb56ed3b4192efd21fa2115726c3cef46aec5e34cd |
| System | 12 |
| File | 12_computer_players/0x4126fe_ComputerPlayerMinisterBuildingUpkeepRiseLargest.md |
| Status | written |
| Build order | 1 |
| Tracker | 482 |
| Rules | F33.6 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (not read); slot:ptr@[ebp+0xc] (minister slot; + 0x0 u8 its position); list:ptr@[ebp+0x10] (the colony's territory list, a ring of entries: + 0x0 territory, + 0x4 next entry) |
| Returns | i32@eax the largest upkeep rise among the minister's buildings with an upgrade bar not at 100% (0 when none is above 0) |
| Reads | list entry + 0x0 (ptr territory), + 0x4 (ptr next entry); territory + 0x154 + 32 x square (ptr building of square 0 to 35, 0 when empty); building + 0x4 (i8 type, 0 none), + 0xe (u8 owning minister), + 0x19 + bar (i8 bar value); slot + 0x0 (u8 position); 0x4979b0:i8 building table + 0xc energy upkeep, low byte (0x4979a4 + 40 x type); 0x4979d8:i8 building table + 0x34, the energy upkeep (+ 0xc) of the next type (0x4979a4 + 40 x (type + 1)), low byte |
| Writes | none |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind |
| Called by | 0x417f4b DefenseMinisterScore; 0x4186cc CommerceMinisterScore; 0x41956e LaborMinisterScore; 0x419e21 TechnologyMinisterScore; 0x41b97b WarMinisterScore |
| Data | buildings.csv |
| Tests |  |

## What it does

Walks the list's territories and their 36 squares as ComputerPlayerMinisterBuildingUpkeepSum 0x412653 does and, over the minister's buildings that have an upgrade bar (kind 0x11) whose value is not 100 (0% counts), returns the largest rise from the type's energy upkeep to the next type's; it starts at 0 and takes only a strictly larger rise, so the result is never below 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x4126fe-0x412706
# argument 1 (player) is not read
ptr entry = argument 3     # the colony's territory list (callers pass 0x4b4d60): a ring of entries, + 0x0 territory, + 0x4 next entry ; 0x412707
ptr list_start = entry                                           ; 0x41270a
i32 largest_rise = 0                                             ; 0x41270d-0x41270f
while entry != list_start     # tested at the end of each pass; the first pass always runs ; 0x412784-0x412787
    ptr territory = u32[entry + 0x0]                             ; 0x412712-0x412714
    i32 square = 0                                               ; 0x412717
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41277c-0x41277f
        ptr building = u32[territory + 0x154 + square * 32]     # building of the square, 0 when empty ; 0x412719-0x412721
        if building != 0 and u8[building + 0x4] != 0 and u8[argument 2 + 0x0] == u8[building + 0xe]     # a building whose type is set and whose owning minister is the slot's position ; 0x412728-0x41273a
            i32 bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0x11)     # its upgrade bar, -1 when none ; 0x41273c-0x41273f
            if bar != -1 and sx8(i8[building + 0x19 + bar]) != 100     # upgrade bar not at 100% (0% counts) ; 0x412744-0x412751
                i32 type = sx8(i8[building + 0x4])               ; 0x412753
                i32 next_upkeep = sx8(i8[0x4979d8 + type * 40])     # building table + 0x34: energy upkeep (+ 0xc) of the next type, type + 1 ; 0x412757-0x41275a
                i32 own_upkeep = sx8(i8[0x4979b0 + type * 40])     # building table + 0xc energy upkeep ; 0x412762-0x412769
                i32 rise = next_upkeep - own_upkeep              ; 0x412771
                if rise > largest_rise (signed)                  ; 0x412773-0x412776
                    largest_rise = rise                          ; 0x412778
                end
            end
        end
        square = square + 1                                      ; 0x41277b
    end
    entry = u32[entry + 0x4]     # next entry ; 0x412781
end
return largest_rise                                              ; 0x412789
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc  ; 0x41278c-0x412792
```
