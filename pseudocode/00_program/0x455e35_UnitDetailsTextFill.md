# 0x455e35 UnitDetailsTextFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455e35 |
| Name | UnitDetailsTextFill |
| Range | 0x455e35-0x4560ad 632 sha256:a237dfe53fc03715c30dd3e08bdfa299e12f27c70b7c835181f87fdaff9cd96f |
| System | 0 |
| File | 00_program/0x455e35_UnitDetailsTextFill.md |
| Status | written |
| Build order | 3 |
| Tracker | 1909 |
| Rules | UI U6.2 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (dialog window handle; its control 15 gets the text); unit:ptr@[ebp+0xc] (map unit record, or a caller's cleared 0x5c-byte record with only the type +0x6 and the owner +0x8 set) |
| Returns | none |
| Reads | unit+0x6:i8 unit type; 0x4a1840:ptr speed words (8 text pointers, 0x4a1840-0x4a1860, index move delay + 1 held to 0 to 7); 0x4a1860:ptr fire-rate 16-bit values (10 text pointers, 0x4a1860-0x4a1888, index fire delay + 1 held to 0 to 9); 0x4a1888-0x4a18bc:ptr unit details labels (13 text pointers read through labels = 0x4a1888 at + 0x0 to + 0x30: ' round/sec.', ' rounds/sec.', 'Does Not Shoot', '%d.3 squares', '%d.6 squares', '%d square', '%d squares', 'Does Not Move', 'point', 'points', 'None', 'credit', 'credits'); 0x498550:i8 unit table byte 16 move points (24-byte records from 0x498540, by unit type); 0x49854e:i8 unit table byte 14 upkeep in credits (24-byte records from 0x498540, by unit type) |
| Writes | none |
| Random | none |
| Calls | 0x423b67 MoveDelayOfMapUnit; 0x465839; 0x423ba9 FireDelayOfMapUnit; 0x46580f; 0x423b88 RangeSquaredOfMapUnit; 0x463394; 0x4632ac; 0x465a85; 0x423b46 DefenseOfMapUnit; 0x423b25 AttackOfMapUnit; 0x465a55 |
| Called by | 0x427b12 SkirineenMercenaryDialogOfferShow; 0x4477f8 BuildUnitDialogDetailsShow; 0x45615a UnitOrdersDialogControlsFill |
| Data | units.csv; strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

Sets control 15 of the dialog to the unit's seven-line details text, format 0x4aef53 '%d\n%d\n%s\n%s\n%s\n%s\n%s\n' (line feeds only, 256-byte buffer): attack (0x423b25) and defense (0x423b46); the speed word of table 0x4a1840 at move delay (0x423b67) + 1 held to 0 to 7; the fire-rate 16-bit value of table 0x4a1860 at fire delay (0x423ba9) + 1 held to 0 to 9, followed by ' round/sec.' at index 1, ' rounds/sec.' at 2 to 9 and nothing at 0; the range in squares from steps = the squared range (0x423b88) loaded exactly into the x87, stored as a 64-bit double, square-rooted by the C runtime sqrt 0x463394 at the x87 precision in force (64-bit, round to nearest) and truncated toward zero by 0x4632ac, which is exactly the whole square root: 'Does Not Shoot' for 0 steps, else steps / 3 (signed, rounds toward zero) as '%d.3 squares' for remainder 1, '%d.6 squares' for remainder 2, '%d square' for exactly 3 steps and '%d squares' otherwise; the move points (unit table byte 16) as 'Does Not Move' for 0 or '%d %s' with 'point' for 1 and 'points' otherwise; the upkeep (unit table byte 14) as 'None' for 0 or '%d %s' with 'credit' for 1 and 'credits' otherwise.

## How it is used

The Build Unit panel 0x4477f8 and the mercenary offer 0x427b12 pass a cleared 0x5c-byte record with only the type (+0x6) and the local player as owner (+0x8) set; Unit Orders 0x45615a passes the selected map unit (0x57e9cc). The text sits beside the labels Attack, Defense, Speed, Firing Rate, Range, Move Pts., Upkeep (UI .23857, .25743). Defense is asked before attack. No random draw, here or in its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x180; push ebx; push esi; push edi ; 0x455e35-0x455e40
ptr unit = argument 2     # map unit record (a real one, or a caller's cleared 0x5c-byte record with only the type +0x6 and the owner +0x8 set) ; 0x455e41
ptr labels = 0x4a1888     # the 13 label text pointers, read as labels + 0x0 to + 0x30 ; 0x455e44
# Speed line: move delay + 1, held to 0 to 7, picks a 16-bit value of table 0x4a1840
i32 speed_index = MoveDelayOfMapUnit 0x423b67(unit) + 1      ; 0x455e49-0x455e50
i32 speed_highest = 7                                        ; 0x455e53
i32 speed_lowest = 0                                         ; 0x455e5a-0x455e5c
# the code picks each limit through the address of a local; the result is max(0, min(7, speed_index)), all compares signed
if speed_highest < speed_index (signed), speed_index = speed_highest     # the smaller of 7 and the index ; 0x455e5f-0x455e6f
if speed_index < speed_lowest (signed), speed_index = speed_lowest     # then at least 0; when it is 0 or more the smaller of 7 and the index is picked again ; 0x455e71-0x455e8b
ptr speed_text = address of local_0x2c     # 20-byte buffer                               ; 0x455e94
lstrcpyA 0x465839(speed_text, u32[0x4a1840 + speed_index * 4])     # 0 'Does Not Move', 1 'Ultra Fast', 2 'Very Fast', 3 'Fast', 4 'Fast', 5 'Slow', 6 'Very Slow', 7 'Ultra Slow' ; 0x455e8d, 0x455e97-0x455e98
# Firing Rate line: fire delay + 1, held to 0 to 9, picks a 16-bit value of table 0x4a1860, then the unit text
i32 fire_index = FireDelayOfMapUnit 0x423ba9(unit) + 1       ; 0x455e9d-0x455ea4
i32 fire_highest = 9                                         ; 0x455ea7
i32 fire_lowest = 0                                          ; 0x455eae-0x455eb0
if fire_highest < fire_index (signed), fire_index = fire_highest     # the smaller of 9 and the index ; 0x455eb3-0x455ec3
if fire_index < fire_lowest (signed), fire_index = fire_lowest     # then at least 0; result max(0, min(9, fire_index)) ; 0x455ec5-0x455edf
ptr fire_text = address of local_0x40     # 20-byte buffer                                ; 0x455ee8
lstrcpyA 0x465839(fire_text, u32[0x4a1860 + fire_index * 4])     # 0 'Does Not Shoot', 1 '500', 2 '100', 3 '50', 4 '10', 5 '2', 6 '1', 7 '0.75', 8 '0.67', 9 '0.5' ; 0x455ee1, 0x455eeb-0x455eec
if fire_index == 1                                           ; 0x455ef1-0x455ef4
    lstrcatA 0x46580f(fire_text, u32[labels + 0x0])     # 0x4a1888 ' round/sec.' (singular, after '500') ; 0x455ef6-0x455efc
    go to range_line                                         ; 0x455f01
end
if fire_index - 1 > 0 (signed)     # index 2 to 9; index 0 gets no unit text ; 0x455f03-0x455f04
    lstrcatA 0x46580f(fire_text, u32[labels + 0x4])     # 0x4a188c ' rounds/sec.' ; 0x455f06-0x455f0d
end
# Range line: the whole square root of the squared range, in battle sub-grid steps (3 to a square)
range_line: i32 range_squared = RangeSquaredOfMapUnit 0x423b88(unit)     # kept in local_0x180 for the x87 load ; 0x455f12-0x455f18
x87 st0 = range_squared     # fild of the 32-bit signed integer: exact ; 0x455f1e
push the 64-bit double st0 on the stack and pop st0     # fstp to a 64-bit floating-point value: exact, a 32-bit integer fits in the 53-bit mantissa ; 0x455f24-0x455f27
x87 st0 = call 0x463394(the double)     # C runtime sqrt: fld of the double, then fsqrt at the precision of the x87 control word in force (64-bit precision, round to nearest, set at start-up 0x464fad from 0x4b3dc8 = 0x1332); 0 is returned as it is; a negative value goes to the math error routine 0x4641e0 ('sqrt', domain error), never here since the range is at least 2; the caller removes the 8 bytes ; 0x455f2a-0x455f2f
i32 range_steps = call 0x4632ac()     # C runtime float to integer: pops st0, fistp to a 64-bit integer with the rounding control set to truncate toward zero, returns its low 32 bits. For a squared range of 0 or more this is exactly the whole square root (the largest n with n x n at most the squared range): a non-square below 2^32 never rounds up to the next whole number at 64-bit or 53-bit precision ; 0x455f32-0x455f37
i32 step_remainder = range_steps mod 3     # copy to eax, cdq, idiv by 3: signed, the remainder takes the sign of the dividend; the quotient is dropped ; 0x455f39-0x455f43
ptr range_text = address of local_0x54     # 20-byte buffer                               ; 0x455f4c
if range_steps == 0                                          ; 0x455f45-0x455f47
    wsprintfA 0x465a85(range_text, u32[labels + 0x8])     # 0x4a1890 'Does Not Shoot' used as the format, no further argument; cdecl, the caller removes 8 bytes ; 0x455f49, 0x455f4f-0x455f55
    go to move_points_line                                   ; 0x455f58
end
if step_remainder == 1     # dec eax gives 0 ; 0x455f5a-0x455f5b
    wsprintfA 0x465a85(range_text, u32[labels + 0xc], range_steps / 3)     # 0x4a1894 '%d.3 squares'; signed division, rounds toward zero; cdecl, 12 bytes ; 0x455f62-0x455f79
    go to move_points_line                                   ; 0x455f7c
end
if step_remainder == 2     # a second dec eax gives 0; otherwise jumps on to 0x455f9a ; 0x455f5d-0x455f60
    wsprintfA 0x465a85(range_text, u32[labels + 0x10], range_steps / 3)     # 0x4a1898 '%d.6 squares' (two thirds written .6, not rounded); signed division, rounds toward zero ; 0x455f7e-0x455f95
    go to move_points_line                                   ; 0x455f98
end
# remainder 0 (or negative, which a squared range of 0 or more never gives)
if range_steps == 3                                          ; 0x455f9a-0x455f9d
    wsprintfA 0x465a85(range_text, u32[labels + 0x14], range_steps / 3)     # 0x4a189c '%d square', so '1 square'; signed division ; 0x455f9f-0x455fb6
    go to move_points_line                                   ; 0x455fb9
end
wsprintfA 0x465a85(range_text, u32[labels + 0x18], range_steps / 3)     # 0x4a18a0 '%d squares'; signed division, rounds toward zero ; 0x455fbb-0x455fd2
# Move Pts. line: unit table byte 16 of the unit's type
move_points_line: i32 move_points = sx8(i8[0x498550 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 16 move points (24-byte records from 0x498540) ; 0x455fd5-0x455fdc
ptr move_points_text = address of local_0x68     # 20-byte buffer                         ; 0x455feb
if move_points == 0                                          ; 0x455fe4-0x455fe6
    wsprintfA 0x465a85(move_points_text, u32[labels + 0x1c])     # 0x4a18a4 'Does Not Move' used as the format; cdecl, 8 bytes ; 0x455fe8, 0x455fee-0x455ff4
    go to upkeep_line                                        ; 0x455ff7
end
ptr point_word = u32[labels + 0x24]     # 0x4a18ac 'points' (also for a negative value) ; 0x456003
if move_points == 1, point_word = u32[labels + 0x20]     # 0x4a18a8 'point'; the code loads one or the other ; 0x455ff9-0x456001
wsprintfA 0x465a85(move_points_text, 0x4aef4d, move_points, point_word)     # '%d %s'; cdecl, 16 bytes ; 0x456006-0x456016
# Upkeep line: unit table byte 14 of the unit's type
upkeep_line: i32 upkeep = sx8(i8[0x49854e + sx8(i8[unit + 0x6]) * 24])     # unit table byte 14 upkeep in credits ; 0x456019-0x456020
ptr upkeep_text = address of local_0x7c     # 20-byte buffer                              ; 0x45602f
if upkeep == 0                                               ; 0x456028-0x45602a
    wsprintfA 0x465a85(upkeep_text, u32[labels + 0x28])     # 0x4a18b0 'None' used as the format; cdecl, 8 bytes ; 0x45602c, 0x456032-0x456038
    go to whole_text                                         ; 0x45603b
end
ptr credit_word = u32[labels + 0x30]     # 0x4a18b8 'credits' (also for a negative value) ; 0x456047
if upkeep == 1, credit_word = u32[labels + 0x2c]     # 0x4a18b4 'credit' ; 0x45603d-0x456045
wsprintfA 0x465a85(upkeep_text, 0x4aef4d, upkeep, credit_word)     # '%d %s'; cdecl, 16 bytes ; 0x45604a-0x45605a
# The whole text: seven lines, each ended by a line feed (byte 10, no carriage return); defense is asked before attack
whole_text: ptr details_text = address of local_0x17c     # 256-byte buffer               ; 0x456084
i32 defense = DefenseOfMapUnit 0x423b46(unit)                ; 0x45605d-0x456077
i32 attack = AttackOfMapUnit 0x423b25(unit)                  ; 0x456078-0x45607e
wsprintfA 0x465a85(details_text, 0x4aef53, attack, defense, speed_text, fire_text, range_text, move_points_text, upkeep_text)     # '%d\n%d\n%s\n%s\n%s\n%s\n%s\n'; cdecl, 36 bytes ; 0x45607f, 0x45608a-0x456090
SetDlgItemTextA 0x465a55(argument 1, 15, details_text)     # argument 1 is the dialog window; control 15 ; 0x456093-0x45609f
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4560a4-0x4560aa
```
