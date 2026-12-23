# 0x412e57 ComputerPlayerBuildingBarIndexOfKind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412e57 |
| Name | ComputerPlayerBuildingBarIndexOfKind |
| Range | 0x412e57-0x412e7a 35 sha256:66ce28127f7bd33e43eb68c0c12e2d5873945d44ce078cd14514854804178e3f |
| System | 12 |
| File | 12_computer_players/0x412e57_ComputerPlayerBuildingBarIndexOfKind.md |
| Status | written |
| Build order | 0 |
| Tracker | 489 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; building:ptr@[ebp+8] (building record); kind:i32@[ebp+0xc] (bar kind code, for example 0xc food, 0x11 upgrade) |
| Returns | i32@eax index 0 to 4 of the first of the building's bars whose kind code is kind, else -1 |
| Reads | building + 0x1e to + 0x22:i8 bar kind codes of bars 0-4 |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest; 0x4129a9 ComputerPlayerBuildingWithLargestWorkerGain; 0x414602 ComputerPlayerColonyOutputOfBarKind; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x41731a; 0x417361; 0x417493; 0x417800 ComputerPlayerOpeningScriptRun; 0x41844c CommerceMinisterBarSharesSet; 0x41885d GovernmentMinisterBarSharesWorkOutUnused; 0x418f43 LaborMinisterBuildingsStaff; 0x4192ff LaborMinisterBarSharesSet; 0x419b33 TechnologyMinisterBarSharesSet; 0x41afa1 WarMinisterBarSharesSet; 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests | T3-0x412e57-01 |

## What it does

Gives the index (0 to 4) of the first of the building's current bars (+ 0x1e to + 0x22) whose kind code equals the one asked for, or -1 when none does.

## How it is used

Also used outside the computer players by 0x457318 (system 13).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x412e57-0x412e5a
i32 kind = argument 2     # bar kind code wanted                 ; 0x412e5b
ptr building = argument 1     # building record                  ; 0x412e5e
i32 index = 0                                                    ; 0x412e61
while index < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412e6d-0x412e70
    if sx8(i8[building + 0x1e + index]) == kind, go to done     # bar codes of bars 0-4 at +0x1e to +0x22 ; 0x412e63-0x412e6a
    index = index + 1                                            ; 0x412e6c
end
index = -1     # no bar of that kind                             ; 0x412e72
done: return index     # in eax ; 0x412e75
frame pop ebx; pop ebp; ret 8 ; 0x412e75-0x412e77
```
