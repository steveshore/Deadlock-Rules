# 0x413a98 ComputerPlayerConstructionSiteWorkersAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x413a98 |
| Name | ComputerPlayerConstructionSiteWorkersAdd |
| Range | 0x413a98-0x413b08 112 sha256:151c92c9772ad5187715e3458dcfaa15c1f3b0f4b115dd457355e10d5ba37cfc |
| System | 12 |
| File | 12_computer_players/0x413a98_ComputerPlayerConstructionSiteWorkersAdd.md |
| Status | written |
| Build order | 25 |
| Tracker | 499 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record of the building, passed on to 0x428741); building:ptr@[ebp+0xc] (building record) |
| Returns | i32@eax the number of workers added, 0 to 4 |
| Reads | building + 0x14 (i16 labor left), + 0x18 (i8 workers) |
| Writes | none (the workers are moved by 0x428741) |
| Random | none |
| Calls | 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd |
| Called by | 0x413bae ComputerPlayerExtraDefensesPlace; 0x416039 ComputerPlayerBuildUpBuildingStart; 0x4161b2 ComputerPlayerBuildUpConstructionSitesOfTypeStaff |
| Data | none |
| Tests |  |

## What it does

Puts workers on a building under construction: when its labor left is above 10, it adds one idle worker at a time from the territory's housing (0x428741) up to the lesser of 4 and labor left divided by 25 rounded up, less the workers already there, stopping at the first refusal; it returns how many it added.

## How it is used

Called by the extra defenses 0x413bae (for each unfinished defense with more than 10 labor left, and for each defense it places), and by the build-up script's building step (0x416039 for a newly started building, 0x4161b2 for buildings already under construction); it tests neither the building's family nor its owner.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi     # 0xc bytes of locals: the added count and the two values compared for the minimum ; 0x413a98-0x413aa0
ptr building = argument 2     # building record (argument 1 is its territory record) ; 0x413aa1
i32 added = 0     # local at [ebp - 4]                       ; 0x413aa4-0x413aa6
if i16[building + 0x14] > 10 (signed)     # labor left; 10 or less adds nothing ; 0x413aa9-0x413aae
    i32 by_labor = (sx16(i16[building + 0x14]) + 24) / 25     # idiv, rounds toward zero, quotient kept: labor left divided by 25, rounded up ; 0x413ab0-0x413abf
    i32 cap = 4                                              ; 0x413ac2
    if cap < by_labor (signed)                               ; 0x413ac9-0x413acf
        i32 wanted = cap     # read through the address of cap ; 0x413ad1-0x413ad4
    else
        wanted = by_labor     # read through the address of by_labor ; 0x413ad6
    end
    i32 to_add = wanted - sx8(i8[building + 0x18])     # less the workers already there; may be 0 or below ; 0x413ad9-0x413adf
    i32 tries = 0                                            ; 0x413ae1
    while to_add > tries (signed)     # tested before the first pass and at the end of each pass ; 0x413ae3-0x413ae5, 0x413af8-0x413afa
        i32 moved = ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(argument 1, building)     # one idle worker from the territory's housing ; 0x413ae7-0x413aeb
        if moved == 0, go to done     # no worker moved: stop   ; 0x413af0-0x413af2
        added = added + 1                                    ; 0x413af4
        tries = tries + 1                                    ; 0x413af7
    end
end
done: i32 result = added                                     ; 0x413afc
return result                                                    ; 0x413b05
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     # returns result in eax ; 0x413aff-0x413b05
```
