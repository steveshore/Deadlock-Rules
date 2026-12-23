# 0x45130a SabotageTargetBuildingOldest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45130a |
| Name | SabotageTargetBuildingOldest |
| Range | 0x45130a-0x451365 91 sha256:4d4be9d0745c9e6a68f0521f0a201e20155f6254fe200de996b8eba0208a7403 |
| System | 10 |
| File | 10_missions_events/0x45130a_SabotageTargetBuildingOldest.md |
| Status | written |
| Build order | 0 |
| Tracker | 1804 |
| Rules | F27.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the target) |
| Returns | ptr@eax the finished building of family 2, 3, 4 or 10 (mines, power plants and Art Complex, factories, Missile Base and Anti-Colony Assault Silo) with the lowest building number, or 0 when there is none |
| Reads | territory + 0x154 + 32 x square (ptr building on square 0 to 35: square record + 0x14); building + 0x0 (u16 building number), + 0x5 (u8 family), + 0x14 (u16 0 when finished) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x451365 MissionPassResultsApply |
| Data | buildings.csv |
| Tests | T3-0x45130a-01 |

## What it does

Walks the 36 squares of the territory and returns the building with the lowest building number (building + 0, the oldest) among those of family 2, 3, 4 or 10 (mines, power plants and Art Complex, factories, Missile Base and Anti-Colony Assault Silo) that are finished (+ 0x14 is 0); the first of equal numbers is kept; 0 when there is none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x45130a-0x45130f
ptr territory = argument 1                                       ; 0x451310
ptr target = 0     # held in the local [ebp-4]                   ; 0x451313-0x451315
i32 lowest = 0x7fffffff                                          ; 0x451318
i32 square = 0                                                   ; 0x45131d
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x451355-0x451359
{
    ptr building = u32[territory + 0x154 + square * 32]     # square record (territory + 0x140 + 32 x square) + 0x14: the building on the square ; 0x45131f-0x451324
    if building != 0                                             ; 0x45132b-0x45132d
        u8 family = u8[building + 0x5]                           ; 0x45132f
        # family - 2 below 3 unsigned (2 mine, 3 power plant or Art Complex, 4 factory), or family - 2 - 3 - 5 == 0 (10 Missile Base or Anti-Colony Assault Silo)
        if trunc8(family - 2) < 3 (unsigned) or trunc8(family - 10) == 0     # add 0xfe, sub 3, sub 5 ; 0x451332-0x45133f
            if zx16(u16[building + 0x0]) < lowest (signed) and u16[building + 0x14] == 0     # building number; + 0x14 == 0: finished ; 0x451341-0x45134d
                target = building                                ; 0x45134f
                lowest = zx16(u16[building + 0x0])               ; 0x451352
            end
        end
    end
    square = square + 1                                          ; 0x451355
}
return target     # 0 when there is none                         ; 0x45135b
frame pop esi; pop ebx; pop ecx; pop ebp; ret 4                  ; 0x45135e-0x451362
```
