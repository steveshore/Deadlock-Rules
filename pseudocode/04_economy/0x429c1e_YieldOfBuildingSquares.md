# 0x429c1e YieldOfBuildingSquares
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429c1e |
| Name | YieldOfBuildingSquares |
| Range | 0x429c1e-0x429d62 324 sha256:442202823b7f1076aa9239229e6938d496c91ade96fcff87f0eb2cd8f8b89ae2 |
| System | 4 |
| File | 04_economy/0x429c1e_YieldOfBuildingSquares.md |
| Status | written |
| Build order | 0 |
| Tracker | 940 |
| Rules | Formulas 2 |
| Arguments | stdcall ret 20; territory:ptr@[ebp+8] (territory record); anchor:ptr@[ebp+0xc] (square record of the building's anchor square); bar:u32@[ebp+0x10] (bar code); output:i32@[ebp+0x14] (the building's output for the bar, or 100); size:i32@[ebp+0x18] (building size, 1 or 2) |
| Returns | i32@eax the yield: output x (2 + bonus squares) x sum of square values / (size x size x 20,000), 32-bit, rounded toward zero |
| Reads | 0x47fb54:u32 Fast Production option; anchor + 0 (i8 x), + 1 (i8 y); territory + 0x140 + 32 x (6 y + x) square records: + 4 (i8 bonus), + 6 (i16 energy value), + 8 (i16 food value), + 0xa (i16 wood value), + 0xc (i16 iron value), + 0xe (i16 endurium value) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x412f75 ComputerPlayerBuildingSiteScore; 0x429d62 BarOutputsOfBuilding; 0x429f55 LaborMinisterBarOutputWithWorkers; 0x42a21d BestSquareForUpgradedBuilding; 0x433d96 SettlementViewSquareInformationBoxShow |
| Data | none |
| Tests | T3-0x429c1e-01 |

## What it does

Gives the yield of a building on its squares (spec Formulas 2, second formula). It walks the size x size squares from the anchor's column x to x + size - 1 and from its row y down to y - size + 1. For each square it adds the square's value for the bar (bar 12 food + 8, 13 wood + 0xa, 15 energy + 6, 3 iron + 0xc, 4 endurium + 0xe; all signed 16-bit) to the sum, and adds 1 to the count, which starts at 2, when the square's bonus byte (+ 4) is that resource's (food 1, energy 2, wood 3, iron 4, endurium 6). Any other bar sets the sum to 100 (not adds) and adds 1 to the count on every square. With Fast Production (0x47fb54) the output is doubled first. The result is output x count x sum, each product 32-bit signed with the lower 32 bits kept, divided by size x size x 20,000 with one signed division that rounds toward zero (the 64-bit product's high half is dropped: edx comes from the sign of the 32-bit product). So Fast Production is doubled before the rounding, not after.

## How it is used

Called by the bar output 0x429d62 for bars 3, 4, 12, 13 and 15 with the building's output and size (Formulas 2), by the upgrade re-place 0x42a21d (output 100, size 1; Formulas 31), by one bar's output with a given worker count 0x429f55 (F33.13), by the computer players' site score 0x412f75 (output 100, size 1, bars 12, 13, 15, 3, 4; F33.8) and by the square information box 0x433d96 (output 100, size 1; UI U5.2).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx, esi, edi    ; 0x429c1e-0x429c26
i32 size = argument 5                                            ; 0x429c27
ptr anchor = argument 2                                          ; 0x429c2a
i32 sum = 0                                                      ; 0x429c2d-0x429c2f
i32 count = 2                                                    ; 0x429c32
i32 y = sx8(i8[anchor + 1])                                      ; 0x429c39
go to row_test                                                   ; 0x429c3d
row: i32 x = sx8(i8[anchor + 0])                                 ; 0x429c42
go to column_test                                                ; 0x429c45
column: ptr square = (y * 6 + x) * 32 + territory + 0x140     # territory = argument 1 ; 0x429c4a-0x429c59
u32 bar = argument 3                                             ; 0x429c5f
if bar > 15 (unsigned), go to other                              ; 0x429c62-0x429c65
switch on bar (index table 0x429c79, jump table 0x429c89): 3 -> iron; 4 -> endurium; 12 -> food; 13 -> wood; 15 -> energy; any other -> other ; 0x429c6b-0x429c72
endurium: sum = sum + sx16(i16[square + 0xe])                    ; 0x429ca1-0x429ca5
if sx8(i8[square + 4]) == 6, count = count + 1     # endurium bonus square ; 0x429ca8-0x429cb1
go to next                                                       ; 0x429cb4
iron: sum = sum + sx16(i16[square + 0xc])                        ; 0x429cb6-0x429cba
if sx8(i8[square + 4]) == 4, count = count + 1     # iron bonus square ; 0x429cbd-0x429cc6
go to next                                                       ; 0x429cc9
wood: sum = sum + sx16(i16[square + 0xa])                        ; 0x429ccb-0x429ccf
if sx8(i8[square + 4]) == 3, count = count + 1     # wood bonus square ; 0x429cd2-0x429cdb
go to next                                                       ; 0x429cde
food: sum = sum + sx16(i16[square + 8])                          ; 0x429ce0-0x429ce4
if sx8(i8[square + 4]) == 1, count = count + 1     # food bonus square ; 0x429ce7-0x429cee
go to next                                                       ; 0x429cf1
energy: sum = sum + sx16(i16[square + 6])                        ; 0x429cf3-0x429cf7
if sx8(i8[square + 4]) == 2, count = count + 1     # energy bonus square ; 0x429cfa-0x429d03
go to next                                                       ; 0x429d06
other: sum = 100     # set, not added                            ; 0x429d08
count = count + 1                                                ; 0x429d0f
next: x = x + 1                                                  ; 0x429d12
column_test: if x < sx8(i8[anchor + 0]) + size (signed), go to column ; 0x429d13-0x429d1a
y = y - 1                                                        ; 0x429d20
row_test: if y > sx8(i8[anchor + 1]) - size (signed), go to row  ; 0x429d21-0x429d29
if u32[0x47fb54] != 0, output = output * 2     # Fast Production; output = argument 4, doubled in place, wraps ; 0x429d2f-0x429d3d
i32 product = output * count * sum     # signed, lower 32 bits kept after each product ; 0x429d40-0x429d46
i32 divisor = size * size * 20000     # lower 32 bits kept       ; 0x429d49-0x429d54
return product / divisor     # signed, rounds toward zero; dividend is the 32-bit product sign-extended (cdq) ; 0x429d56-0x429d57
frame pop edi, esi, ebx, ecx, ecx; pop ebp; ret 20               ; 0x429d59-0x429d5f
```
