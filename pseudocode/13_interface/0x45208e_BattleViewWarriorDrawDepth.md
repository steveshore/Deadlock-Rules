# 0x45208e BattleViewWarriorDrawDepth
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45208e |
| Name | BattleViewWarriorDrawDepth |
| Range | 0x45208e-0x4521dc 334 sha256:54f1ab94a047ad77d369ca201e1577d63e83a302744a218b74e6bf2be7cc7e0a |
| System | 13 |
| File | 13_interface/0x45208e_BattleViewWarriorDrawDepth.md |
| Status | written |
| Build order | 0 |
| Tracker | 1815 |
| Rules | UI U9.3 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit) |
| Returns | i32@eax the drawing depth (60 to 4,190 for a unit on the field, 30,003 for aircraft) |
| Reads | battle unit + 0x4 (u32 unit type), + 0x19 (i8 column in thirds of a square), + 0x1a (i8 row in thirds of a square); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x480a80:i32 place of each square in the settlement view's drawing order (36 entries); 0x480b0c:i32 entry 35 of that table (35); 0x4a74e8-0x4a74f1:u8 depth added by the place within the square (9 bytes: 0, 5, 20, 5, 0, 25, 20, 25, 30; index (column third mod 3) x 3 + row third mod 3; read as 0x4a74e8:u32, 0x4a74ec:u32 and 0x4a74f0:u8) |
| Writes | none (a copy of the 9 bytes at [ebp-0xc]) |
| Random | none |
| Calls | none |
| Called by | 0x4521dc BattleViewWarriorSpritePlace |
| Data | units.csv; formula_tables.json#tables.settlement_drawing_place |
| Tests |  |

## What it does

Returns the drawing depth of a battle unit's sprite. Aircraft (movement type 3) get 30,003. From column third 18 on it is (row third / 3 + 35) x 100 + 160 + T; otherwise the place of the unit's square in the drawing order x 100 + 60, plus 15 for a defense (class 10), else plus T, where T is 0 to 30 by the place within the square (table 0x4a74e8).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x45208e-0x452096
ptr unit = argument 1     # battle unit                          ; 0x452097
u8 place_depths[9] = u8[0x4a74e8 + 0] to u8[0x4a74e8 + 8]     # copied to [ebp-0xc]: the bytes 0, 5, 20, 5, 0, 25, 20, 25, 30; index = (column third mod 3) x 3 + row third mod 3 ; 0x45209a-0x4520b2
if sx8(i8[0x498551 + u32[unit + 0x4] * 24]) == 3     # unit table byte 17, movement type 3: aircraft ; 0x4520b5-0x4520c6
    return 30003     # jumps to the frame exit                   ; 0x4520c8-0x4520cd
end
u32 column_third = sx8(i8[unit + 0x19])     # used unsigned in the divisions ; 0x4520d2
u32 row_third = sx8(i8[unit + 0x1a])     # used unsigned in the divisions ; 0x4520d6
// both are u32, so every division and remainder by 3 below is unsigned (xor edx, edx; div)
if column_third >= 18 (signed)     # east of the settlement's 6 squares ; 0x4520da-0x4520dd
    i32 depth = (row_third / 3 + i32[0x480b0c]) * 100 + 160     # 0x480b0c is entry 35, the last, of the place table 0x480a80: 35 ; 0x4520df-0x4520f3
    return depth + zx8(place_depths[(column_third % 3) * 3 + row_third % 3])     # jumps to the frame exit ; 0x4520f9-0x452120
end
i32 square = (row_third / 3) * 6 + column_third / 3     # local [ebp-0x10] ; 0x452125-0x452146
i32 smallest = 0     # local [ebp-0x14]                          ; 0x452149-0x45214b
i32 largest = 35     # local [ebp-0x18]                          ; 0x45214e
// the square is held to 0 to 35, by signed tests
if (the larger of smallest and square) > largest (signed)        ; 0x452155-0x45216a
    square = largest                                             ; 0x45216c-0x45216f
else
    square = the larger of smallest and square                   ; 0x452171-0x45217e
end
// the chosen value is read through its address and stored back in [ebp-0x10]
i32 depth = i32[0x480a80 + square * 4] * 100 + 60     # the square's place in the drawing order; signed, lower 32 bits kept ; 0x452181-0x452191
if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 10     # unit table byte 11, class 10: a defense ; 0x452194-0x4521a5
    depth = depth + 15     # then jumps to the return            ; 0x4521a7-0x4521aa
else
    depth = depth + zx8(place_depths[(column_third % 3) * 3 + row_third % 3]) ; 0x4521ac-0x4521cf
end
return depth                                                     ; 0x4521d1
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4521d3-0x4521d9
```
