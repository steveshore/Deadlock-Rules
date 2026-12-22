# 0x442c6b UnitAndBuildingOrderListsBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442c6b |
| Name | UnitAndBuildingOrderListsBuild |
| Range | 0x442c6b-0x442c7a 15 sha256:dda5bb04e658c5164ab9b47e88a954dd6ed9431bf2051d3826df216a981f4fa7 |
| System | 2 |
| File | 02_turn_flow/0x442c6b_UnitAndBuildingOrderListsBuild.md |
| Status | written |
| Build order | 4 |
| Tracker | 1428;209 |
| Rules | F27.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x442c3c BuildingOrderListBuild; 0x442be2 UnitOrderListBuild |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Rebuilds the building order list (BuildingOrderListBuild 0x442c3c) and then the unit order list (UnitOrderListBuild 0x442be2), each sorted by its record's first 16-bit value, lowest first (spec F27.1 .183219).

## How it is used

Called once per turn by the main routine at 0x443357 (developers' step label "10"), after the orders and the network synchronization, before the resolve steps (F23.2 .197021).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x442c6b-0x442c6c
BuildingOrderListBuild 0x442c3c()     # building order list 0x4dd948 first ; 0x442c6e
UnitOrderListBuild 0x442be2()     # then the unit order list 0x4de8e8 ; 0x442c73
frame pop ebp; ret                                               ; 0x442c78-0x442c79
```
