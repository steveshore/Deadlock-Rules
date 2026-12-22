# 0x433d96 SettlementViewSquareInformationBoxShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433d96 |
| Name | SettlementViewSquareInformationBoxShow |
| Range | 0x433d96-0x433e99 259 sha256:3351d76d3dfc9a4722b6e3861f76ebc8028d5cae804fd7054966536bf0130efc |
| System | 13 |
| File | 13_interface/0x433d96_SettlementViewSquareInformationBoxShow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1103 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 4; square:i32@[ebp+8] (square number, 6 x row + column, 0 to 35) |
| Returns | none (eax holds the result of 0x45a5fc) |
| Reads | 0x577f7c:ptr territory of the settlement view; territory + 0x21 (i8 terrain), + 0x140 + 32 x square (square records: + 2 i16 kind in the low 12 bits, + 4 i8 bonus); 0x4a1084:ptr terrain name texts (5, by terrain); 0x4a1160:ptr square kind name texts (7, by kind: Clear, Rough, Lightly Wooded, Densely Wooded, Rocky, Rubble, Wet); 0x4a117c:ptr richness word texts (8, by the square's bonus: 0, 5 and 7 empty, 1 and 3 Fertile, 2 Energy-rich, 4 Mineral-rich, 6 Endurium-rich); 0x4a1614:ptr format text of the box; 0x4a1618:ptr title text 'Mineral Survey'; 0x481bcc:picture record, frame 15 of sprite group 014 (the address is passed only) |
| Writes | none (the text is built in a 0x200-byte local at ebp-0x210) |
| Random | none |
| Calls | 0x429c1e YieldOfBuildingSquares; 0x461e8c; 0x45a5fc MessageBoxShow |
| Called by | 0x433e99 SettlementViewPointerLeftButtonDown; 0x434052 SettlementViewPointerDoubleClick |
| Data | strings.json#tables.string_pointers; dialogs.json; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Shows the "Mineral Survey" message box for one square of the territory shown in the settlement view: the square's richness word, its kind (water is named "Wet") and the territory's terrain. Below them stand the food, wood, energy, iron and endurium yields of a one-square building on that square at output 100.

## How it is used

Outside the tutorial (0x499c20) it is opened by a press on a square with Shift held (0x433f11) and by a double-click on a square that has no building, or on any square with Shift held (0x4340ce-0x4340e2).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x210; push ebx; push esi; push edi     # the 0x200-byte text lies at [ebp-0x210] ; 0x433d96-0x433da1
ptr square_record = ptr[0x577f7c] territory + 0x140 + (argument 1 square << 5)     # 32-byte square records ; 0x433da2-0x433dae
i32 terrain = sx8(i8[ptr[0x577f7c] + 0x21])     # the territory's terrain, 0 to 4 ; 0x433db4-0x433db9
i32 square_kind = sx16(i16[square_record + 2]) & 0xfff     # the kind without the marks in the high 4 bits ; 0x433dbd-0x433dc1
if square_kind == 0xfff     # a water square                 ; 0x433dc7-0x433dcd
    square_kind = 6     # named "Wet"                        ; 0x433dcf
end
# the yields a one-square building (size 1) on this square would give at output 100; the third argument is the bar code
i32 food = YieldOfBuildingSquares 0x429c1e(ptr[0x577f7c], square_record, 12, 100, 1)     # bar code 12 food; local [ebp-0x4] ; 0x433dd4-0x433de6
i32 wood = YieldOfBuildingSquares 0x429c1e(ptr[0x577f7c], square_record, 13, 100, 1)     # bar code 13 wood; local [ebp-0x8] ; 0x433de9-0x433dfb
i32 energy = YieldOfBuildingSquares 0x429c1e(ptr[0x577f7c], square_record, 15, 100, 1)     # bar code 15 energy; local [ebp-0xc] ; 0x433dfe-0x433e10
i32 iron = YieldOfBuildingSquares 0x429c1e(ptr[0x577f7c], square_record, 3, 100, 1)     # bar code 3 iron; local [ebp-0x10] ; 0x433e13-0x433e25
i32 endurium = YieldOfBuildingSquares 0x429c1e(ptr[0x577f7c], square_record, 4, 100, 1)     # bar code 4 endurium ; 0x433e28-0x433e35
# C runtime sprintf (cdecl, the caller removes 0x28 bytes) into the local text
# format 0x4a1614: "%s%s %s", an empty line, then the lines "Food: %d", "Wood: %d", "Energy: %d", "Iron:%d" and "Endurium:%d"
# the richness words end with a blank of their own; the text is empty for richness 0, 5 and 7
sprintf 0x461e8c(address of text, ptr[0x4a1614], ptr[0x4a117c + sx8(i8[square_record + 4]) * 4] richness_word, ptr[0x4a1160 + square_kind * 4] square_kind_name, ptr[0x4a1084 + terrain * 4] terrain_name, food, wood, energy, iron, endurium) ; 0x433e3a-0x433e72
MessageBoxShow 0x45a5fc(ptr[0x4a1618] "Mineral Survey", address of text, 4, 0, 0x481bcc)     # 4 = the OK button alone, 0 = no help, picture frame 15 of sprite group 014 ; 0x433e75-0x433e8b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x433e90-0x433e96
```
