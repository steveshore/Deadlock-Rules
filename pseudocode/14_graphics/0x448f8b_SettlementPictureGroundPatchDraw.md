# 0x448f8b SettlementPictureGroundPatchDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448f8b |
| Name | SettlementPictureGroundPatchDraw |
| Range | 0x448f8b-0x4490a7 284 sha256:1977349e39d69891352623e3b0ce12de6f22d297cc863e36cfc8ce47ee6ad22a |
| System | 14 |
| File | 14_graphics/0x448f8b_SettlementPictureGroundPatchDraw.md |
| Status | written |
| Build order | 1 |
| Tracker | 1621 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (screen column of the patch's reference point; the routine overwrites the slot); y:i32@[ebp+0xc] (screen row of the reference point; overwritten); colors:ptr@[ebp+0x10] (n x n palette indexes, one byte each, row by row, read signed; overwritten); heights:ptr@[ebp+0x14] (n x n signed 32-bit heights, row by row; overwritten); n:i32@[ebp+0x18] (the patch's side; the only caller passes 10) |
| Returns | none (eax is left changed) |
| Reads | colors bytes and heights numbers of the patch (n x n each) |
| Writes | the current surface pixels and the column top table 0x575468 (through 0x454d8d) |
| Random | none |
| Calls | 0x454d8d ScreenHeightColumnDrawAboveColumnTop |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x448f8b-01 |

## What it does

Draws an n x n patch of heights and colors as an isometric diamond of one-pixel height columns (0x454d8d, each drawn only above what its screen column already holds), from the patch's last row to its first and each row from column 0 rightwards: data row r, column c stands at screen column x - n + (n - 1 - r) + c with its foot on row y + n / 2 - (n - 1 - r) / 2 + (c + 1 - ((n - 1 - r) & 1)) / 2 (halvings rounded down). An odd n draws only n - 1 points of each row.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi     # four locals ; 0x448f8b-0x448f93
# arguments: argument 1 x, argument 2 y, argument 3 colors (n x n bytes), argument 4 heights (n x n 32-bit numbers), argument 5 n
argument 1 x = x - n     # the patch's leftmost screen column    ; 0x448f94-0x448f97
argument 2 y = y + n / 2     # sar, then adc 0 when negative: signed, rounds toward zero ; 0x448f9a-0x448fa4
argument 4 heights = heights + ((n - 1) * n) * 4     # start of the last row; one-operand imul, lower 32 bits kept ; 0x448fa7-0x448fb1
argument 3 colors = colors + (n - 1) * n     # start of the last row; one-operand imul, lower 32 bits kept ; 0x448fb4-0x448fbb
i32 row = 0     # screen row of the patch: data row n - 1 - row  ; 0x448fbe-0x448fc0
while row < n (signed)                                           ; 0x448fc3-0x448fc9, 0x449092-0x449098
    ptr height_pointer = heights                                 ; 0x448fcf
    ptr color_pointer = colors                                   ; 0x448fd2
    i32 column_x = x                                             ; 0x448fd5
    i32 foot_row = y                                             ; 0x448fd8-0x448fdb
    if (row & 1) == 0     # an even row starts with one point alone ; 0x448fde-0x448fe2
        i32 color = sx8(i8[color_pointer])     # signed byte; only its low byte is drawn ; 0x448fe4, 0x448fe7
        color_pointer = color_pointer + 1                        ; 0x448fe6
        i32 height = i32[height_pointer]                         ; 0x448feb
        height_pointer = height_pointer + 4                      ; 0x448fed
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, foot_row, height, color)     # pushed at 0x448fea, 0x448ff0, 0x448ff7, 0x448ffb ; 0x448fea, 0x448ff0-0x448ff1, 0x448ff7-0x448ff8, 0x448ffb-0x448ffc
        foot_row = foot_row + 1                                  ; 0x448ff4
        column_x = column_x + 1                                  ; 0x448ffa
        i32 pairs = n + -2                                          ; 0x449001-0x449007
    else
        i32 pairs = n     # jumped to from 0x448fe2                  ; 0x44900c-0x44900f
    end     # the even branch jumps over the odd one             ; 0x44900a
    i32 pair = 0                                                 ; 0x449012-0x449014
    pairs = pairs >> 1     # sar: signed, rounds toward minus infinity ; 0x449017
    while pair < pairs (signed)     # first test at 0x44901a-0x449020, then at the end of each pass ; 0x44901a-0x449020, 0x44905b-0x449061
        # two points side by side on the same foot row, then the foot row moves down one
        color = sx8(i8[color_pointer])                           ; 0x449022, 0x449025
        color_pointer = color_pointer + 1                        ; 0x449024
        height = i32[height_pointer]                             ; 0x449029
        height_pointer = height_pointer + 4                      ; 0x44902b
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, foot_row, height, color)     # pushed at 0x449028, 0x44902e, 0x44902f, 0x449035 ; 0x449028, 0x44902e-0x44902f, 0x449032, 0x449035-0x449036
        column_x = column_x + 1                                  ; 0x449034
        color = sx8(i8[color_pointer])                           ; 0x44903b, 0x44903e
        color_pointer = color_pointer + 1                        ; 0x44903d
        height = i32[height_pointer]                             ; 0x449042
        height_pointer = height_pointer + 4                      ; 0x449044
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, foot_row, height, color)     # pushed at 0x449041, 0x449047, 0x44904e, 0x449052 ; 0x449041, 0x449047-0x449048, 0x44904e-0x44904f, 0x449052-0x449053
        foot_row = foot_row + 1                                  ; 0x44904b
        column_x = column_x + 1                                  ; 0x449051
        pair = pair + 1                                          ; 0x449058
    end
    if (row & 1) == 0     # an even row ends with one point alone, one row below its last pair ; 0x449063-0x449067
        ScreenHeightColumnDrawAboveColumnTop 0x454d8d(column_x, foot_row, i32[height_pointer], sx8(i8[color_pointer])) ; 0x449069-0x449073
    else
        y = y - 1     # after each odd row the next row starts one screen row higher ; 0x44907a
    end     # the even branch jumps over the odd one             ; 0x449078
    x = x + 1     # each row starts one screen column further right ; 0x44907d
    heights = heights - n * 4     # back one data row             ; 0x449080-0x449086
    colors = colors - n                                          ; 0x449089-0x44908c
    row = row + 1                                                ; 0x44908f
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14     # 20 bytes of arguments ; 0x44909e-0x4490a4
```
