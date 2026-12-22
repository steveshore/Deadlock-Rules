# 0x43f2bc WholeSquareRoot
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f2bc |
| Name | WholeSquareRoot |
| Range | 0x43f2bc-0x43f2f2 54 sha256:5033e1fe1333d92f3d097ec10e3f7518d6fecd2a8849f514d3cb33abe350522c |
| System | 4 |
| File | 04_economy/0x43f2bc_WholeSquareRoot.md |
| Status | written |
| Build order | 0 |
| Tracker | 1343 |
| Rules | F7.1 |
| Arguments | stdcall ret 4; value:i32@[ebp+8] |
| Returns | i32@eax the whole square root of the value (largest r with r x r <= value), except 2 for a value of 2 and more than 46,340 for a value of 2,147,395,600 or more (r x r wraps); for a negative value, minus the root of its absolute value, but 0 for -2,147,483,648 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x420567 ComputerPlayerSeenColonistStrengthsCount; 0x427a34 SkirineenMercenaryPrice; 0x43f5dc TaxOfTerritory |
| Data | none |
| Tests | T3-0x43f2bc-01 |

## What it does

Gives a whole square root by counting up (spec F7.1: the tax of a territory uses the square root of its population). For a value n of at least 1 it tries r = 0, 1, 2, ... in turn: at the first r with n < r x r it gives r - 1; it stops counting when r reaches n and then gives n. The result is the usual whole square root (the largest r with r x r <= n) for every n except 2, which gives 2 (the usual root is 1); 0 gives 0, 1 gives 1, 3 gives 1, 4 gives 2. A negative value gives minus the root of its absolute value, except -2,147,483,648, which stays negative when negated and gives 0. The product r x r is 32-bit signed and wraps at r = 46,341: for a value of 2,147,395,600 (46,340 x 46,340) or more the test value < r x r fails on the wrapped product and the count goes on past the root, so the result is more than 46,340.

## How it is used

Called by the tax of a territory 0x43f5dc (spec F7.1, square root of the population), and by 0x420567 and 0x427a34.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43f2bc-0x43f2bf
i32 n = argument 1                                               ; 0x43f2c0
u32 negative = 0                                                 ; 0x43f2c3
if n < 0 (signed)                                                ; 0x43f2c5-0x43f2c7
{
    n = 0 - n                                                    ; 0x43f2c9
    negative = 1                                                 ; 0x43f2cb
}
i32 r = 0                                                        ; 0x43f2d0
if n <= r (signed), go to sign     # n is 0                      ; 0x43f2d2-0x43f2d4
count: i32 square = r * r     # signed, lower 32 bits kept       ; 0x43f2d6-0x43f2d8
if n < square (signed)                                           ; 0x43f2db-0x43f2dd
{
    r = r - 1                                                    ; 0x43f2df
    go to sign                                                   ; 0x43f2e0
}
r = r + 1                                                        ; 0x43f2e2
if n > r (signed), go to count     # so for n = 2 the count ends at r = 2 ; 0x43f2e3-0x43f2e5
sign: if negative != 0, r = 0 - r                                ; 0x43f2e7-0x43f2eb
return r                                                         ; 0x43f2ef
frame pop ebx; pop ebp; ret 4     # returns r in eax             ; 0x43f2ed-0x43f2ef
```
