# 0x44a0a7 SettlementViewBuildingDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a0a7 |
| Name | SettlementViewBuildingDraw |
| Range | 0x44a0a7-0x44a1d3 300 sha256:bd22c36f4ce22b4172995232155183798931a90439737595b510871ff34f159d |
| System | 14 |
| File | 14_graphics/0x44a0a7_SettlementViewBuildingDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1638 |
| Rules | UI U5.3 |
| Arguments | stdcall ret 0x14; x:i32@[ebp+8] (x of the square point); y:i32@[ebp+0xc] (y of the square point); frame_record:ptr@[ebp+0x10] (frame record to draw, from 0x449f6e or the caller); type:i32@[ebp+0x14] (building type whose name is the label); building:ptr@[ebp+0x18] (building record or a record the caller built: + 0x2 u8 flags, + 0x4 i8 type) |
| Returns | none |
| Reads | 0x480b10:u32 Show Flat Buildings option (0 off); 0x4a1774:ptr text 'Construction Site' (string pointer slot); 0x480c33:text ' ' (one space and its 0 byte, the empty slot's label); 0x4979a4:ptr building table name text (40-byte records); 0x4dd8fc:u32 screen font slot; frame_record + 0x0 (i16 hot spot x), + 0x2 (i16 hot spot y), + 0x4 (i16 width), + 0x6 (i16 height), + 0x8 (ptr pixels); building + 0x2 (u8 flags, bit 0x20 construction site), + 0x4 (i8 type, -1 none); local label buffer of 128 bytes at [ebp - 0x80] |
| Writes | local label buffer of 128 bytes at [ebp - 0x80] (the label text, wrapped in place by 0x44f726); the current drawing surface (through 0x43a60f and 0x44fb7e) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x43a60f ScreenPictureCopyInClipped; 0x44fa8b FontSelect; 0x44f726 TextWrapAtSpacesToWidth; 0x44fb7e TextDrawCenteredInBox |
| Called by | 0x44a494 SettlementViewBuildingReplayDraw; 0x44a5fe SettlementViewBuildingSeenCopyDraw; 0x44a66f SettlementViewDraw |
| Data | strings.json#tables.string_pointers; strings.json#tables.code_literals; strings.json#tables.one_character_texts; buildings.csv; fonts.json#bitmap_fonts.fonts |
| Tests |  |

## What it does

Copies a building's frame with pixel 0 transparent at (x + hot spot x + 50, y + hot spot y + 50), or writes 'Null pointer in DrawSTileBuilding!' to the debug log (0x430287) when the frame or its pixels are 0. With Show Flat Buildings on it then selects font 0, writes the label into a 128-byte buffer ('Construction Site' when flag bit 0x20 is set, a single space when the record's type byte is -1, else the building table name of the type argument), wraps it to the frame width (0x44f726), draws it centered in the frame's box in palette entry 255 (0x44fb7e) and selects the screen font 0x4dd8fc again.

## How it is used

0x44a66f calls it for a one-square building at seen level 4 with the frame from 0x449f6e; 0x44a5fe (below level 4) and 0x44a494 (battle replay) pass records they fill on the stack.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx, esi, edi ; 0x44a0a7-0x44a0af
ptr frame_record = argument 3                                    ; 0x44a0b0
i32 y = argument 2                                               ; 0x44a0b3
i32 x = argument 1                                               ; 0x44a0b6
x = x + sx16(i16[frame_record + 0x0]) + 50     # hot spot x; read before the null test below ; 0x44a0b9-0x44a0be
y = y + sx16(i16[frame_record + 0x2]) + 50     # hot spot y      ; 0x44a0c1-0x44a0c7
if frame_record == 0 or u32[frame_record + 0x8] == 0     # no frame or no pixels ; 0x44a0ca-0x44a0d2
    DebugLogMessageWrite 0x430287(0x480c10)     # writes 'Null pointer in DrawSTileBuilding!' to the debug log ; 0x44a0d4-0x44a0d9
    return     # jumps to the frame exit                         ; 0x44a0de
end
ScreenPictureCopyInClipped 0x43a60f(u32[frame_record + 0x8] pixels, x, y, sx16(i16[frame_record + 0x4]) width, sx16(i16[frame_record + 0x6]) height, sx16(i16[frame_record + 0x4]) row length, 0 pixel 0 transparent) ; 0x44a0e3-0x44a0f9
if u32[0x480b10] show_flat_buildings == 0, return                ; 0x44a0fe-0x44a105
FontSelect 0x44fa8b(0)                                           ; 0x44a10b-0x44a10d
ptr building = argument 5                                        ; 0x44a112
# u8 label[128]: the label text buffer at [ebp - 0x80] (local_0x80)
if (u8[building + 0x2] & 0x20) != 0     # construction site flag ; 0x44a115-0x44a119
    copy the text at u32[0x4a1774] ('Construction Site') and its 0 byte into label     # inline copy: length by scanning for the 0 byte, then 4-byte moves and 1 to 3 single bytes; no length limit ; 0x44a11b-0x44a146
else if sx8(i8[building + 0x4]) == -1     # empty slot: -1 + 1 == 0 ; 0x44a148-0x44a150
    copy the 2 bytes at 0x480c33 (' ' and its 0 byte) into label     # one 16-bit move ; 0x44a152-0x44a162
else
    copy the text at u32[0x4979a4 + argument 4 type * 40] (building table name text) and its 0 byte into label     # inline copy as above; no length limit ; 0x44a164-0x44a196
end
TextWrapAtSpacesToWidth 0x44f726(label, sx16(i16[frame_record + 0x4]) width)     # in the selected font 0 ; 0x44a197-0x44a1a0
TextDrawCenteredInBox 0x44fb7e(x, y, sx16(i16[frame_record + 0x4]) width, sx16(i16[frame_record + 0x6]) height, label, 0xff)     # palette entry 255 ; 0x44a1a5-0x44a1ba
FontSelect 0x44fa8b(u32[0x4dd8fc] screen font)                   ; 0x44a1bf-0x44a1c5
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 0x14         ; 0x44a1ca-0x44a1d0
```
