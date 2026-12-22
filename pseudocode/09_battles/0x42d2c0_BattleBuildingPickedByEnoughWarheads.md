# 0x42d2c0 BattleBuildingPickedByEnoughWarheads
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d2c0 |
| Name | BattleBuildingPickedByEnoughWarheads |
| Range | 0x42d2c0-0x42d319 89 sha256:f7e111ddf3447962732b1cd837e776da8b369c8f18b5bf57573f51e7441a7b5a |
| System | 9 |
| File | 09_battles/0x42d2c0_BattleBuildingPickedByEnoughWarheads.md |
| Status | written |
| Build order | 0 |
| Tracker | 980 |
| Rules | F20.2 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (battle building entry, from the pool 0x4cb59c, a warhead is thinking of picking) |
| Returns | i32@eax 1 when more warheads than the warhead share level already have this building as their building target and no unit target, else 0 |
| Reads | 0x4d10c4:ptr battle record (+ 0x58 first battle unit record); 0x4bfdc8:u32 warhead share level (raised one at a time by 0x42d7ae); battle unit + 4 (u32 unit type), + 0x28 (ptr unit target), + 0x2c (ptr building target), + 0x30 (ptr next battle unit record); 0x49854b:i8 unit table byte 11 class (24-byte rows from 0x498540, by unit type; 9 = warhead) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42d423 BattleUnitBuildingTargetChoose |
| Data | units.csv |
| Tests | T3-0x42d2c0-01 |

## What it does

Walks the battle's unit list and counts the warheads (unit class 9) whose building target is the given building and whose unit target is empty; as soon as that count reaches the warhead share level 0x4bfdc8 with one more found, it returns 1, else it returns 0 at the end of the list. Every warhead in the list counts, alive or not.

## How it is used

The building target search 0x42d423 skips a building for which this gives 1 when the unit choosing is a warhead (spec F20.2 .237837).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x42d2c0-0x42d2c3
ptr building = argument 1     # battle building entry asked about ; 0x42d2c4
i32 pickers = 0     # warheads found so far with this building as their building target ; 0x42d2c7
ptr battle = u32[0x4d10c4]     # battle record                   ; 0x42d2c9
ptr unit = u32[battle + 0x58]     # first battle unit record     ; 0x42d2ce
while unit != 0     # tested at the end of each pass, and once before the first ; 0x42d2d1-0x42d2d3, 0x42d30e-0x42d310
    if building == u32[unit + 0x2c] and u32[unit + 0x28] == 0     # its building target, and no unit target ; 0x42d2d5-0x42d2de
        i32 type_row = u32[unit + 4] * 3                         ; 0x42d2e0-0x42d2e3
        i32 class = sx8(i8[0x49854b + type_row * 8])     # unit table byte 11 class ; 0x42d2e6
        if class == 9     # a warhead                            ; 0x42d2ee-0x42d2f9
            if pickers == u32[0x4bfdc8]     # warhead share level reached ; 0x42d2fb-0x42d301
                return 1                                         ; 0x42d303-0x42d308
            end
            pickers = pickers + 1                                ; 0x42d30a
        end
    end
    unit = u32[unit + 0x30]     # next battle unit record        ; 0x42d30b
end
return 0                                                         ; 0x42d312
frame pop ebx; pop ebp; ret 4                                    ; 0x42d314-0x42d316
```
