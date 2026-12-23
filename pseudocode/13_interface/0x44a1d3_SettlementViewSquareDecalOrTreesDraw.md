# 0x44a1d3 SettlementViewSquareDecalOrTreesDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a1d3 |
| Name | SettlementViewSquareDecalOrTreesDraw |
| Range | 0x44a1d3-0x44a33f 364 sha256:66d40649162cf0efdf97ab08d3a3f54e6e5ae8d72025eeaf6ab91afe8ead39bd |
| System | 13 |
| File | 13_interface/0x44a1d3_SettlementViewSquareDecalOrTreesDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1639 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (window column of the square, from 0x449b13 SettlementViewSquareToWindowPoint); y:i32@[ebp+0xc] (window row of the square); type:i32@[ebp+0x10] (square type, the low 12 bits of square +0x2 or of its seen copy +0x1e: 0 clear, 1 rough, 2 lightly wooded, 3 densely wooded, 4 rocky, 5 worthless, 6 wet, 0xfff water); road_links:i32@[ebp+0x14] (road links of the square, square +0x10 or its seen copy +0x1c read signed; only tested for 0); place:i32@[ebp+0x18] (the square's place in the drawing order 0x480b54, 0 to 35) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x577f7c:ptr territory of the settlement view; territory+0x1a:i16 territory number; territory+0x21:u8 terrain (0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains; compared unsigned, read only for a rough square); 0x479470:ptr sprite group table, 12-byte entries by group: +0 frame list (groups 101 ground features and 102 trees); frame record of 16 bytes: frame+0:i16 left offset; frame+2:i16 top offset; frame+4:i16 width (also the row length); frame+6:i16 height; frame+8:ptr picture (0 when not loaded); [ebp-4]:i32 the stack slot of the push of ecx at 0x44a1d6 (the caller's ecx), read as the frame number when a rough square's terrain is outside 0 to 4 |
| Writes | none (draws on the current surface through 0x43a60f) |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44a66f SettlementViewDraw |
| Data | sprite_groups.json#group_table; sprite_groups.json#frame_record; sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the ground decal of a rough or rocky square (group 101) or the trees of a wooded square (group 102), using the variant v = territory number (+0x1a) + place: rough frames v % 2 + 2 on terrain 0, 1 or 4, + 4 on terrain 2, + 6 on terrain 3; rocky v % 4 + 8; lightly wooded v % 2, densely wooded v % 2 + 4, both + 2 when the square has no road link; the remainders are signed (round toward zero; v is not negative in play). The frame is copied at (x + its left offset + 50, y + its top offset + 50) in its own width and height with pixel 0 transparent, frame 0 of the group taking the place of a frame with no picture; clear, worthless, wet and water squares (and any other type) draw nothing.

## How it is used

Called by 0x44a66f SettlementViewDraw twice in its ground pass for the types other than 2 and 3 (0x44a7fe at seen level 4, 0x44a83d from the seen copies) and twice in its square pass for types 2 and 3, the trees, so that they sort with the moving sprites and buildings (0x44a8cd, 0x44a92b); the caller passes only types whose top four bits are clear.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi     # the push of ecx makes the slot [ebp-4] that holds frame_number ; 0x44a1d3-0x44a1d8
i32 y = argument 2     # window row of the square, from 0x449b13 ; 0x44a1d9
i32 x = argument 1     # window column of the square, from 0x449b13 ; 0x44a1dc
i32 group = -1     # sprite group; -1 draws nothing           ; 0x44a1df
i32 variant = sx16(i16[u32[0x577f7c] + 0x1a]) + argument 5     # territory number of the shown territory + the square's drawing place (0 to 35) ; 0x44a1e2-0x44a1eb
i32 type = argument 3     # square type, the low 12 bits of the type value ; 0x44a1ee
i32 frame_number = ecx     # the register as the caller left it: the slot [ebp-4] made by the push of ecx; kept only for a rough square with terrain 5 or more ; 0x44a1d6
# "variant % 2" and "variant % 4" below are signed remainders (and 0x80000001 or 0x80000003, then dec, or, inc when negative): they round toward zero and take the sign of variant, so an odd negative variant gives -1
if type > 3 (signed)                                             ; 0x44a1f1-0x44a1f4
    if type == 4     # rocky square                              ; 0x44a213-0x44a216
        group = 101     # ground features                        ; 0x44a28a
        frame_number = (variant % 4) + 8     # frames 8 to 11     ; 0x44a28f-0x44a2a1
    else
        nothing     # group stays -1: water (type 0xfff) and every other type above 4: the test of 0xfff (type - 4 - 0xffb == 0) and the jump after it both go to the draw test ; 0x44a218-0x44a224
    end
