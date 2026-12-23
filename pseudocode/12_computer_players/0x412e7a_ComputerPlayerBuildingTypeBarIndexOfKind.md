# 0x412e7a ComputerPlayerBuildingTypeBarIndexOfKind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412e7a |
| Name | ComputerPlayerBuildingTypeBarIndexOfKind |
| Range | 0x412e7a-0x412ea9 47 sha256:6654fd4f1ea55e843fa9217944afb78e516876ad12f860dfb91716740894d796 |
| System | 12 |
| File | 12_computer_players/0x412e7a_ComputerPlayerBuildingTypeBarIndexOfKind.md |
| Status | written |
| Build order | 0 |
| Tracker | 490 |
| Rules |  |
| Arguments | stdcall ret 8; type:i32@[ebp+8] (building type); kind:i32@[ebp+0xc] (bar kind code, for example 0xc food) |
| Returns | i32@eax index 0 to 4 of the first of the type's default bars whose kind code is kind, else -1 |
| Reads | 0x4979a4 building table, 40 bytes per type: type record + 0x18 to + 0x1c:i8 default bar kind codes of bars 0-4 |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x418a96 LaborMinisterFoodOutputOfFarms; 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet |
| Data | buildings.csv |
| Tests |  |

## What it does

Gives the index (0 to 4) of the first of the building type's default bars (building table + 0x18 to + 0x1c) whose kind code equals the one asked for, or -1 when none does; the type-table twin of ComputerPlayerBuildingBarIndexOfKind 0x412e57.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x412e7a-0x412e7d
i32 kind = argument 2     # bar kind code wanted                 ; 0x412e7e
i32 type = argument 1     # building type                        ; 0x412e81
ptr type_record = 0x4979a4 + type * 40     # building table, 40 bytes per type (type << 3 wraps, then x 5) ; 0x412e84-0x412e8a
i32 index = 0                                                    ; 0x412e90
while index < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412e9c-0x412e9f
    if sx8(i8[type_record + 0x18 + index]) == kind, go to done     # default bar codes of bars 0-4 at +0x18 to +0x1c ; 0x412e92-0x412e99
    index = index + 1                                            ; 0x412e9b
end
index = -1     # no bar of that kind                             ; 0x412ea1
done: return index     # in eax ; 0x412ea4
frame pop ebx; pop ebp; ret 8 ; 0x412ea4-0x412ea6
```
