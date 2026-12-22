# 0x42a21d BestSquareForUpgradedBuilding
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42a21d |
| Name | BestSquareForUpgradedBuilding |
| Range | 0x42a21d-0x42a312 245 sha256:5f7dbe2eeed86caf39d8e30a253dafb7d796a36b6595a632b358f46ad6dafda6 |
| System | 6 |
| File | 06_buildings/0x42a21d_BestSquareForUpgradedBuilding.md |
| Status | written |
| Build order | 1 |
| Tracker | 945 |
| Rules | Formulas 31 (.84466) |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); building:ptr@[ebp+0xc] (building record of the 2 x 2 building being upgraded) |
| Returns | i32@eax the square 0 to 35 the upgraded one-square building goes on: of the anchor, right, above and above-right squares, the first with the highest yield above 0, else the anchor square |
| Reads | building+0x5:u8 family; building+0x7:i8 anchor square |
| Writes | none |
| Random | none |
| Calls | 0x429c1e YieldOfBuildingSquares |
| Called by | 0x42a312 TerritoryProductionBarsApply |
| Data | none |
| Tests | T3-0x42a21d-01 |

## What it does

Picks the square a 2 x 2 farm, mine or power plant keeps when it upgrades into a one-square building (Formulas 31): for family 1 the food + wood yield, family 2 iron + endurium, family 3 energy, each from YieldOfBuildingSquares 0x429c1e at output 100 and size 1, over the squares anchor + column - 6 x row (row and column 0 to 1, row outer); a strictly higher yield wins, so the first wins a tie and the anchor stays when all are 0. Any other family keeps the anchor square.

## How it is used

Called by the production step 0x42a312 only when the next type's size (building table byte 9) is 1, after the old 2 x 2 squares are cleared (0x428bea); the result is stored in building + 0x7.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x42a21d-0x42a225
ptr building = argument 2     # argument 1, the territory record, is read again at each call ; 0x42a226
i32 best_square = sx8(i8[building + 0x7])     # anchor square    ; 0x42a229-0x42a22d
i32 best_yield = 0                                               ; 0x42a230-0x42a232
u8 family = u8[building + 0x5]                                   ; 0x42a235-0x42a238
if family == 1     # farms                                       ; 0x42a23b-0x42a23d
    i32 first_bar = 12; i32 second_bar = 13     # food, wood; then jumps to the test below ; 0x42a259-0x42a267
else if family == 2     # mines                                  ; 0x42a23f-0x42a241
    first_bar = 3; second_bar = 4     # iron, endurium; then jumps to the test below ; 0x42a249-0x42a257
else if family == 3     # power plants and the Art Complex; each test subtracts 1 from the 8-bit family ; 0x42a243-0x42a245
    first_bar = 15; second_bar = 0     # energy; then jumps to the test below ; 0x42a269-0x42a275
else
    first_bar = 0     # any other family; second_bar is not set                 ; 0x42a247, 0x42a277-0x42a279
end
if first_bar != 0                                                ; 0x42a27c-0x42a280
    i32 row = 0                                                  ; 0x42a286-0x42a288
    i32 tried = 0     # counted, never read                     ; 0x42a28b-0x42a28d
    while row < 2 (signed)     # test at the loop end          ; 0x42a300-0x42a304
        i32 column = 0                                           ; 0x42a290
        while column < 2 (signed)     # test at the loop end   ; 0x42a2f8-0x42a2fb
            i32 square = sx8(i8[building + 0x7]) + column - row * 6     # anchor, right, above, above-right ; 0x42a292-0x42a2a3
            i32 yield = YieldOfBuildingSquares 0x429c1e(argument 1, argument 1 + 0x140 + square * 32, first_bar, 100, 1)     # territory, square record, bar, output 100, size 1 ; 0x42a2a5-0x42a2c2
            if second_bar != 0                                   ; 0x42a2c4-0x42a2c8
                yield = yield + YieldOfBuildingSquares 0x429c1e(argument 1, argument 1 + 0x140 + square * 32, second_bar, 100, 1) ; 0x42a2ca-0x42a2e7
            end
            if yield > best_yield (signed)     # strictly higher: the first wins a tie ; 0x42a2e9-0x42a2ec
                best_square = square                             ; 0x42a2ee
                best_yield = yield                               ; 0x42a2f1
            end
            column = column + 1                                  ; 0x42a2f4
            tried = tried + 1                                    ; 0x42a2f5
        end
        row = row + 1                                            ; 0x42a2fd
    end
end
return best_square                                               ; 0x42a306
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x42a309-0x42a30f
```
