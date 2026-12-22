# 0x42d26d BattleUnitPickedByEnoughWarheads
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d26d |
| Name | BattleUnitPickedByEnoughWarheads |
| Range | 0x42d26d-0x42d2c0 83 sha256:812caed9cc4aa86afa70be8ba519260a6715edcbc0054862dd338a8bc9b52bd2 |
| System | 9 |
| File | 09_battles/0x42d26d_BattleUnitPickedByEnoughWarheads.md |
| Status | written |
| Build order | 0 |
| Tracker | 979 |
| Rules | F20.2 |
| Arguments | stdcall ret 4; target:ptr@[ebp+8] (battle unit record a warhead is thinking of picking) |
| Returns | i32@eax 1 when more warheads than the warhead share level already have this unit as their unit target, else 0 |
| Reads | 0x4d10c4:ptr battle record (+ 0x58 first battle unit record); 0x4bfdc8:u32 warhead share level (how many other warheads may already have picked a target; 0 at first, raised one at a time by 0x42d7ae); battle unit + 4 (u32 unit type), + 0x28 (ptr unit target), + 0x30 (ptr next battle unit record); 0x49854b:i8 unit table byte 11 class (24-byte rows from 0x498540, by unit type; 9 = warhead) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42d319 BattleUnitTargetNearestEnemyFortification; 0x42d7ae BattleWarheadTargetChoiceAndDetonation |
| Data | units.csv |
| Tests | T3-0x42d26d-01 |

## What it does

Walks the battle's unit list and counts the warheads (unit class 9) whose unit target is the given unit; as soon as that count reaches the warhead share level 0x4bfdc8 with one more found, it returns 1, so the result is 1 when more than share-level warheads have picked the unit, else 0. Every warhead in the list counts, alive or not.

## How it is used

The warhead target choice 0x42d7ae skips a unit for which this gives 1 (spec F20.2 .237837, skipping picked ones); 0x42d319 uses it the same way when the unit choosing is a warhead.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x42d26d-0x42d270
ptr target = argument 1     # battle unit record asked about     ; 0x42d271
i32 pickers = 0     # warheads found so far with this unit as their unit target ; 0x42d274
ptr battle = u32[0x4d10c4]     # battle record                   ; 0x42d276
ptr unit = u32[battle + 0x58]     # first battle unit record     ; 0x42d27b
while unit != 0     # tested at the end of each pass, and once before the first ; 0x42d27e-0x42d280, 0x42d2b5-0x42d2b7
    if target == u32[unit + 0x28]     # its unit target          ; 0x42d282-0x42d285
        i32 type_row = u32[unit + 4] * 3                         ; 0x42d287-0x42d28a
        i32 class = sx8(i8[0x49854b + type_row * 8])     # unit table byte 11 class ; 0x42d28d
        if class == 9     # a warhead                            ; 0x42d295-0x42d2a0
            if pickers == u32[0x4bfdc8]     # warhead share level reached ; 0x42d2a2-0x42d2a8
                return 1                                         ; 0x42d2aa-0x42d2af
            end
            pickers = pickers + 1                                ; 0x42d2b1
        end
    end
    unit = u32[unit + 0x30]     # next battle unit record        ; 0x42d2b2
end
return 0                                                         ; 0x42d2b9
frame pop ebx; pop ebp; ret 4                                    ; 0x42d2bb-0x42d2bd
```