else if type == 3     # densely wooded square                    ; 0x44a1f6
    group = 102     # trees                                      ; 0x44a2c3
    frame_number = (variant % 2) + 4     # frames 4 and 5         ; 0x44a2c8-0x44a2d7
    if argument 4 road_links == 0, frame_number = frame_number + 2     # no road link: frames 6 and 7 ; 0x44a2da-0x44a2e0
else if type == 0     # clear square: type - 1 borrows (unsigned below 1); group stays -1, nothing drawn ; 0x44a1fc-0x44a1ff
else if type == 1     # rough square                             ; 0x44a205
    group = 101     # ground features                            ; 0x44a229
    u8 terrain = u8[u32[0x577f7c] + 0x21]     # terrain of the shown territory (0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains), compared unsigned ; 0x44a22e-0x44a234
    u8 terrain_less_two = trunc8(terrain - 2)     # the code tests this byte (borrow, then 0 after each further minus 1); the tests below are written on the terrain itself ; 0x44a237
    if terrain < 2 (unsigned) or terrain == 4     # ocean, plains or mountains (the test of 4 comes after the tests of 2 and 3) ; 0x44a23a, 0x44a242-0x44a244
        frame_number = (variant % 2) + 2     # frames 2 and 3     ; 0x44a24b-0x44a25d
    else if terrain == 2     # forest                            ; 0x44a23c
        frame_number = (variant % 2) + 4     # frames 4 and 5     ; 0x44a262-0x44a274
    else if terrain == 3     # swamp                             ; 0x44a23e-0x44a240
        frame_number = (variant % 2) + 6     # frames 6 and 7     ; 0x44a276-0x44a288
    else
        nothing     # frame_number is not written: terrain 5 to 255: group is 101 and frame_number still holds the caller's ecx (the push at 0x44a1d6) ; 0x44a246
    end
else if type == 2     # lightly wooded square                    ; 0x44a207-0x44a208
    group = 102     # trees                                      ; 0x44a2a3
    frame_number = variant % 2     # frames 0 and 1               ; 0x44a2a8-0x44a2b4
    if argument 4 road_links == 0, frame_number = frame_number + 2     # no road link: frames 2 and 3 ; 0x44a2b7-0x44a2c1
else
    nothing     # group stays -1: a negative type: nothing drawn           ; 0x44a20e
end
if group != -1                                                   ; 0x44a2e4-0x44a2e7
    ptr frame_list = u32[0x479470 + group * 12]     # sprite group table: frame list of the group ; 0x44a2e9-0x44a2ec
    ptr frame = frame_list + (frame_number << 4)     # 16-byte frame records; the shift wraps ; 0x44a2f3-0x44a2f9
    if u32[frame + 8] == 0, frame = u32[0x479470 + group * 12]     # the frame has no picture: the group's frame 0 instead ; 0x44a2fb-0x44a304
    ptr picture = u32[frame + 8]     # not tested again: a frame 0 with no picture passes 0 ; 0x44a30b
    x = x + sx16(i16[frame + 0]) + 50     # frame left offset, then 50 ; 0x44a30e-0x44a313
    y = y + sx16(i16[frame + 2]) + 50     # frame top offset, then 50 ; 0x44a316-0x44a31c
    ScreenPictureCopyInClipped 0x43a60f(picture, x, y, sx16(i16[frame + 4]), sx16(i16[frame + 6]), sx16(i16[frame + 4]), 0)     # width, height, row length = width, mode 0 (pixel 0 transparent); the width is read twice; result not used ; 0x44a31f-0x44a333
end
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0x14              ; 0x44a338-0x44a33c
```
