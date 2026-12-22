# 0x4149dd ComputerPlayerTerritoryHasHousingOfRace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4149dd |
| Name | ComputerPlayerTerritoryHasHousingOfRace |
| Range | 0x4149dd-0x414a20 67 sha256:cec3075571cf4e78b2ed621e428d072f5cd5d84afcbb6385fd8f29f69bce87a1 |
| System | 12 |
| File | 12_computer_players/0x4149dd_ComputerPlayerTerritoryHasHousingOfRace.md |
| Status | written |
| Build order | 0 |
| Tracker | 515 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); player:i32@[ebp+0xc] (player number, compared with the race byte) |
| Returns | i32@eax 1 when a square of the territory holds a housing building whose byte +0x6 equals the player number, else 0 |
| Reads | territory + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 0x5 (i8 family), + 0x6 (i8 race byte, the owner's race when the building was made) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x414a20 ComputerPlayerEmptyTerritoriesRaze |
| Data | buildings.csv |
| Tests |  |

## What it does

Looks through the territory's 36 squares and returns 1 at the first housing building (family 13) whose race byte +0x6 equals the given player number, else 0; so it compares a race number with a slot number.

## How it is used

The razing step 0x414a20 passes a territory over when this returns 1 (F33.16 .351162).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x4149dd-0x4149e1
i32 player = argument 2                                      ; 0x4149e2
ptr territory = argument 1                                   ; 0x4149e5
i32 square = 0                                               ; 0x4149e8
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x414a13-0x414a16
{
    ptr building = u32[territory + 0x154 + square * 32]     # building on the square ; 0x4149ea-0x4149ef
    if building != 0 and sx8(i8[building + 0x5]) == 13 and player == sx8(i8[building + 0x6]), return 1     # housing (family 13) whose race byte equals the player number ; 0x4149f6-0x414a10
    square = square + 1                                      ; 0x414a12
}
return 0                                                     ; 0x414a18
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x414a1a-0x414a1d
```
