# 0x428f5b BuildingPlacementCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428f5b |
| Name | BuildingPlacementCheck |
| Range | 0x428f5b-0x429057 252 sha256:a8b9207b8f2eb9370d65f8461e50b3420264b4edd9f73944bf766901b8fa959a |
| System | 3 |
| File | 03_territories/0x428f5b_BuildingPlacementCheck.md |
| Status | written |
| Build order | 1 |
| Tracker | 924 |
| Rules | Placement errors (.64005) |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); type:i32@[ebp+0xc] (building type); square:i32@[ebp+0x10] (anchor square 0 to 35) |
| Returns | i32@eax 0 the building may be placed; 1 a square is off the grid; 2 a square is taken; 3 an ocean territory or a water square; 4 a second City Center; 5 a Shipyard or Hydroport in a territory with no ocean border |
| Reads | 0x4979ad:i8 building table byte 9 size (0x4979a4 + 40 x type); 0x4979ab:i8 building table byte 7 family (0x4979a4 + 40 x type); territory + 0x21 (u8 terrain, 0 ocean); territory + 0x140 + 32 x (6 row + column) square records: + 0x2 (u16 kind, 0xfff water), + 0x3 (u8 marks, top 4 bits occupied), + 0x14 (ptr building anchored) |
| Writes | none |
| Random | none |
| Calls | 0x428d62 BuildingOfFamilyFind; 0x428ddf TerritoryBordersTerritoryOfTerrain |
| Called by | 0x412f75 ComputerPlayerBuildingSiteScore; 0x428eba AutomaticBuildingSiteFind; 0x429329 BuildingStart; 0x435e0a BuildingSetDownClickOnSettlementSquare |
| Data | buildings.csv |
| Tests |  |

## What it does

Checks whether a building of the type may be placed with its anchor on the square (spec Placement errors .64005), in this order: an ocean territory gives 3; family 9 (City Center) when the territory already has one, finished or not (0x428d62), gives 4; family 7 (Shipyard, Hydroport) when 0x428ddf(territory, 0) is 0 gives 5; then square by square over the size x size footprint, rows from the anchor row upward and columns rightward: off the 6 x 6 grid gives 1, a building anchored there or any of the marks 0xf0 at + 0x3 gives 2, kind 0xfff (water) gives 3; else 0.

## How it is used

The first failing square decides the code. Called by the start of a building, command 21 (0x429329; any code but 0 stops it), by the settlement screen 0x435e0a (codes 0 to 5 pick the message), and by the computer players' site search 0x428eba and scoring 0x412f75 (looking for 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x428f5b-0x428f61
i32 square = argument 3                                          ; 0x428f62
i32 type = argument 2                                            ; 0x428f65
i32 size = sx8(i8[0x4979ad + type * 40])     # building table byte 9: side of the footprint, 1 or 2 ; 0x428f68-0x428f6b
i32 anchor_column = square % 6     # idiv: remainder, takes the sign of the square ; 0x428f73-0x428f7d
i32 anchor_row = square / 6     # idiv: quotient, rounds toward zero ; 0x428f7f-0x428f89
i32 family = sx8(i8[0x4979ab + type * 40])     # building table byte 7 ; 0x428f8c-0x428f8f
ptr territory = argument 1                                       ; 0x428f97
if u8[territory + 0x21] == 0     # terrain 0: an ocean territory ; 0x428f9a-0x428f9e
    return 3     # reported as water                             ; 0x428fa0-0x428fa5
end
if family == 9 and BuildingOfFamilyFind 0x428d62(territory, 9, 0) != -1     # a City Center (finished or not) already there ; 0x428faa-0x428fbc
    return 4                                                     ; 0x428fbe-0x428fc3
end
if family == 7 and call 0x428ddf(territory, 0) == 0     # Shipyard or Hydroport: the territory borders no ocean ; 0x428fc8-0x428fd9
    return 5                                                     ; 0x428fdb-0x428fe0
end
i32 row = anchor_row                                             ; 0x428fe2
# rows from the anchor row upward (row, row - 1, ...), columns from the anchor column rightward; the first failing square decides
while row > anchor_row - size (signed)     # tested first (jmp at 0x428fe5) ; 0x428fe5, 0x429044-0x42904b
{
    i32 column = anchor_column                                   ; 0x428fe7-0x428fe9
    while column < size + anchor_column (signed)     # tested first ; 0x42903c-0x429041
    {
        if column < 0 or row < 0 or column > 5 or row > 5 (signed)     # off the 6 x 6 grid ; 0x428feb-0x428ffb
            return 1                                             ; 0x428ffd-0x429002
        end
        ptr cell = territory + 0x140 + (row * 6 + column) * 32     # square record ; 0x429004-0x429013
        if u32[cell + 0x14] != 0 or (u8[cell + 0x3] & 0xf0) != 0     # a building anchored there, or the occupied marks ; 0x429019-0x429023
            return 2     # square taken                          ; 0x429025-0x42902a
        end
        if u16[cell + 0x2] == 0xfff     # square kind 0xfff: water   ; 0x42902c-0x429032
            return 3                                             ; 0x429034-0x429039
        end
        column = column + 1                                      ; 0x42903b
    }
    row = row - 1                                                ; 0x429043
}
return 0     # the building may be placed                        ; 0x42904d
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc     # every return above jumps here with its code in eax ; 0x42904f-0x429054
```
