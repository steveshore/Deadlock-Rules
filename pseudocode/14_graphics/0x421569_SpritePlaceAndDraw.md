# 0x421569 SpritePlaceAndDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421569 |
| Name | SpritePlaceAndDraw |
| Range | 0x421569-0x4216e5 380 sha256:edee9b0e1b4b8f504d2eb8d810178ca14d901e2b421f03a6b3bfc80f7bfa8ac4 |
| System | 14 |
| File | 14_graphics/0x421569_SpritePlaceAndDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 739 |
| Rules | UI U9 |
| Arguments | stdcall ret 4; sprite:ptr@[ebp+8] (moving-sprite record in 0x4bce8c-0x4bf40c) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4bce8c:address moving-sprite slots (150 of 64 bytes; the address is used as a number: the parent slot's address from its number, and the sprite's own slot number for the messages); sprite +0x0:u8 flags (0x10 attached), +0x2:i16 group, +0x6:i32 x x 256, +0xa:i32 y x 256, +0x16:ptr current frame record, +0x2c:u16 script variable 0, +0x30:u16 frame set, +0x32:i16 parent slot (attached sprites); parent +0x2:i16 group, +0xe:u16 left, +0x10:u16 top, +0x16:ptr current frame record, +0x30:u16 frame set; frame record +0x0:u16 hot spot x, +0x2:u16 hot spot y, +0x4:i16 width, +0x6:i16 height, +0x8:ptr pixels (own and parent frame records) |
| Writes | sprite +0xe:u16 left, +0x10:u16 top (both unchanged when the parent is bad), +0x12:u16 width, +0x14:u16 height, +0x30:u16 frame set (attached, when it differs from the parent's); sprite +0x2c, +0x34, +0x1e through SpriteStateSetAndScriptRestart 0x4218ad; the current surface's pixels through ScreenPictureCopyInClipped 0x43a60f; DEBUG.TXT through 0x430287 (bad parent); local_0x50 and local_0xa0 (80-byte and 160-byte text buffers) |
| Random | none |
| Calls | 0x4218ad SpriteStateSetAndScriptRestart; 0x465a85; 0x430287 DebugLogMessageWrite; 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x4219a0; 0x4219d9 SpriteListDrawUpToDepth |
| Data | sprite_groups.json#frame_record |
| Tests |  |

## What it does

Places one moving sprite and draws it: an attached sprite (flag 0x10, +0x32 not -1) goes to its parent's place less the parent frame's hot spot plus its own frame's, and takes the parent's frame set +0x30 (restarting its script with its own state +0x2c when the set changed); any other goes to (x / 256, y / 256) plus its frame's hot spot, the shift rounding toward minus infinity and each sum keeping 16 bits. Then width and height come from the frame record (+4, +6) and the frame's pixels (+8) are copied onto the current surface with pixel 0 transparent (0x43a60f mode 0, row length = width).

## How it is used

Called by the depth-range draw 0x4219d9 for every sprite of the list up to the given depth, whatever its flags (0x421a04-0x421a0a test only the depth +4; the settlement and battle views, UI .177977), and by the unused 0x4219a0 for each sprite with flag 4 (0x4219b2). When the parent slot holds no frame record, the routine writes 'Sprite #%d, type#%d, has bad parent %d, type#%d' to DEBUG.TXT and still draws, at the low words of the caller's esi and edi.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xa0; push ebx; push esi; push edi ; 0x421569-0x421574
ptr sprite = argument 1                                      ; 0x421575
# left and top live in esi and edi; on the bad-parent path below nothing sets them, so they keep the values the caller left in esi and edi
if (u8[sprite + 0x0] & 0x10) != 0 and u16[sprite + 0x32] != 0xffff     # flag 0x10: attached to the sprite in slot +0x32 ; 0x421578-0x421586
    ptr parent = 0x4bce8c + (sx16(i16[sprite + 0x32]) << 6)     # moving-sprite slots, 64 bytes each (wraps) ; 0x42158c-0x421593
    if u32[parent + 0x16] != 0     # the parent has a current frame record ; 0x421599-0x42159d
        i16 left = trunc16(u16[parent + 0xe] - u16[u32[parent + 0x16] + 0x0] + u16[u32[sprite + 0x16] + 0x0])     # parent's left, less the parent frame's hot spot x, plus its own frame's ; 0x42159f-0x4215ac
        u16[sprite + 0xe] = left                             ; 0x4215af
        i16 top = trunc16(u16[parent + 0x10] - u16[u32[parent + 0x16] + 0x2] + u16[u32[sprite + 0x16] + 0x2])     # the same for y ; 0x4215b3-0x4215c1
        u16[sprite + 0x10] = top                             ; 0x4215c5
        if u16[sprite + 0x30] != u16[parent + 0x30]     # frame set (script variable 2) differs from the parent's ; 0x4215c9-0x4215d1
            u16[sprite + 0x30] = u16[parent + 0x30]          ; 0x4215d3-0x4215d7
            # state: the lower 16 bits is the sprite's own script variable 0 (+0x2c); the upper 16 bits pushed is the high half of the parent's address, which the callee does not read
            SpriteStateSetAndScriptRestart 0x4218ad(sprite, u16[sprite + 0x2c], 1)     # restarts its script ; 0x4215db-0x4215e3
        end
        go to set_size     # jmp 0x421649                        ; 0x4215e8
    else
        # bad parent: the slot holds no frame record (a free slot is all zero)
        i32 parent_group = sx16(i16[parent + 0x2])           ; 0x4215ea-0x4215ee
        i32 parent_slot = sx16(i16[sprite + 0x32])           ; 0x4215ef-0x4215f3
        i32 own_group = sx16(i16[sprite + 0x2])              ; 0x4215f4-0x4215f8
        i32 own_slot = (sprite - 0x4bce8c) / 64     # signed, rounds toward zero (adds 63 when negative, then sar 6) ; 0x4215f9-0x42160b
        wsprintfA 0x465a85(local_0x50, 'Sprite #%d, type#%d, has bad parent %d, type#%d' 0x4778ad, own_slot, own_group, parent_slot, parent_group)     # cdecl, 6 arguments ; 0x42160c-0x42161a
        DebugLogMessageWrite 0x430287(local_0x50)     # writes the text to DEBUG.TXT (UI .177977) ; 0x42161d-0x421621
        go to set_size     # jmp 0x421649: +0xe and +0x10 stay as they were; left and top are the caller's esi and edi ; 0x421626
    end
else
    # not attached: x / 256 and y / 256 plus the frame's hot spot
    left = trunc16((i32[sprite + 0x6] >> 8) + u16[u32[sprite + 0x16] + 0x0])     # sar rounds toward minus infinity; the sum keeps 16 bits ; 0x421628-0x421631
    u16[sprite + 0xe] = left                                 ; 0x421634
    top = trunc16((i32[sprite + 0xa] >> 8) + u16[u32[sprite + 0x16] + 0x2])     # sar rounds toward minus infinity; the sum keeps 16 bits ; 0x421638-0x421641
    u16[sprite + 0x10] = top                                 ; 0x421645
end
set_size: i16 width = i16[u32[sprite + 0x16] + 0x4]     # faults when the frame record pointer is 0 ; 0x421649-0x42164c
u16[sprite + 0x12] = width                                   ; 0x421650
i16 height = i16[u32[sprite + 0x16] + 0x6]                   ; 0x421654-0x421657
u16[sprite + 0x14] = height                                  ; 0x42165b
if sprite != 0 and u32[sprite + 0x16] != 0     # always true here: both were used above ; 0x42165f-0x421667
    # mode 0: pixel 0 transparent; the source row length is the width
    ScreenPictureCopyInClipped 0x43a60f(u32[u32[sprite + 0x16] + 0x8], sx16(left), sx16(top), sx16(width), sx16(height), sx16(width), 0)     # frame record +8: the pixels ; 0x421669-0x421685
    return     # jmp to the frame exit                       ; 0x42168a
end
# never reached: a null sprite or a null frame record faults above
if sprite != 0                                               ; 0x42168c-0x42168e
    i32 group = sx16(i16[sprite + 0x2])                      ; 0x421690-0x421694
    i32 slot = (sprite - 0x4bce8c) / 64     # signed, rounds toward zero (adds 63 when negative, then sar 6) ; 0x421695-0x4216a5
    wsprintfA 0x465a85(local_0xa0, 'Null pointer in DrawSprite: sprite #%d, type#%d' 0x4778dd, slot, group)     # cdecl, 4 arguments ; 0x4216a6-0x4216ba
else
    wsprintfA 0x465a85(local_0xa0, 'Null sprite in DrawSprite' 0x47790d)     # cdecl, 2 arguments ; 0x4216bc-0x4216cd
end
DebugLogMessageWrite 0x430287(local_0xa0)     # writes the text to DEBUG.TXT ; 0x4216d0-0x4216d7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x4216dc-0x4216e2
```
