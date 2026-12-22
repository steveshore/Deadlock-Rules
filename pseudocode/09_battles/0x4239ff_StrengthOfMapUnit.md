# 0x4239ff StrengthOfMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4239ff |
| Name | StrengthOfMapUnit |
| Range | 0x4239ff-0x423a76 119 sha256:d2e21968ef3120b3f022ed56faf42fee47d57130ef656aa7f0d1354f3af0e745 |
| System | 9 |
| File | 09_battles/0x4239ff_StrengthOfMapUnit.md |
| Status | written |
| Build order | 3 |
| Tracker | 787 |
| Rules | F11.1 |
| Arguments | stdcall ret 4; map_unit:ptr@[ebp+8] (unit record on the world map) |
| Returns | i32@eax the unit's strength: attack x defense x base hit chance / fire delay (at least 1), then / 10 for a warhead |
| Reads | map_unit + 0x6 (i8 unit type); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540) |
| Writes | none |
| Random | none |
| Calls | 0x423b25 AttackOfMapUnit; 0x423b46 DefenseOfMapUnit; 0x423bca BaseHitChanceOfMapUnit; 0x423ba9 FireDelayOfMapUnit |
| Called by | 0x41d20c ComputerTaskForceStrength; 0x41d281 ComputerTaskForceStrengthWithoutShips; 0x41ffd9 ComputerPlayerSeenUnitStrengthsCount; 0x423a76 StrengthOfNewUnitOfType |
| Data | units.csv |
| Tests |  |

## What it does

Gives the strength of a unit on the world map (spec F11.1 .441671): attack 0x423b25 x defense 0x423b46 x base hit chance 0x423bca (products signed, lower 32 bits kept), divided by the fire delay 0x423ba9 taken as at least 1, and divided again by 10 for a warhead (class 9). Both divisions are signed and round toward zero.

## How it is used

The computer players' strength sums (F33.8, F33.15): task force strength 0x41d20c and 0x41d281, the threat map 0x41ffd9, and the new-unit version 0x423a76.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi     ; 0x4239ff-0x423a06
ptr map_unit = argument 1     # unit record on the world map     ; 0x423a07
i32 strength = AttackOfMapUnit 0x423b25(map_unit)                 ; 0x423a0a-0x423a10
strength = strength * DefenseOfMapUnit 0x423b46(map_unit)     # signed, lower 32 bits kept ; 0x423a12-0x423a18
strength = strength * BaseHitChanceOfMapUnit 0x423bca(map_unit)     # signed, lower 32 bits kept ; 0x423a1b-0x423a21
i32 fire_delay = FireDelayOfMapUnit 0x423ba9(map_unit)            ; 0x423a24-0x423a2a
i32 least = 1                                                    ; 0x423a2d
i32 divisor = fire_delay                                         ; 0x423a41-0x423a44
if least > fire_delay (signed), divisor = least     # at least 1; the larger of the two locals is picked through its address, then read ; 0x423a34-0x423a3f
strength = strength / divisor     # xchg puts strength in eax and the divisor in esi; signed, rounds toward zero, quotient kept ; 0x423a46-0x423a4a
i32 class = sx8(i8[0x49854b + sx8(i8[map_unit + 0x6]) * 24])     # unit table byte 11 class of the unit's type (index type x 3, then x 8) ; 0x423a4c-0x423a53
if class == 9     # a warhead                                    ; 0x423a5b-0x423a5e
    strength = strength / 10     # signed, rounds toward zero, quotient kept ; 0x423a60-0x423a6a
end
return strength                                                  ; 0x423a6c
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4          ; 0x423a6e-0x423a73
```
